# propaganda da piscina: põe o Fareja (fundo verde) na frente da foto real do produto
# comp-piscina.py <p3|p4|p5> [teste]  -> wan/v_<cena>c.mp4 (1080x1920, 24 q/s) ou pisc/t_<cena>.png
import cv2,numpy as np,subprocess,sys
S='/tmp/claude-0/s/170987390195/scratchpad/';k=sys.argv[1];teste=len(sys.argv)>2;L=cv2.INTER_LANCZOS4
f=cv2.imread(S+'ia/dog_PF_21.png');f=cv2.resize(f,(1080,1920),interpolation=L).astype(np.float32)
kit=cv2.imread(S+'pisc/kit.png')
# piscina recortada da foto (fundo branco ligado à borda sai)
P=kit[72:458,55:665].copy();P=cv2.resize(P,None,fx=3,fy=3,interpolation=L)
g=np.zeros((P.shape[0]+2,P.shape[1]+2),np.uint8);q=cv2.copyMakeBorder(P,1,1,1,1,cv2.BORDER_CONSTANT,value=(255,255,255))
m=np.zeros((q.shape[0]+2,q.shape[1]+2),np.uint8);cv2.floodFill(q,m,(0,0),0,(12,)*3,(12,)*3,4|cv2.FLOODFILL_MASK_ONLY|cv2.FLOODFILL_FIXED_RANGE|(255<<8))
A=255-m[2:-2,2:-2]
b=((P.min(2)>228)*255).astype(np.uint8);h_,w_=b.shape;b[int(.45*h_):int(.9*h_),int(.38*w_):int(.66*w_)]=0;b[int(.2*h_):int(.62*h_),int(.12*w_):int(.88*w_)]=0
az=P.astype(int);az=(az[...,0]-az[...,2]>40);az[:int(.86*h_)]=False;A[cv2.dilate(az.astype(np.uint8),np.ones((9,9),np.uint8))>0]=0
A[cv2.dilate(b,np.ones((3,3),np.uint8))>0]=0
_,lb,st,_=cv2.connectedComponentsWithStats((A>0).astype(np.uint8));A[lb!=1+st[1:,4].argmax()]=0
A=cv2.erode(A,np.ones((5,5),np.uint8));A=cv2.GaussianBlur(A,(0,0),1.6)
def poe(F,I,a,x,y):
    h,w=I.shape[:2];x0,y0,x1,y1=max(0,x),max(0,y),min(1080,x+w),min(1920,y+h)
    a=a[y0-y:y1-y,x0-x:x1-x,None].astype(np.float32)/255;F[y0:y1,x0:x1]=F[y0:y1,x0:x1]*(1-a)+I[y0-y:y1-y,x0-x:x1-x]*a
def sombra(F,cx,cy,rx,ry,op):
    z=np.zeros((1920,1080),np.float32);cv2.ellipse(z,(cx,cy),(rx,ry),0,0,360,1,-1);z=cv2.GaussianBlur(z,(0,0),ry*.45);F*=(1-op*z)[...,None]
W=1030;Hh=round(W*P.shape[0]/P.shape[1]);Pi=cv2.resize(P,(W,Hh),interpolation=cv2.INTER_AREA);Ai=cv2.resize(A,(W,Hh),interpolation=cv2.INTER_AREA)
base=f.copy();yp=490
if k!='p4':sombra(base,540,yp+Hh-75,500,75,.5);poe(base,Pi,Ai,25,yp)
cards=[]
if k=='p4':
    from PIL import Image,ImageDraw,ImageFont
    fo=ImageFont.truetype(S+'pisc/M.ttf',46)
    def limpa(z,nome): # tira pedaços dos vizinhos na foto
        b,g_,r=[z[...,j].astype(int) for j in range(3)];X=np.arange(z.shape[1])[None]
        Y=np.arange(z.shape[0])[:,None];d=np.zeros(z.shape[:2],bool)
        if nome=='Capa':d=(b-r>18)|(z.min(2)>170)
        if nome[0]=='E':d=(z.max(2)<95)|((X<84)&(abs(b-r)<40))|(r-b>12)|((Y<24)&(X>380))
        if nome=='Filtro':d=((Y<40)&(b-r<15)&(z.max(2)<235))|((X>225)&(Y>400)&(b-r<40))
        if nome=='Bomba':d=(Y<40)&(X>230)
        z[cv2.dilate(d.astype(np.uint8),np.ones((5,5),np.uint8))>0]=255
        if nome!='Filtro':
            _,lb,st,_=cv2.connectedComponentsWithStats((z.min(2)<238).astype(np.uint8));z[cv2.dilate((lb==1+st[1:,4].argmax()).astype(np.uint8),np.ones((7,7),np.uint8))==0]=255
        ys,xs=np.where(z.min(2)<238);return Image.fromarray(cv2.cvtColor(z[ys.min():ys.max()+1,xs.min():xs.max()+1],cv2.COLOR_BGR2RGB))
    for n,(nome,(x0,y0,x1,y1),t) in enumerate([('Bomba',(104,425,218,610),.55),('Filtro',(216,440,312,612),1.12),('Escada e forro',(425,403,698,606),1.6),('Capa',(398,578,604,700),2.12)]):
        c=Image.new('RGB',(450,370),'white');i=limpa(cv2.resize(kit[y0:y1,x0:x1],None,fx=3,fy=3,interpolation=L),nome);e=min(390/i.width,255/i.height);i=i.resize((round(i.width*e),round(i.height*e)),3)
        c.paste(i,((450-i.width)//2,20+(255-i.height)//2));d=ImageDraw.Draw(c);d.text((225,322),nome,font=fo,fill=(35,35,35),anchor='mm')
        a=Image.new('L',(450,370),0);ImageDraw.Draw(a).rounded_rectangle((0,0,449,369),42,fill=255)
        cards.append((cv2.cvtColor(np.array(c),cv2.COLOR_RGB2BGR),np.array(a),75+n%2*480,490+n//2*400,t))
def back(u):u=min(1,max(0,u));return 1+2.7*(u-1)**3+1.7*(u-1)**2
def chave(z):
    z=z.astype(np.float32);b,gg,r=cv2.split(z);x=gg-np.maximum(r,b);a=1-np.clip((x-95)/85,0,1);a=cv2.GaussianBlur(a,(0,0),.7);a=np.clip((a-.25)/.7,0,1)
    v=(x>165).astype(np.uint8);_,lb,st,_=cv2.connectedComponentsWithStats(v);v=(st[:,4]>300)[lb]&(lb>0) # fundo de verdade; reflexo verde no corpo não vira buraco
    a=np.where(cv2.distanceTransform((~v).astype(np.uint8),cv2.DIST_L2,5)>5,1,a).astype(np.float32)
    z[...,1]=np.minimum(gg,np.maximum(r,b)*.5+np.maximum(np.minimum(r,b),(r+b)/2)*.5+4);return z,a*255
pos={'p3':(900,259,1810),'p4':(740,520,1850),'p5':(860,310,1820)}[k] # altura do quadro do cão, centro x, y dos pés
def quadro(z,t):
    F=base.copy()
    for c,a,x,y,t0 in cards:
        s=back((t-t0)/.3)
        if s<=.05:continue
        c2=cv2.resize(c,None,fx=s,fy=s,interpolation=cv2.INTER_AREA);a2=cv2.resize(a,(c2.shape[1],c2.shape[0]));poe(F,c2,a2,x+225-c2.shape[1]//2,y+185-c2.shape[0]//2)
    H,cx,pe=pos;z=z[:,::-1] if k=='p3' else z;z=cv2.resize(z,(round(z.shape[1]*H/z.shape[0]),H),interpolation=L if H>z.shape[0] else cv2.INTER_AREA);z,a=chave(z)
    ys=np.where(a.max(1)>128)[0];y=pe-pb if (pb:=globals().setdefault('PB',int(ys.max()))) else 0
    sombra(F,cx,pe-22,210 if k!='p4' else 300,26,.45);poe(F,z,a,cx-z.shape[1]//2,y);return np.clip(F,0,255).astype(np.uint8)
if teste:cv2.imwrite(S+f'pisc/t_{k}.png',quadro(cv2.imread(S+f'wan/q_{k}.png'),9))
else:
    c=cv2.VideoCapture(S+f'wan/v_{k}.mp4');o=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 24 -i - -crf 8 -preset fast -pix_fmt yuv420p {S}wan/v_{k}c.mp4'.split(),stdin=subprocess.PIPE);n=0
    while 1:
        ok,z=c.read()
        if not ok:break
        o.stdin.write(quadro(z,n/24).tobytes());n+=1
    o.stdin.close();o.wait();print(k,n)
