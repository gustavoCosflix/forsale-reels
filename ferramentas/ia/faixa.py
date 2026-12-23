"""Recoloca as letras da faixa (o vídeo trocou TORNEIO por TORNELC) usando a imagem inicial, alinhada quadro a quadro."""
import numpy as np,cv2
from PIL import Image
from comum import *
import sys
# faixa.py TRECHO: (janela de alinhamento, polígono do texto) na posição do vídeo
CFG={'cena04_t1':((20,150,250,640),[[378,34],[508,28],[512,88],[382,98]]),'cena05_t1':((45,160,130,610),[[250,62],[574,50],[576,144],[270,160]])}
ID=sys.argv[1]; cv2.setNumThreads(1); S=ID+'_s1_cor.npy'
if not os.path.exists('v1/'+S): import shutil; os.makedirs('v1',exist_ok=True); shutil.copy(S,'v1/'+S)
v=np.load('v1/'+S); r=np.array(Image.open(V2+'/quadros/'+ID+'.png').convert('RGB').resize((OW,OH),Image.LANCZOS))
g=lambda q:cv2.GaussianBlur(cv2.cvtColor(q,cv2.COLOR_RGB2GRAY),(0,0),1.2).astype(np.float32)
(Y0,Y1,X0,X1),PL=CFG[ID]; R=g(r); M=np.zeros((OH,OW),np.float32); cv2.fillPoly(M,[np.array(PL)],1); M=cv2.GaussianBlur(M,(0,0),4)[...,None]
Hs=[]; A=np.float32([[1,0,0],[0,1,0]])
for q in v:
    c,A=cv2.findTransformECC(g(q)[Y0:Y1,X0:X1],R[Y0:Y1,X0:X1],A,cv2.MOTION_AFFINE,(3,200,1e-6),None,5); Hs.append((c,A.copy()))
print('corr',min(h[0] for h in Hs))
T=np.float32([[1,0,X0],[0,1,Y0],[0,0,1]]); Ti=np.linalg.inv(T)
for i,q in enumerate(v):
    H=(T@np.vstack([Hs[i][1],[0,0,1]])@Ti)[:2].astype(np.float32); w=cv2.warpAffine(r,H,(OW,OH),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP).astype(np.float32); m=M[...,0]>.5
    for k in range(3): # mesma luz/contraste do quadro
        a=np.percentile(w[m][:,k],[8,80]); b=np.percentile(q[m][:,k],[8,80]); w[...,k]=(w[...,k]-a[0])*(b[1]-b[0])/(a[1]-a[0]+1e-3)+b[0]
    f=M*min(1,i/2) if i<2 else M; v[i]=(q*(1-f)+w.clip(0,255)*f).round().clip(0,255)
np.save(S,v); cv2.imwrite('faixa.jpg',np.vstack([v[i][0:200] for i in (0,4,12,45)])[...,::-1])
