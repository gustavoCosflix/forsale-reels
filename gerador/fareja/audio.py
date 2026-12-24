# junta as falas do Fareja, faz a trilha brincalhona (original) e mede a boca quadro a quadro
# uso: audio.py pasta_das_falas saida.wav saida.js ; pasta tem f0.wav.. (44,1 kHz mono) e textos.json
import sys,json,wave,numpy as np
P,O,J=sys.argv[1:4];R=44100;T=json.load(open(P+'/textos.json'))
def le(f):
    w=wave.open(f);return np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)/32768
V=[];C=[0];cenas=[]
for i,t in enumerate(T):
    a=le(f'{P}/f{i}.wav');a=a/abs(a).max()*.85;ini=.12;d=ini+len(a)/R+(.7 if i==len(T)-1 else .22);d=round(d*30)/30
    s=np.zeros(int(d*R)+1);s[int(ini*R):int(ini*R)+len(a)]=a;s=s[:int(d*R)]
    e=[float(np.sqrt((s[int(k*R/30):int((k+1)*R/30)]**2).mean())) for k in range(int(round(d*30)))];m=np.percentile(e,95)
    e=[round(min(1,x/m),2) for x in e]
    # tempo de cada palavra, proporcional ao tamanho, com pausa na pontuação
    ws=t.split();p=[len(w)+1.5+(4 if w[-1] in '.!?:' else 2 if w[-1]==',' else 0) for w in ws];p[-1]-=4;k=len(a)/R/sum(p);x=ini;W=[]
    for w,q in zip(ws,p):W.append([w,round(x,2)]);x+=q*k
    cenas.append({'boca':e,'pal':W});C.append(C[-1]+d);V.append(s)
v=np.concatenate(V);N=len(v);M=np.zeros(N+R*2);B=60/112;hz=lambda m:440*2**((m-69)/12)
def ad(t,s):
    i=int(t*R)
    if i<N:M[i:i+len(s)]+=s[:len(M)-i]
def pluc(m,g):
    t=np.arange(int(.35*R))/R;return g*(np.sin(2*np.pi*hz(m)*t)+.4*np.sin(4*np.pi*hz(m)*t)+.15*np.sin(6*np.pi*hz(m)*t))*np.exp(-t*11)*np.minimum(1,t*400)
rng=np.random.default_rng(3);c=0
while c*4*B<N/R:
    b,n=[(36,[60,64,67]),(33,[60,64,69]),(38,[62,65,69]),(31,[59,62,67])][c%4];t0=c*4*B
    for q in range(4):
        ad(t0+q*B,pluc(b+(0 if q%2==0 else 7),.5))
        for z in n:ad(t0+(q+.5)*B,pluc(z,.13))
        k=np.arange(int(.05*R));ad(t0+(q+.5)*B,.05*rng.standard_normal(len(k))*np.exp(-k/R*90))
    for q,z in zip([0,.75,1.5,2.5,3],[n[2],n[1],n[2],n[0]+12,n[2]]):ad(t0+q*B,pluc(z+12,.16))
    c+=1
M=M[:N];M*=.5/abs(M).max()
env=np.convolve(abs(v),np.ones(4410)/4410,'same');M*=.42-.2*np.minimum(1,env/.08);f=int(.6*R);M[-f:]*=np.linspace(1,0,f)
x=v+M;x*=.89/abs(x).max()
w=wave.open(O,'wb');w.setparams((1,2,R,0,'NONE',''));w.writeframes((x*32767).astype('<i2').tobytes())
open(J,'w').write('C='+json.dumps(C)+';const D_='+json.dumps(cenas,ensure_ascii=False)+';\n');print('duracao',C[-1])
