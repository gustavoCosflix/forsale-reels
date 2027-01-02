# tira o objeto vermelho que entrou na borda direita da mesa (quadros 1 a 38)
import numpy as np,subprocess
from PIL import Image,ImageFilter,ImageDraw
W,H=480,832
a=np.frombuffer(subprocess.run('ffmpeg -v error -i v_l3_orig.mp4 -f rawvideo -pix_fmt rgb24 -'.split(),capture_output=True).stdout,np.uint8).reshape(-1,H,W,3).copy()
def mk(R):
    im=Image.new('L',(W+40,H+40),0);d=ImageDraw.Draw(im)
    for r in R:d.rectangle(r,fill=255)
    return np.array(im.filter(ImageFilter.GaussianBlur(3)))[:H,:W,None]/255.
b=[(394,688,W+40,720),(380,718,W+40,H+40)]
m1=mk(b+[(430,612,W+40,690),(406,652,W+40,690)]);m2=mk(b+[(432,660,W+40,690)]);m3=mk(b+[(405,470,W+40,H+40)])
E=40;A,B=a[0].astype(float),a[E].astype(float)
for i in range(1,E):
    t=i/E
    if i>=33:m,f=m3,B
    else:m,f=(m1,A) if i<10 else (mk(b+[(443,640,W+40,690),(428,664,W+40,690)]),A) if i<14 else (m2,(1-t)*A+t*B)
    a[i]=(a[i]*(1-m)+f*m+.5).astype(np.uint8)
p=subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 24 -i - -c:v libx264 -crf 14 -pix_fmt yuv420p v_l3.mp4'.split(),stdin=subprocess.PIPE);p.communicate(a.tobytes())
