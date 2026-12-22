"""cor.py entrada.mp4 imagem.png saida.mp4 [pular]: casa a cor do video com a imagem original (histograma por canal, fixo no clipe)."""
import sys,numpy as np,imageio.v3 as iio
from PIL import Image
v=iio.imread(sys.argv[1]); k=int(sys.argv[4]) if len(sys.argv)>4 else 4
r=np.array(Image.open(sys.argv[2]).convert('RGB').resize((v.shape[2],v.shape[1]),Image.LANCZOS)); v=v[k:]
q=np.linspace(0,100,65); am=v[::6]; o=np.empty_like(v)
for c in range(3):
    a=np.maximum.accumulate(np.percentile(am[...,c],q)+np.arange(65)*1e-4); b=np.percentile(r[...,c],q)
    lut=np.interp(np.arange(256),a,b).round().clip(0,255).astype(np.uint8); o[...,c]=lut[v[...,c]]
iio.imwrite(sys.argv[3],o,fps=24,codec='libx264',quality=9)
