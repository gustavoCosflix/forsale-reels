# uso: encv.py comp.npy nome W   (vídeo -> guia r_nome.pt e z_nome_W.pt)
import torch,sys,time,numpy as np
from diffusers import AutoencoderKLWan
torch.set_grad_enabled(False);t0=time.time()
x=torch.from_numpy(np.load(sys.argv[1]).copy()).float().permute(3,0,1,2)[None]/127.5-1
v=AutoencoderKLWan.from_pretrained('vae',torch_dtype=torch.bfloat16).eval()
M=torch.tensor(v.config.latents_mean).view(1,-1,1,1,1);D=torch.tensor(v.config.latents_std).view(1,-1,1,1,1)
l=(v.encode(x.bfloat16()).latent_dist.mode().float()-M)/D;torch.save(l,f'r_{sys.argv[2]}.pt');torch.save(l[:,:,:1].clone(),f'z_{sys.argv[2]}_{sys.argv[3]}.pt');print(l.shape,round(time.time()-t0))
