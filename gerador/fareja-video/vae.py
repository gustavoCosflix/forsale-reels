# uso: vae.py enc nome imagem W H | vae.py dec nome saida.mp4
import torch,sys,time,subprocess,numpy as np
from PIL import Image
from diffusers import AutoencoderKLWan
torch.set_grad_enabled(False);t0=time.time()
v=AutoencoderKLWan.from_pretrained('vae',torch_dtype=torch.bfloat16).eval()
M=torch.tensor(v.config.latents_mean).view(1,-1,1,1,1);D=torch.tensor(v.config.latents_std).view(1,-1,1,1,1)
if sys.argv[1]=='enc':
    n,i,W,H=sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5]);im=Image.open(i).convert('RGB');r=max(W/im.width,H/im.height);im=im.resize((round(im.width*r),round(im.height*r)),3)
    a,b=(im.width-W)//2,(im.height-H)//2;x=torch.from_numpy(np.array(im.crop((a,b,a+W,b+H)))).float().permute(2,0,1)[None,:,None]/127.5-1
    torch.save((v.encode(x.bfloat16()).latent_dist.mode().float()-M)/D,f'z_{n}_{W}.pt')
else:
    l=torch.load(f'l_{sys.argv[2]}.pt');x=v.decode((l*D+M).bfloat16(),return_dict=False)[0].float()
    a=((x[0].permute(1,2,3,0).clamp(-1,1)+1)*127.5).byte().numpy();print(a.shape)
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{a.shape[2]}x{a.shape[1]}','-r','24','-i','-','-c:v','libx264','-crf','14','-pix_fmt','yuv420p',sys.argv[3]],stdin=subprocess.PIPE);p.communicate(a.tobytes())
print('vae',round(time.time()-t0))
