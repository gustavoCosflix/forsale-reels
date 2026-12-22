"""gerar.py jobs.json : [{"id","prompt","refs":[...],"w","h","seed","steps"}]. Codifica os textos, libera memoria, gera."""
import sys,json,os,time,gc,torch
from PIL import Image
from diffusers import Flux2KleinPipeline
M='/tmp/claude-0/s/150881876499/scratchpad/klein'; O=os.path.dirname(os.path.abspath(__file__))+'/out'; os.makedirs(O,exist_ok=True)
jobs=[j for j in json.load(open(sys.argv[1])) if not os.path.exists(f"{O}/{j['id']}.png")]
torch.set_num_threads(4); dt=torch.bfloat16
t=time.time()
p=Flux2KleinPipeline.from_pretrained(M,transformer=None,vae=None,torch_dtype=dt)
with torch.no_grad():
    for j in jobs: j['emb']=p.encode_prompt(prompt=j['prompt'],device='cpu')[0]
print('texto',round(time.time()-t),flush=True)
del p; gc.collect()
p=Flux2KleinPipeline.from_pretrained(M,text_encoder=None,tokenizer=None,torch_dtype=dt)
for j in jobs:
    t=time.time(); refs=[Image.open(r).convert('RGB') for r in j.get('refs',[])]
    im=p(prompt_embeds=j['emb'],image=refs or None,width=j.get('w',576),height=j.get('h',1024),num_inference_steps=j.get('steps',4),
         guidance_scale=1.0,generator=torch.Generator().manual_seed(j.get('seed',1))).images[0]
    im.save(f"{O}/{j['id']}.png"); print(j['id'],round(time.time()-t),'s',flush=True)
