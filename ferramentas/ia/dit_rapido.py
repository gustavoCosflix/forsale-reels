"""Mesma matemática do WanTransformer3DModel (5B TI2V), em blocos que cabem no cache; pesos oficiais bf16."""
import torch,torch.nn.functional as F
bf=torch.bfloat16
class DiT:
    def __init__(s,tr,B=2048): s.t=tr; s.B=B
    @torch.no_grad()
    def __call__(s,z,t,emb):
        """z (1,48,f,h,w) float; t valor do tempo (quadro 0 fica com t=0); emb texto bf16"""
        m=s.t; _,_,f,h,w=z.shape; ph,pw=h//2,w//2; n1=ph*pw; N=f*n1; B=s.B
        cos,sin=m.rope(z); cos=cos[0,:,0,0::2].float(); sin=sin[0,:,0,1::2].float()
        x=m.patch_embedding(z.to(bf)).flatten(2).transpose(1,2).contiguous()
        tt=torch.tensor([0.,t]); ce=m.condition_embedder
        temb,tp,txt,_=ce(tt,emb,None,timestep_seq_len=None)
        tp=tp.float().unflatten(1,(6,-1)) # 2,6,C
        bl=[(a,min(a+B,n1),0) for a in range(0,n1,B)]+[(a,min(a+B,N),1) for a in range(n1,N,B)]
        C=x.shape[-1]; H=m.config.num_attention_heads; D=C//H
        rot=lambda y,a,b:s.rot(y,cos[a:b],sin[a:b],H)
        q=torch.empty(N,H,D,dtype=bf); k=torch.empty(N,H,D,dtype=bf); v=torch.empty(N,H,D,dtype=bf); X=x[0]
        for b in m.blocks:
            e=b.scale_shift_table.float()+tp; A=b.attn1
            for i,j,g in bl:
                y=F.layer_norm(X[i:j].float(),(C,),eps=b.norm1.eps).mul_(1+e[g,1]).add_(e[g,0]).to(bf)
                q[i:j]=rot(A.norm_q(A.to_q(y)),i,j); k[i:j]=rot(A.norm_k(A.to_k(y)),i,j); v[i:j]=A.to_v(y).view(-1,H,D)
            o=F.scaled_dot_product_attention(*(y.transpose(0,1)[None] for y in (q,k,v)))[0].transpose(0,1)
            A2=b.attn2; T=txt[0]; k2=A2.norm_k(A2.to_k(T)).view(-1,H,D).transpose(0,1)[None]; v2=A2.to_v(T).view(-1,H,D).transpose(0,1)[None]
            for i,j,g in bl:
                y=X[i:j].float().add_(A.to_out[0](o[i:j].reshape(j-i,C)).float().mul_(e[g,2])).to(bf)
                u=b.norm2(y.float()).to(bf); u=A2.norm_q(A2.to_q(u)).view(-1,H,D).transpose(0,1)[None]
                y=y+A2.to_out[0](F.scaled_dot_product_attention(u,k2,v2)[0].transpose(0,1).reshape(j-i,C))
                u=F.layer_norm(y.float(),(C,),eps=b.norm3.eps).mul_(1+e[g,4]).add_(e[g,3]).to(bf)
                u=b.ffn(u); X[i:j]=y.float().add_(u.float().mul_(e[g,5])).to(bf)
        sst=m.scale_shift_table.float()+temb.float()[:,None] # 2,2,C
        out=torch.empty(N,m.proj_out.out_features)
        for i,j,g in bl:
            y=F.layer_norm(X[i:j].float(),(C,),eps=m.norm_out.eps)*(1+sst[g,1])+sst[g,0]
            out[i:j]=m.proj_out(y.to(bf)).float()
        return out.view(f,ph,pw,1,2,2,-1).permute(6,0,3,1,4,2,5).reshape(1,-1,f,h,w)
    @staticmethod
    def rot(y,c,s,H):
        y=y.float().view(y.shape[0],H,-1,2); c=c[:,None]; s=s[:,None]; a,b=y.unbind(-1)
        return torch.stack((a*c-b*s,a*s+b*c),-1).flatten(2).to(torch.bfloat16)
