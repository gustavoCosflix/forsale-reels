"""video.py jobs.json: [{"id","img","prompt","w","h","frames","seed"}] imagem->video, FastWan2.2 5B, 3 passos."""
import sys,json,os,time,gc,torch,numpy as np
from PIL import Image
from diffusers import WanImageToVideoPipeline,AutoencoderKLWan
from diffusers.utils import export_to_video
M='/tmp/claude-0/s/150881876499/scratchpad/wan'; O=os.path.dirname(os.path.abspath(__file__))+'/vid'; os.makedirs(O,exist_ok=True)
jobs=[j for j in json.load(open(sys.argv[1])) if not os.path.exists(f"{O}/{j['id']}.mp4")]
torch.set_num_threads(4); dt=torch.bfloat16; torch.set_grad_enabled(False)
log=lambda *a:print(*a,flush=True)
def carregar(**k): return WanImageToVideoPipeline.from_pretrained(M,image_encoder=None,image_processor=None,torch_dtype=dt,**k)
t=time.time(); p=carregar(transformer=None,vae=None)
for j in jobs: j['emb']=p.encode_prompt(j['prompt'],do_classifier_free_guidance=False,device='cpu')[0].to(dt)
del p; gc.collect(); log('texto',round(time.time()-t))
p=carregar(text_encoder=None,tokenizer=None); vae=p.vae.to(torch.float32); tr=p.transformer
mean=torch.tensor(vae.config.latents_mean).view(1,-1,1,1,1); std=torch.tensor(vae.config.latents_std).view(1,-1,1,1,1)
T=[1000,757,522]
for j in jobs:
    t=time.time(); w,h,F=j.get('w',704),j.get('h',1248),j.get('frames',49); g=torch.Generator().manual_seed(j.get('seed',1))
    im=Image.open(j['img']).convert('RGB').resize((w,h),Image.LANCZOS)
    x=torch.from_numpy(np.array(im)).permute(2,0,1)[None,:,None].float()/127.5-1
    c=((vae.encode(x).latent_dist.mode().float()-mean)/std); log('vae enc',round(time.time()-t))
    lf=(F-1)//4+1; n=lambda:torch.randn((1,c.shape[1],lf,h//16,w//16),generator=g)
    z=n(); z[:,:,:1]=c
    for i,ts in enumerate(T):
        m=torch.ones(lf,h//32,w//32); m[0]=0; tt=(m*ts).flatten()[None]
        v=tr(hidden_states=z.to(dt),timestep=tt,encoder_hidden_states=j['emb'],return_dict=False)[0].float()
        s=ts/1000; x0=z-s*v
        if i+1<len(T): s2=T[i+1]/1000; z=(1-s2)*x0+s2*n()
        else: z=x0
        z[:,:,:1]=c; log('passo',i+1,round(time.time()-t))
    torch.save(z,f"{O}/{j['id']}.pt"); td=time.time()
    if w*h>500000: vae.enable_tiling()
    f=vae.decode((z*std+mean).float()).sample.float().clamp(-1,1)[0].permute(1,2,3,0)
    export_to_video([a for a in ((f+1)/2).numpy()],f"{O}/{j['id']}.mp4",fps=24,quality=9); log('decode',round(time.time()-td)); log(j['id'],round(time.time()-t),'s')
