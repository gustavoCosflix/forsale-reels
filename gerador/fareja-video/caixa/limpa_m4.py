# tira os bonecos que entraram na borda direita da m4 (quadros 3 a 41)
import numpy as np,subprocess
from PIL import Image,ImageFilter,ImageDraw
W,H=480,832
a=np.frombuffer(subprocess.run('ffmpeg -v error -i v_m4_orig.mp4 -f rawvideo -pix_fmt rgb24 -'.split(),capture_output=True).stdout,np.uint8).reshape(-1,H,W,3).copy()
im=Image.new('L',(W+40,H+40),0);d=ImageDraw.Draw(im)
d.polygon([(446,262),(W+40,262),(W+40,H+40),(384,H+40),(384,600),(428,590),(424,480),(424,330),(434,300)],fill=255)
m=np.array(im.filter(ImageFilter.GaussianBlur(3)))[:H,:W,None]/255.
S,E=2,42;A,B=a[S].astype(float),a[E].astype(float)
for i in range(S+1,E):
    t=(i-S)/(E-S);a[i]=(a[i]*(1-m)+((1-t)*A+t*B)*m+.5).astype(np.uint8)
p=subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 24 -i - -c:v libx264 -crf 14 -pix_fmt yuv420p v_m4.mp4'.split(),stdin=subprocess.PIPE);p.communicate(a.tobytes())
