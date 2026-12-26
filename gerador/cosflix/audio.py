# Anúncio do Cosflix Player: junta as falas, faz a trilha eletrônica (original) e os cliques do menu.
# uso: audio.py pasta_das_falas saida.wav saida.js ; pasta tem f0.wav.. (44,1 kHz mono) e textos.json
import sys,json,wave,numpy as np
P,O,J=sys.argv[1:4];R=44100;T=json.load(open(P+'/textos.json'))
def le(f):
    w=wave.open(f);return np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)/32768
C=[0];V=[];pal=[];U=len(T)-1
for i,t in enumerate(T):
    a=le(f'{P}/f{i}.wav');a=a/abs(a).max()*.85;ini=.35 if i==0 else .12
    d=round((ini+len(a)/R+(1.9 if i==U else .3))*30)/30
    s=np.zeros(int(round(d*R)));s[int(ini*R):int(ini*R)+len(a)]=a
    ws=t.split();p=[len(w)+1.5+(4 if w[-1] in '.!?:' else 2 if w[-1]==',' else 0) for w in ws];p[-1]-=4;k=len(a)/R/sum(p);x=ini;W=[]
    for w,q in zip(ws,p):W.append([w,round(x,2)]);x+=q*k
    pal.append(W);C.append(C[-1]+d);V.append(s)
# navegação do menu: [tempo, cartão] (0 ao vivo, 1 filmes, 2 séries, 3 playlists, 4 configurações)
q=lambda i,n:C[i]+next(x[1] for x in pal[i] if x[0].lower().startswith(n))
NAV=[[0,1],[.7,2],[1.2,3],[q(3,'ao'),0],[q(3,'filmes'),1],[q(3,'séries'),2],[C[4]+.25,3],[C[4]+.9,4],[C[5],3]]
v=np.concatenate(V);N=len(v);M=np.zeros(N+3*R);B=60/104;hz=lambda m:440*2**((m-69)/12);rng=np.random.default_rng(5)
def ad(t,s):
    i=int(t*R)
    if i<N:M[i:i+len(s)]+=s[:len(M)-i]
def nota(m,d,g,b=6):
    t=np.arange(int(d*R))/R;return g*sum(np.sin(2*np.pi*hz(m)*n*t)/n**1.6 for n in(1,2,3))*np.exp(-t*b)*np.minimum(1,t*300)
for c in range(int(N/R/B/4)+1):
    b,n=[(33,[57,60,64]),(29,[57,60,65]),(36,[55,60,64]),(31,[55,59,62])][c%4]
    for k in range(4):
        t0=(c*4+k)*B;t=np.arange(int(.28*R))/R
        ad(t0,.55*np.sin(2*np.pi*(46*t+5*(1-np.exp(-t*28))))*np.exp(-t*13))
        for h in(0,.5):ad(t0+h*B,nota(b+12,.3,.22,9))
        h=np.arange(int(.05*R));ad(t0+.5*B,.05*np.diff(rng.standard_normal(len(h)+1))*np.exp(-h/R*90))
    for k in range(16):ad((c*4+k/4)*B,nota(n[[0,1,2,1][k%4]]+12*(1+(k%8>3)),.35,.075))
M=M[:N];M*=.5/abs(M).max();env=np.convolve(abs(v),np.ones(4410)/4410,'same');M*=.42-.3*np.minimum(1,env/.08);f=int(.8*R);M[-f:]*=np.linspace(1,0,f)
x=v+M
for t0,_ in NAV[1:]:
    t=np.arange(int(.05*R))/R;i=int(t0*R);x[i:i+len(t)]+=.16*np.sin(2*np.pi*1250*t)*np.exp(-t*90)
x*=.89/abs(x).max();w=wave.open(O,'wb');w.setparams((1,2,R,0,'NONE',''));w.writeframes((x*32767).astype('<i2').tobytes())
open(J,'w').write('C='+json.dumps(C)+';const PAL='+json.dumps(pal,ensure_ascii=False)+',NAV='+json.dumps(NAV)+';\n');print('duracao',C[-1])
