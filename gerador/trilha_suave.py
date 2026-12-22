# Trilha original suave (sem direitos de terceiros). uso: trilha_suave.py segundos saida.wav
import sys,wave,numpy as np
D=float(sys.argv[1]);R=44100;N=int(D*R);L=np.zeros(N+8*R);Rr=L.copy();B=60/84
hz=lambda m:440*2**((m-69)/12)
def add(t,s,p=.5):
    i=int(t*R)
    if i>=N:return
    L[i:i+len(s)]+=s*(1-p);Rr[i:i+len(s)]+=s*p
def pad(m,d):
    t=np.arange(int((d+.8)*R))/R;e=np.minimum(1,t/.6)*np.minimum(1,(d+.8-t)/.8)
    return sum(np.sin(2*np.pi*hz(m)*x*t) for x in(.998,1.002))*e*.05
def tecla(m,v):
    t=np.arange(int(2*R))/R;f=hz(m)
    return v*(np.sin(2*np.pi*f*t)+.25*np.sin(4*np.pi*f*t)*np.exp(-t*4))*np.exp(-t*2.6)*np.minimum(1,t*120)*np.minimum(1,(2-t)*10)
# Cmaj7, Am7, Fmaj7, G6
ac=[(36,[60,64,67,71]),(33,[57,60,64,67]),(29,[57,60,65,69]),(31,[59,62,64,67])];c=0
while c*4*B<D:
    t0=c*4*B;b,ns=ac[c%4]
    for j,n in enumerate(ns):add(t0,pad(n,4*B),.3+.13*j)
    add(t0,tecla(b+12,.3));add(t0+2.5*B,tecla(b+12,.2))
    for k,j in enumerate([0,2,1,3,2,1,3,2]):add(t0+k*B/2,tecla(ns[j]+12,.13 if k%2 else .17),.35+.3*(k%2))
    if c:
        for q in range(4):
            t=np.arange(int(.3*R))/R;add(t0+q*B,.28*np.sin(2*np.pi*(45*t+4*(1-np.exp(-t*25))))*np.exp(-t*12))
    c+=1
x=np.stack([L[:N],Rr[:N]],1);x*=.6/abs(x).max();k=int(1.5*R);x[-k:]*=np.linspace(1,0,k)[:,None]
w=wave.open(sys.argv[2],'wb');w.setparams((2,2,R,0,'NONE',''));w.writeframes((x*32767).astype('<i2').tobytes())
