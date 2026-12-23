"""Decodificador do VAE oficial do Wan2.2 (mesmos pesos, bf16) reescrito em channels_last_3d para CPU com AMX."""
import torch,torch.nn.functional as F
from diffusers import AutoencoderKLWan
bf=torch.bfloat16; CL=torch.channels_last_3d
def _ns(x,g): # x (...,C) bf16: norma RMS + silu, tudo fundido em um laco
    y=x.float(); n=(y*y).sum(-1,keepdim=True).sqrt().clamp_min(1e-12)
    y=y/n*g; return (y*torch.sigmoid(y)).to(bf)
class Rapido:
    def __init__(s,caminho,compilar=True):
        s.v=AutoencoderKLWan.from_pretrained(caminho,subfolder='vae',dtype=bf); s.d=s.v.decoder
        for m in s.v.modules():
            if isinstance(m,torch.nn.Conv3d): m.to(memory_format=CL)
            elif isinstance(m,torch.nn.Conv2d): m.to(memory_format=torch.channels_last)
        s.ns=torch.compile(_ns,dynamic=True) if compilar else _ns
        c=s.v.config; f=lambda a:torch.tensor(a).view(1,-1,1,1,1); s.mean=f(c.latents_mean); s.std=f(c.latents_std)
    def norm(s,x,m):
        a=x.permute(0,2,3,4,1); n=a.shape
        y=s.ns(a.reshape(-1,n[-1]),(m.gamma.float().flatten()*m.scale)); return y.view(n).permute(0,4,1,2,3)
    def conv(s,x,m): # convolucao causal com cache dos 2 ultimos quadros
        k=m.kernel_size[0]
        if k==1 : return F.conv3d(x,m.weight,m.bias)
        c=s.cache.get(m)
        if c is None: c=x.new_zeros((1,x.shape[1],2,*x.shape[3:]))
        e=torch.cat([c,x],2).contiguous(memory_format=CL); s.cache[m]=e[:,:,-2:].clone(memory_format=torch.preserve_format)
        p=m.kernel_size[1]//2; return F.conv3d(e,m.weight,m.bias,padding=(0,p,p))
    def res(s,x,m):
        h=x if isinstance(m.conv_shortcut,torch.nn.Identity) else s.conv(x,m.conv_shortcut)
        x=s.conv(s.norm(x,m.norm1),m.conv1); x=s.conv(s.norm(x,m.norm2),m.conv2); return x.add_(h)
    def up(s,x,b,first):
        m=b.upsampler; y=x
        for r in b.resnets: y=s.res(y,r)
        if m is None: return y
        if m.mode=='upsample3d' and not first:
            y=s.conv(y,m.time_conv); _,c2,t,h,w=y.shape
            y=y.permute(0,2,3,4,1).reshape(t,h,w,2,c2//2).permute(0,3,1,2,4).reshape(2*t,h,w,c2//2)
        else: y=y.permute(0,2,3,4,1)[0]
        t,h,w,c=y.shape
        y=y[:,:,None,:,None].expand(t,h,2,w,2,c).reshape(t,2*h,2*w,c).permute(0,3,1,2)
        y=F.conv2d(y,m.resample[1].weight,m.resample[1].bias,padding=1).permute(0,2,3,1)
        a=b.avg_shortcut; q=x.permute(0,2,3,4,1)[0]; t,h,w,_=q.shape
        q=q.repeat_interleave(a.repeats,-1).view(t,h,w,a.out_channels,a.factor_t,2,2).permute(0,4,1,5,2,6,3).reshape(t*a.factor_t,2*h,2*w,a.out_channels)
        if first: q=q[a.factor_t-1:]
        return (y+q)[None].permute(0,4,1,2,3)
    def bloco(s,x,first):
        d=s.d; x=s.conv(x,d.conv_in); x=s.res(x,d.mid_block.resnets[0]); x=d.mid_block.attentions[0](x).contiguous(memory_format=CL); x=s.res(x,d.mid_block.resnets[1])
        for b in d.up_blocks: x=s.up(x,b,first)
        x=s.conv(s.norm(x,d.norm_out),d.conv_out).float().clamp(-1,1)
        b,c,t,h,w=x.shape; p=2; x=x.view(b,c//4,p,p,t,h,w).permute(0,1,4,5,3,6,2).reshape(c//4,t,h*p,w*p)
        return x.permute(1,2,3,0)
    @torch.no_grad()
    def __call__(s,z):
        """z normalizado (1,48,T,h,w) -> gera blocos de quadros float (t,H,W,3) em -1..1"""
        s.cache={}; z=s.v.post_quant_conv((z.float()*s.std+s.mean).to(bf).contiguous(memory_format=CL))
        for i in range(z.shape[2]): yield s.bloco(z[:,:,i:i+1].contiguous(memory_format=CL),i==0)
        s.cache={}
