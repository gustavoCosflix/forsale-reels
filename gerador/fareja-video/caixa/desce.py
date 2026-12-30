import cv2,numpy as np
a=cv2.imread('dog_E3_21.png');h,w=a.shape[:2];d=int(h*.13)
t=cv2.GaussianBlur(cv2.resize(a[:int(h*.10)],(w,d+int(h*.10)),interpolation=cv2.INTER_CUBIC),(0,0),4)
b=np.vstack([t,a[int(h*.10):]])[:h];b=b.astype(int)+np.random.randint(-1,2,b.shape);cv2.imwrite('dog_E3_99.png',np.clip(b,0,255).astype('uint8'))
