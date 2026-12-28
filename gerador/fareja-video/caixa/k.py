import soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro('kokoro-v1.0.onnx','voices-v1.0.bin');print([v for v in k.get_voices() if v[0]=='p'])
T="Chegaram as minhas compras! Mas tem uma caixa a mais. Essa aqui não tem nome, e tem um cheiro estranho. Eu não queria abrir. Mas aí, ela se mexeu!"
for v in('pm_alex','pm_santa','pf_dora'):
    a,r=k.create(T,voice=v,speed=.95,lang='pt-br');sf.write(v+'.wav',a,r);print(v,len(a)/r)
