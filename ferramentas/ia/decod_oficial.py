import sys,time,torch,imageio.v3 as iio
from diffusers import AutoencoderKLWan
torch.set_grad_enabled(False); torch.set_num_threads(4); t=time.time()
v=AutoencoderKLWan.from_pretrained('/tmp/claude-0/s/150881876499/scratchpad/wan',subfolder='vae',torch_dtype=torch.bfloat16)
s=lambda a:torch.tensor(a).view(1,-1,1,1,1)
z=torch.load(sys.argv[1],weights_only=True).float()*s(v.config.latents_std)+s(v.config.latents_mean)
f=v.decode(z.bfloat16()).sample.float().clamp(-1,1)[0].permute(1,2,3,0)
iio.imwrite(sys.argv[2],((f+1)*127.5).round().byte().numpy(),fps=24,codec='libx264',quality=9); print(tuple(f.shape),round(time.time()-t),'s',flush=True)
