# Trilha original sintetizada + voz + efeitos. uso: trilha_som.py pasta_videos saida.wav
import sys,glob,subprocess,wave,numpy as np
from plano import *
R=48000;N=int(FIM*R);rng=np.random.default_rng(3);mus=np.zeros((N+4*R,2));fx=mus.copy();voz=np.zeros(N+4*R);dron=voz.copy()
def ff(f,a,b,af):
    p=glob.glob(f'{sys.argv[1]}/{f}*.mp4')[0]
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-af',f'{af},atrim={a}:{b}','-ac','1','-ar',str(R),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).astype(float)
T=lambda d:np.arange(int(d*R))/R
hz=lambda m:440*2**((m-69)/12)
def put(bus,t,s,pan=.5,g=1):
    i=int(t*R)
    if i<0 or i>=N:return
    s=s[:len(bus)-i]*g
    if bus.ndim==1:bus[i:i+len(s)]+=s
    else:bus[i:i+len(s),0]+=s*np.sqrt(1-pan)*1.41;bus[i:i+len(s),1]+=s*np.sqrt(pan)*1.41
def lp(x,fc):
    X=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/R);return np.fft.irfft(X/(1+(f/fc)**4),len(x))
def hp(x,fc):return x-lp(x,fc)
def saw(f,t):return sum(np.sin(2*np.pi*f*k*t)/k for k in range(1,9))
def kick():t=T(.32);return np.sin(2*np.pi*(46*t+7*(1-np.exp(-t*28))))*np.exp(-t*10)
def clap():t=T(.2);x=hp(rng.standard_normal(len(t)),1200);return x*np.exp(-t*24)*.35
def hat(d=60):t=T(.09);return hp(rng.standard_normal(len(t)),7000)*np.exp(-t*d)*.22
def pluck(m,d=.45):t=T(d);return lp(saw(hz(m),t)*np.exp(-t*9),3200)*np.minimum(1,t*400)
def bass(m,d):t=T(d);return (np.sin(2*np.pi*hz(m)*t)+.35*np.sin(4*np.pi*hz(m)*t))*np.minimum(1,t*200)*np.minimum(1,(d-t)*60)
def pad(ns,d):t=T(d);return lp(sum(saw(hz(n)*q,t) for n in ns for q in(.996,1.004)),1500)*np.minimum(1,t*5)*np.minimum(1,(d-t)*5)
prog=[(45,[69,72,76]),(41,[65,69,72]),(48,[67,72,76]),(43,[67,71,74])]
nb=int(FIM/B)+1
for n in range(nb):
    t=n*B;b,c=prog[n//4%4];cheio=n>=24;fim=t>P+9.5
    if n%4==0:
        put(mus,t,pad(c,4*B),.35,.035 if not cheio else .05)
    if n>=4 and not(22<=n<24):put(mus,t,kick(),.5,.75 if cheio else .5)
    if n>=8 and n%2==1 and n!=23:put(mus,t,clap(),.55,.9 if cheio else .5)
    put(mus,t+B/2,hat(),.65,.8)
    if cheio:
        for q in(.25,.75):put(mus,t+q*B,hat(90),.35,.45)
    for q in((0,.5,.75) if cheio else (0,.5)):put(mus,t+q*B,bass(b,B*.24 if cheio else B*.4),.5,.32)
    for j in range(2 if not cheio else 4):
        put(mus,t+j*B/(2 if not cheio else 4),pluck(c[(n*3+j*2)%3]+(12 if (n+j)%4==3 else 0)),.25+.5*(j%2),.11 if cheio else .09)
# bombeio da trilha com o bumbo depois da virada
i=np.arange(N+4*R)/R;mus[:]*=np.where(i>=DROP,.55+.45*np.minimum(1,(i%B)/(.55*B)),1)[:,None]
def whoosh(d=.42):
    t=T(d);x=rng.standard_normal(len(t));e=np.sin(np.pi*(t/d))**3;return (lp(hp(x,500),2500)+.4*hp(x,3000)*(t/d))*e
for s in TOMADAS[1:]:put(fx,s[0]-.24,whoosh(),.5,.16)
t=T(2*B);put(fx,DROP-2*B,hp(rng.standard_normal(len(t)),1500)*(t/t[-1])**2.5,.5,.16)
t=T(1.4);boom=np.sin(2*np.pi*(38*t+9*(1-np.exp(-t*12))))*np.exp(-t*3.5)
put(fx,DROP,boom,.5,.7);put(fx,P+9.58,boom,.5,.45)
def pop(f):t=T(.14);return np.sin(2*np.pi*f*t*(1+t*3))*np.exp(-t*32)
for a,f in[(P+1.55,880),(P+4.3,660),(P+10.0,660),(P+10.5,880),(P+11.1,1175)]:put(fx,a,pop(f),.5,.3)
ch='highpass=f=120,afftdn=nr=14:nf=-42,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=1.2:g=3'
for f,a,b,t0 in VOZ:
    s=ff(f,a,b,ch).copy();k=int(.02*R);s[:k]*=np.linspace(0,1,k);s[-k:]*=np.linspace(1,0,k)
    q=s[:len(s)//2400*2400].reshape(-1,2400);r=np.sqrt((q**2).mean(1));s*=.13/np.sqrt((r[r>.3*r.max()]**2).mean());put(voz,t0,s)
s=ff('9867',0,4,'highpass=f=180').copy();s*=np.minimum(1,T(len(s)/R)[:len(s)]*8)*np.linspace(1,.2,len(s));put(dron,DROP,s,g=.05/np.sqrt((s**2).mean()))
def comp(x,th=.16,ra=3.5):  # compressor simples com envelope de 10 ms / 120 ms
    h=480;p=np.abs(x[:len(x)//h*h]).reshape(-1,h).max(1);e=np.zeros(len(p));v=0
    for j,y in enumerate(p):v=y if y>v else v*.92+y*.08;e[j]=v
    g=np.where(e>th,(e/th)**(1/ra-1),1);return x*np.interp(np.arange(len(x)),np.arange(len(g))*h,g),np.interp(np.arange(len(x)),np.arange(len(e))*h,e)
v,env=comp(voz);v*=1.5
duck=1-.84*np.clip(env/.06,0,1);w=int(.12*R);duck=np.convolve(duck,np.ones(w)/w,'same')
mus*=.30/np.sqrt((mus[int(DROP*R):int(P*R)]**2).mean())*.36
o=mus*duck[:,None]+fx*.8+(v+dron)[:,None];o=o[:N];k=int(.5*R);o[-k:]*=np.linspace(1,0,k)[:,None]
o=np.tanh(o*1.1);o*=.9/abs(o).max()
w=wave.open(sys.argv[2],'wb');w.setparams((2,2,R,0,'NONE',''));w.writeframes((o*32767).astype('<i2').tobytes())
V=np.sqrt((v[voz!=0]**2).mean());Mv=np.sqrt(((mus*duck[:,None])[:N][voz[:N]!=0]**2).mean());print('trilha sob a voz: %.1f dB'%(20*np.log10(Mv/V)))
