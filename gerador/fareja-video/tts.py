# voz do Fareja: python tts.py <ref.wav|-> <prefixo> <exagero> <cfg> <semente> texto...
import sys,torch,time,soundfile as sf
from pathlib import Path
from safetensors.torch import load_file
from chatterbox import mtl_tts as M
torch.set_num_threads(4);d=Path('.')
ve=M.VoiceEncoder();ve.load_state_dict(load_file(d/'ve.safetensors'));ve.eval()
t3=M.T3(M.T3Config.multilingual());t3.load_state_dict(load_file(d/'t3_mtl23ls_v2.safetensors'));t3.eval()
g=M.S3Gen();print(g.load_state_dict(load_file(d/'s3gen.safetensors'),strict=False));g.eval()
m=M.ChatterboxMultilingualTTS(t3,g,ve,M.MTLTokenizer(str(d/'grapheme_mtl_merged_expanded_v1.json')),'cpu',conds=M.Conditionals.load(d/'conds.pt',map_location=torch.device('cpu')))
ref,pre,ex,cfg,sem=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),int(sys.argv[5])
if ref!='-':m.prepare_conditionals(ref,exaggeration=ex)
for i,t in enumerate(sys.argv[6:]):
    a=time.time();torch.manual_seed(sem);w=m.generate(t,language_id='pt',exaggeration=ex,cfg_weight=cfg);sf.write(f'{pre}{i}.wav',w[0].numpy(),m.sr);print(pre,i,round(w.shape[1]/m.sr,2),'s em',round(time.time()-a),flush=True)
