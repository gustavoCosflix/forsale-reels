"""Completa a base do "2" da camisa em cena04_t5 (na imagem inicial a barra tapava o número e o modelo o deixou cortado)."""
import numpy as np,cv2,os,shutil
S='cena04_t5_s1_cor.npy'; cv2.setNumThreads(1); os.makedirs('v1',exist_ok=True)
if not os.path.exists('v1/'+S): shutil.copy(S,'v1/'+S)
v=np.load('v1/'+S); B=[]; Y0,X0,Y1,X1=580,240,860,470
for q in v:
    c=q[Y0:Y1,X0:X1].astype(int); w=((c.min(-1)>150)&(c.max(-1)-c.min(-1)<60)).astype(np.uint8)
    n,l,s,_=cv2.connectedComponentsWithStats(w); ok=[]
    for i in range(1,n):
        x,y,a,b,ar=s[i]
        if 45<a<90 and 45<b<110 and ar>900: ok.append((ar,x+X0,y+Y0,a,b,q[Y0:Y1,X0:X1][l==i].mean(0)))
    B.append(max(ok,key=lambda o:o[0]) if ok else None)
print([None if b is None else b[1:5] for b in B][::4], sum(b is None for b in B))
T=len(v); ok=[i for i,b in enumerate(B) if b]; f=lambda k:np.interp(range(T),ok,[B[i][k] for i in ok]); x,y,w=f(1),f(2),f(3)
med=lambda a:np.array([np.median(a[max(0,i-1):i+2]) for i in range(T)]); x,y=med(x),med(y); W=np.median(w); g=lambda a:np.array([a[max(0,i-1):i+2].mean() for i in range(T)]); x,y=g(x),g(y)
cor=np.stack([np.interp(range(T),ok,[B[i][5][k] for i in ok]) for k in range(3)],1)
P=np.array([(.17,.93),(.0,1.10),(.0,1.42),(1.0,1.42),(1.0,1.15),(.42,1.15),(.60,.98)])
for i,q in enumerate(v):
    p=np.stack([x[i]+P[:,0]*W,y[i]+P[:,1]*W],1); m=np.zeros(q.shape[:2],np.uint8); cv2.fillPoly(m,[np.round(p*16).astype(np.int32)],255,cv2.LINE_AA,4)
    c=q.astype(int); red=((c[...,0]-np.maximum(c[...,1],c[...,2])>60)&(c[...,1]<110)).astype(np.uint8)
    bl=((c.min(-1)>150)).astype(np.uint8); perm=red.copy(); perm=cv2.morphologyEx(perm|(bl&(m>0)),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)).astype(np.float32)
    a=cv2.GaussianBlur(m.astype(np.float32)/255*cv2.erode(perm,np.ones((3,3))),(0,0),.8)[...,None]
    v[i]=(q*(1-a)+cor[i]*.99*a).round().clip(0,255)
np.save(S,v); cv2.imwrite('z5.jpg',np.hstack([v[i][540:900,200:520] for i in (0,3,8,12,17,25,32,40,60)])[...,::-1])
