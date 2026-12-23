"""partes.py N [N...]: monta v2/parteNN.mp4 (~10 s) a partir dos trechos decodificados, cortando no tempo do capítulo inteiro."""
import wave
from montar import *
LIM=[0,10.93,20.61,30.95,41.6667,52.45,61.20,69.8333]
def capitulo():
    d=json.load(open(R+'/audio/tempos.json')); q=[];x=0
    for c in sorted(k for k in d if k.startswith('cena')): q.append((c,x,d[c]['quadros'])); x+=d[c]['quadros']
    return q,x
def audio(cs,arq=P+'/capitulo.wav'):
    o=[]; 
    for c,_,n in cs:
        w=wave.open(f'{R}/audio/{c}_mix.wav'); sr,ch=w.getframerate(),w.getnchannels(); assert w.getsampwidth()==2; a=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,ch)
        m=round(n*sr/FPS); o.append(np.vstack([a[:m],np.zeros((max(0,m-len(a)),ch),np.int16)]))
    o=np.vstack(o); w=wave.open(arq,'w'); w.setnchannels(ch); w.setsampwidth(2); w.setframerate(sr); w.writeframes(o.tobytes()); w.close(); return arq
def todos(cs):
    r=[]
    for c,x,n in cs:
        if os.path.exists(f'{V2}/quadros/{c}.json'):
            for t in sementes(cena(c)[0]): t['A'],t['B']=t['a']+x,t['b']+x; r.append(t)
    return r
if __name__=='__main__':
    cs,X=capitulo(); L=[round(l*FPS) for l in LIM]; assert L[-1]==X; ts=todos(cs); mix=audio(cs)
    for n in map(int,sys.argv[1:]):
        a,b=L[n-1],L[n]; u=[t for t in ts if t['B']>a and t['A']<b]; assert sum(min(b,t['B'])-max(a,t['A']) for t in u)==b-a,'faltam trechos'
        with ProcessPoolExecutor(3) as ex: S=list(ex.map(tratar,u))
        g=[]
        def fr():
            for t,s in zip(u,S):
                d=AJ.get(t['id'],{}).get('desl',0); v=np.load(s,mmap_mode='r'); i,j=max(a,t['A'])-t['A'],min(b,t['B'])-t['A']; esc=set(np.linspace(i,j-1,5).astype(int))
                for k in range(i,j):
                    f=v[min(k+d,len(v)-1)]
                    if k in esc:
                        im=Image.fromarray(cv2.resize(f,(264,468),interpolation=cv2.INTER_AREA)); ImageDraw.Draw(im).text((5,5),f"{t['id']} {(t['A']+k-a)/FPS:.2f}s",fill='yellow',stroke_width=2,stroke_fill='black'); g.append(np.array(im))
                    yield f
        gravar(f'{V2}/parte{n:02d}.mp4',fr(),b-a,a,mix)
        g+=[np.zeros_like(g[0])]*(-len(g)%10); Image.fromarray(np.vstack([np.hstack(g[i:i+10]) for i in range(0,len(g),10)])).save(f'{V2}/parte{n:02d}_folha.jpg',quality=88); print('parte',n,b-a,'quadros',(b-a)/FPS,'s')
