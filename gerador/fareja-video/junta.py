# corpo do vídeo gerado + boca no tempo da voz. saída: comp.npy (quadros RGB) e comp.mp4
import numpy as np,cv2,wave,subprocess
cap=cv2.VideoCapture('s81.mp4');V=[]
while 1:
    ok,f=cap.read()
    if not ok:break
    V.append(f)
N=53;mapa=np.interp(np.arange(N),[0,23,35,52],[0,18,30,47.4])
a=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i','../cb/A0.wav','-ac','1','-ar','24000','-f','s16le','-'],capture_output=True).stdout,'<i2').astype(float)
e=np.array([np.sqrt((a[max(0,int((k-.5)*1000)):int((k+.5)*1000)]**2).mean()) for k in range(N)]);e=np.clip(e/np.percentile(e,92),0,1)
m=np.clip((np.convolve(np.pad(e,1,'edge'),[.2,.6,.2],'valid')-.08)*1.15,0,1);print(np.round(m,1))
K=np.array([0,3,15,22,27,33,37,41,46,48]);cx=np.interp(mapa,K,[244,244,244,262,300,308,312,312,318,322]);cy=np.interp(mapa,K,[408,408,405,408,408,406,403,404,420,428])
Y,X=np.mgrid[:832,:480].astype(np.float32);out=[]
for k in range(N):
    s=mapa[k];im=V[int(round(s))];nat=np.interp(s,[15,16.5,20.5,22,27,28.5,31.5,33],[0,1,1,0,0,1,1,0])  # aqui a boca já abre sozinha
    w,h,ab=72,38,30;u=(X-cx[k])/w;lin=cy[k]-6*u**2+2;pf=np.clip(1-u**2,0,1)**.8
    d=ab*(m[k]*1.35-.35)*(1-nat)*pf;q=np.clip(1-(np.clip((Y-lin)/h,0,3)-1)/1.6,0,1);dl=d*np.where((Y-lin)<h,1,q*q*(3-2*q))
    src=np.where(Y>lin+d,Y-dl,np.minimum(Y,lin)).astype(np.float32);o=cv2.remap(im,X,src,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(float)
    A=(np.clip(np.minimum(Y-lin,lin+d-Y)/2,0,1)*(d>2))[...,None];p=np.clip((Y-lin)/np.maximum(d,1),0,1);ins=np.stack([14+10*p,10+10*p,35+60*p],-1)
    out.append(np.clip(o*(1-A)+ins*A,0,255).astype(np.uint8))
o=np.stack(out);np.save('comp.npy',o[...,::-1]);np.save('mapa.npy',mapa)
