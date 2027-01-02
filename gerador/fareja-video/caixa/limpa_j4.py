# tira o pé e o boneco que apareceram na borda direita (quadros 1 a 36): fundo interpolado entre o quadro 0 e o 37
import numpy as np,subprocess,shutil
from PIL import Image,ImageFilter,ImageDraw
W,H=480,832
a=np.frombuffer(subprocess.run('ffmpeg -v error -i v_j4_orig.mp4 -f rawvideo -pix_fmt rgb24 -'.split(),capture_output=True).stdout,np.uint8).reshape(-1,H,W,3).copy()
im=Image.new('L',(W+40,H),0);d=ImageDraw.Draw(im)
d.rectangle((424,262,W+40,812),fill=255);d.rectangle((420,325,W+40,605),fill=255);d.rectangle((380,605,W+40,812),fill=255);d.rectangle((366,690,W+40,755),fill=255)
m=np.array(im.filter(ImageFilter.GaussianBlur(3)))[:,:W,None]/255.
E=37;A,B=a[0].astype(float),a[E].astype(float)
for i in range(1,E):
    t=i/E;a[i]=(a[i]*(1-m)+((1-t)*A+t*B)*m+.5).astype(np.uint8)
p=subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 24 -i - -c:v libx264 -crf 14 -pix_fmt yuv420p v_j4.mp4'.split(),stdin=subprocess.PIPE);p.communicate(a.tobytes())
o=Image.new('RGB',(480*4,832*2))
for k,i in enumerate((5,9,14,18,24,30,35,36)):o.paste(Image.fromarray(a[i]),(480*(k%4),832*(k//4)))
o.save('strip.png')
