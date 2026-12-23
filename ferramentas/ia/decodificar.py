"""decodificar.py cenaNN: latentes -> quadros uint8 (.npy), VAE oficial."""
import sys,os,time,subprocess,torch,numpy as np
from comum import *; from vae_rapido import Rapido
torch.set_num_threads(4); torch.set_grad_enabled(False); log=lambda *a:print(time.strftime('%H:%M:%S'),*a,flush=True); R_=None
for t in sementes(cena(sys.argv[1])[0]):
    if len(sys.argv)>2 and t['id'] not in sys.argv[2:]: continue
    if os.path.exists(t['cru']) or not os.path.exists(t['lat']): continue
    R_=R_ or Rapido(W); t0=time.time(); o=[]
    for b in R_(torch.load(t['lat'],weights_only=True)): o.append(((b+1)*127.5).round().byte().numpy())
    np.save(t['cru']+'.tmp.npy',np.concatenate(o)); os.replace(t['cru']+'.tmp.npy',t['cru']); log(t['id'],'decodificado',sum(map(len,o)),'quadros',round(time.time()-t0),'s')
    subprocess.Popen(['nice','-n','10',sys.executable,'montar.py',sys.argv[1],t['id']])
