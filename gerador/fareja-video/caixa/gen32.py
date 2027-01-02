# uso: gen.py nome imagem W H quadros semente [sigma inicial da guia]
import torch,sys,time,numpy as np
from PIL import Image
from diffusers import WanTransformer3DModel
nome,img,W,H,F,seed=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:7]);T0=time.time();lg=lambda *a:print(round(time.time()-T0),*a,flush=True)
torch.set_grad_enabled(False);torch.set_num_threads(4)
z=torch.load(f'z_{nome}_{W}.pt').float()  # latente da imagem
m=WanTransformer3DModel.from_single_file('turbo.safetensors',config='tr',torch_dtype=torch.bfloat16,local_files_only=True).eval();lg('modelo')
import torch.nn.functional as FN
def lin(self,x): return FN.linear(x.float(),self.weight.float(),None if self.bias is None else self.bias.float())
torch.nn.Linear.forward=lin  # CPU sem bf16 nativo: pesos em bf16, conta em f32
for q in m.modules():
    if not isinstance(q,torch.nn.Linear):
        for p in q.parameters(recurse=False): p.data=p.data.float()
e=torch.load(f'e_{nome}.pt').float();g=torch.Generator().manual_seed(seed)
nt=(F-1)//4+1;x=torch.randn(1,48,nt,H//16,W//16,generator=g);n0=torch.randn(x.shape,generator=g)
S=[5*s/(1+4*s) for s in(1,.75,.5,.25)]+[0]
if len(sys.argv)>7:
    s0=float(sys.argv[7]);S=[s0]+[a for a in S if a<s0-.02];x=(1-s0)*torch.load(f'r_{nome}.pt').float()+s0*x;lg('guia',S)
mask=torch.ones(1,1,nt,H//32,W//32);mask[:,:,0]=0
for a,b in zip(S,S[1:]):
    x[:,:,:1]=z
    v=m(hidden_states=x.float(),timestep=(mask*a*1000).flatten(1),encoder_hidden_states=e,return_dict=False)[0].float()
    x0=x-a*v;x=(1-b)*x0+b*torch.randn(x.shape,generator=g);lg('passo',round(a,3),x0.std().item())
x[:,:,:1]=z;torch.save(x,f'l_{nome}{sys.argv[8] if len(sys.argv)>8 else ""}.pt')
