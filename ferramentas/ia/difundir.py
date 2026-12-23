"""difundir.py cenaNN [trecho ...]: imagem inicial + prompt -> latentes (FastWan2.2 5B, 3 passos), um modelo por vez, retomável."""
import sys,os,time,gc,torch,numpy as np
from PIL import Image
from diffusers import WanImageToVideoPipeline,WanTransformer3DModel
from comum import *; from dit_rapido import DiT; from vae_rapido import Rapido
torch.set_num_threads(4); torch.set_grad_enabled(False); bf=torch.bfloat16; log=lambda *a:print(time.strftime('%H:%M:%S'),*a,flush=True)
ts=sementes(cena(sys.argv[1])[0]); ts=[t for t in ts if not os.path.exists(t['lat']) and (len(sys.argv)<3 or t['id'] in sys.argv[2:])]
if not ts: sys.exit(log('nada a difundir'))
def cond(t): return f"{P}/{t['id']}_cond.pt"
import hashlib
def chave(t): return hashlib.md5(open(t['img'],'rb').read()+t['prompt'].encode()).hexdigest()
falta=[]
for t in ts:
    d=torch.load(cond(t),weights_only=True) if os.path.exists(cond(t)) else {}
    if d.get('k')==chave(t): t['emb'],t['c']=d['emb'],d['c']
    else: falta.append(t)
if falta:
    p=WanImageToVideoPipeline.from_pretrained(W,image_encoder=None,image_processor=None,transformer=None,vae=None,torch_dtype=bf)
    for t in falta: t['emb']=p.encode_prompt(t['prompt'],do_classifier_free_guidance=False,device='cpu')[0].to(bf)
    del p; gc.collect(); log('texto')
    v=Rapido(W,False); v.v.to(torch.float32)
    for t in falta:
        x=torch.from_numpy(np.array(Image.open(t['img']).convert('RGB').resize((OW,OH),Image.LANCZOS))).permute(2,0,1)[None,:,None].float()/127.5-1
        t['c']=(v.v.encode(x).latent_dist.mode().float()-v.mean)/v.std
        torch.save({'k':chave(t),'emb':t['emb'].clone(),'c':t['c'].clone()},cond(t))
    del v; gc.collect(); log('imagens')
D=DiT(WanTransformer3DModel.from_pretrained(W,subfolder='transformer',torch_dtype=bf).eval()); T=[1000.,757.,522.]
for t in ts:
    g=torch.Generator().manual_seed(t['seed']); lf=(t['F']-1)//4+1; n=lambda:torch.randn((1,48,lf,OH//16,OW//16),generator=g); z=n(); z[:,:,:1]=t['c']; t0=time.time()
    for i,k in enumerate(T):
        x0=z-k/1000*D(z,k,t['emb'])
        if i<2: s=T[i+1]/1000; z=(1-s)*x0+s*n()
        else: z=x0
        z[:,:,:1]=t['c']; log(t['id'],'passo',i+1,round(time.time()-t0))
    torch.save(z,t['lat']+'.tmp'); os.replace(t['lat']+'.tmp',t['lat'])
    # decodifica já (os pesos da difusão são mmap e podem sair do cache) e grava o trecho final em paralelo
    import subprocess; subprocess.run([sys.executable,'decodificar.py',sys.argv[1],t['id']],check=True)
    subprocess.Popen(['nice','-n','10',sys.executable,'montar.py',sys.argv[1],t['id']])
