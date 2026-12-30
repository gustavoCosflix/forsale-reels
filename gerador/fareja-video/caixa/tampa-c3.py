import cv2,numpy as np,subprocess
c=cv2.VideoCapture('v_c3.mp4');F=[]
while 1:
    o,f=c.read()
    if not o:break
    F.append(f.astype(np.float32))
H,W=F[0].shape[:2];y,x=np.mgrid[0:H,0:W].astype(np.float32)
s=lambda v:np.clip(v,0,1)**2*(3-2*np.clip(v,0,1))
m=s((x-375)/40)*s((y-645)/35)
m=np.maximum(m,s((y-745)/30))[...,None]
p=subprocess.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 480x832 -r 24 -i - -crf 10 -pix_fmt yuv420p v_c3p.mp4'.split(),stdin=subprocess.PIPE)
for f in F:
    r=f[745:800,60:330].mean((0,1))/F[0][745:800,60:330].mean((0,1))
    p.stdin.write(np.clip(f*(1-m)+F[0]*r*m,0,255).astype(np.uint8).tobytes())
p.stdin.close();p.wait()
