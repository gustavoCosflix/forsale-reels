# Trilha original sintetizada (sem direitos de terceiros). uso: trilha.py segundos saida.wav
import sys,wave,numpy as np
D=float(sys.argv[1]);R=44100;o=np.zeros(int(D*R)+R);B=60/112;rng=np.random.default_rng(1)
def add(t,s):
    i=int(t*R)
    if i<len(o):s=s[:len(o)-i];o[i:i+len(s)]+=s
def T(d):return np.arange(int(d*R))/R
ch=[[57,60,64],[53,57,60],[48,52,55],[55,59,62]];n=0
while n*B<D:
    t=T(.25);add(n*B,.7*np.sin(2*np.pi*(48*t+6*(1-np.exp(-t*30))))*np.exp(-t*14))
    t=T(.05);add((n+.5)*B,.1*rng.standard_normal(len(t))*np.exp(-t*90))
    c=ch[n//4%4];t=T(.5)
    for j in range(2):
        f=440*2**((c[(n*2+j)%3]+12-69)/12);add((n+j/2)*B,.16*(np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t))*np.exp(-t*8)*np.minimum(1,t*200))
    f=440*2**((c[0]-12-69)/12);add(n*B,.25*np.sin(2*np.pi*f*t)*np.exp(-t*4)*np.minimum(1,t*200));n+=1
o=o[:int(D*R)];o*=.6/abs(o).max();k=int(.4*R);o[-k:]*=np.linspace(1,0,k)
w=wave.open(sys.argv[2],'wb');w.setparams((1,2,R,0,'NONE',''));w.writeframes((o*32767).astype('<i2').tobytes())
