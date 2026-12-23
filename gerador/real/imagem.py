# uso: imagem.py pasta_estab pasta_telas ig|fb quadro_inicial quadro_final saida.mp4 [passo]
import sys,subprocess,os,numpy as np,cv2
from plano import *
E_,Tl,v,a,b,out=sys.argv[1:7];a=int(a);b=int(b);st=int(sys.argv[7]) if len(sys.argv)>7 else 1
cv2.setNumThreads(1);W,H=1080,1920;ini=[s[0] for s in TOMADAS]+[FIM];cap={}
def quadro(f,n):
    if f not in cap:cap[f]=[cv2.VideoCapture(f'{E_}/{f}.mp4'),-1,None]
    c=cap[f]
    if n<c[1]:c[0].set(cv2.CAP_PROP_POS_FRAMES,0);c[1]=-1
    while c[1]<n:
        ok,q=c[0].read()
        if not ok:break
        c[1]+=1;c[2]=q
    return c[2]
x=np.arange(256)/255.;curva=np.clip(255*(x+.07*np.sin(2*np.pi*(x-.5))*.9+.012),0,255).astype(np.uint8)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);vin=(1-.10*np.clip(((xx/W-.5)**2+(yy/H-.5)**2)*2-.25,0,1))[...,None]
enc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-threads','1','-crf','18','-g','30','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out],stdin=subprocess.PIPE)
for n in range(a,b,st):
    t=n/30;i=max(j for j in range(len(TOMADAS)) if t>=ini[j]-1e-4);t0,f,e,z0,z1,fx,fy=TOMADAS[i];u=t-t0;d=ini[i+1]-t0
    q=quadro(f,int(round((e+u)*30)));h,w=q.shape[:2]
    z=z0+(z1-z0)*u/d
    if i:z*=1+.16*np.exp(-u*16)          # impacto na entrada do corte
    s=z*max(W/w,H/h);cx=np.clip(fx*w,W/2/s,w-W/2/s);cy=np.clip(fy*h,H/2/s,h-H/2/s)
    g=cv2.warpAffine(q,np.float32([[s,0,W/2-cx*s],[0,s,H/2-cy*s]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    if i and u<.1:k=int((.1-u)*600)|1;g=cv2.blur(g,(k,1))
    if i==len(TOMADAS)-1:g=cv2.GaussianBlur(g,(0,0),9)
    else:g=cv2.addWeighted(g,1.45,cv2.GaussianBlur(g,(0,0),2.2),-.45,0)
    g=cv2.LUT(g,curva);y=cv2.cvtColor(cv2.cvtColor(g,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR)
    g=(y+(g.astype(np.float32)-y)*1.16)*np.float32([.975,1,1.02])*vin
    p=f'{Tl}/{v}-{n:04d}.png'
    if not os.path.exists(p):p=f'{Tl}/ig-{n:04d}.png'
    o=cv2.imread(p,cv2.IMREAD_UNCHANGED).astype(np.float32);al=o[...,3:]/255
    enc.stdin.write(np.clip(g*(1-al)+o[...,:3]*al,0,255).astype(np.uint8).tobytes())
enc.stdin.close();sys.exit(enc.wait())
