import json,os,cv2,numpy as np
W='../wan/';R='/home/user/forsale-reels/gerador/'
def le(f):
    c=cv2.VideoCapture(f);o=[]
    while 1:
        k,x=c.read()
        if not k:return o
        o.append(x)
A,B=le(W+'sf.mp4'),le(W+'s2f.mp4');D=R+'_v/fareja-novo';os.makedirs(D,exist_ok=True);n=0
for k in range(int(4.72*30)):
    t=k/30-.12
    if t<2.4:im=A[int(np.interp(t,[0,1.7,2.4],[0,40.8,52]))]
    else:im=B[min(52,int((t-2.4)*24+1e-6))]
    h=1920;w=round(im.shape[1]*h/im.shape[0]);im=cv2.resize(im,(w,h),interpolation=cv2.INTER_LANCZOS4);x=(w-1080)//2;im=im[:,x:x+1080]
    im=cv2.addWeighted(im,1.45,cv2.GaussianBlur(im,(0,0),2.4),-.45,0);n+=1;cv2.imwrite(f'{D}/{n:04d}.jpg',im,[1,94])
s=open('dados.js').read();d=json.loads(s[s.index('D_=')+3:].rstrip().rstrip(';'))
P=[('Humano,',.0),('os',.8),('fogos',.92),('estão',1.3),('chegando!',1.54),('E',2.42),('eu',2.48),('já',2.6),('me',2.74),('escondi!',2.84)]
d[0]['pal']=[[a,round(b+.12,2)] for a,b in P]
f=open(R+'fareja/fogos.js').read();f=f[:f.index('const S=[')]
f+=f"""// cenas geradas em vídeo (quadros em gerador/_v/, não versionados)
const video=(p,n,u)=>`<div class=q><img decoding=sync src="_v/${{p}}/${{String(Math.max(1,Math.min(n,Math.floor(u*30+1e-6)+1))).padStart(4,'0')}}.jpg"></div>`;
const s0={{h:'',cena:u=>video('fareja-novo',{n},u),html:u=>tit+leg(0,u)+ia}},S=[s0,s0]; // o montador pede ao menos duas cenas; só a primeira é usada
"""
open(R+'roteiro-fareja-novo.js','w').write('C=[0,9,18];const D_='+json.dumps(d,ensure_ascii=False)+';\n'+f);print(n)
