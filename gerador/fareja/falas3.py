# falas da parte 3: Fareja = Piper Faber com tom 1,18; vilão = Kokoro pm_santa com tom 0,8. Precisa de m/ (modelos) e falas/ na pasta atual
import json,subprocess,wave,numpy as np
from kokoro_onnx import Kokoro
from piper_tts import PiperVoice
K=Kokoro('m/kokoro-v1.0.onnx','m/voices-v1.0.bin');P=PiperVoice.load('m/faber.onnx');R=44100
def sv(f,a,r):
    w=wave.open(f,'wb');w.setparams((1,2,r,0,'NONE',''));w.writeframes((np.clip(a/abs(a).max()*.9,-1,1)*32767).astype('<i2').tobytes())
def rd(f):
    w=wave.open(f);return np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)/32768
def tom(a,r,k,vel=1):
    sv('t.wav',a,r);subprocess.run(f'ffmpeg -y -loglevel error -i t.wav -af "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,aresample=44100,asetrate={int(44100*k)},aresample=44100,atempo={vel/k:.5f}" -ar 44100 u.wav',shell=True,check=True);return rd('u.wav')
def eco(a,g=.35):
    o=np.concatenate([a,np.zeros(int(.35*R))]);b=o.copy()
    for d,h in((.047,.5),(.083,.4),(.131,.3),(.19,.22),(.27,.14)):
        n=int(d*R);o[n:]+=g*h*2*b[:-n]
    return o
vil=lambda t,l='pt-br',v=1.0,k=.8:tom(*K.create(t,voice='pm_santa',speed=v,lang=l),k)
cao=lambda t:tom(np.concatenate([x.audio_float_array for x in P.synthesize(t)]),P.config.sample_rate,1.18)
# risada: a sílaba "rá" repetida, começando alta e descendo, com ritmo que desacelera
ha=vil('Rá!',k=1.0);ha=ha[:int(.30*R)]*np.minimum(1,np.arange(min(len(ha),int(.30*R)))/200)
ha*=np.minimum(1,(len(ha)-np.arange(len(ha)))/(.08*R))
def risada(n,k0=1.0,k1=.72):
    o=np.zeros(int(n*.34*R));t=0
    for i in range(n):
        k=k0+(k1-k0)*i/(n-1);s=tom(ha,R,k*(1.06 if i%2==0 else 1),1.15-.25*i/n);p=int(t*R);s=s[:len(o)-p];o[p:p+len(s)]+=s*(1 if i%2==0 else .8);t+=.17+.012*i
    return o[:int((t+.2)*R)]
sil=lambda d:np.zeros(int(d*R));nz=lambda a:a/abs(a).max()*.85
F=[('Well, well, well... MUÁ RÁ RÁ RÁ! RÁ RÁ RÁ RÁ!',eco(np.concatenate([nz(vil('Well,','en-us',.8)),sil(.13),nz(vil('well,','en-us',.8)),sil(.13),nz(vil('well.','en-us',.7)),sil(.2),nz(risada(8))]))),
('Celular de cinco mil por noventa e nove reais! Só hoje!',eco(vil('Celular de cinco mil, por noventa e nove reais! Só hoje!',v=1.08),.2)),
('Noventa e nove reais? Eu quero!',cao('Noventa e nove reais? Eu quero!')),
('Calma! Deixa eu farejar essa loja.',cao('Calma! Deixa eu farejar essa loja.')),
('Zero avaliação e só aceita Pix?!',cao('Zero avaliação, e só aceita pix?')),
('Não, não! Meu golpe!',eco(vil('Não! Não! Meu golpe!',v=.95),.2)),
('Tchau, cilada! E você? Já quase caiu numa dessas? Conta aqui!',cao('Tchau, cilada! E você? Já quase caiu numa dessas? Conta aqui!'))]
for i,(t,a) in enumerate(F):sv(f'falas/f{i}.wav',a,R);print(i,round(len(a)/R,2),t)
json.dump([t for t,_ in F],open('falas/textos.json','w'),ensure_ascii=False)
