# abre a mandíbula de um desenho em 4 níveis. uso: boca.py entrada.png nome cx cy meia_largura altura_queixo abertura curva
# (coordenadas em pixels da imagem original; cy = linha da boca no centro; curva = quanto os cantos sobem)
# um 10º argumento qualquer = a boca já está aberta: fecha e abre a partir dela, sem pintar por dentro
import sys,numpy as np,cv2,os
f,n=sys.argv[1:3];cx,cy,w,h,ab,cv=map(float,sys.argv[3:9]);estica=len(sys.argv)>9;K=1080/576
im=cv2.resize(cv2.imread(f),(1080,1920),interpolation=cv2.INTER_LANCZOS4);im=cv2.addWeighted(im,1.35,cv2.GaussianBlur(im,(0,0),2.2),-.35,0)
cx,cy,w,h,ab,cv=[v*K for v in(cx,cy,w,h,ab,cv)]
Y,X=np.mgrid[:1920,:1080].astype(np.float32);u=(X-cx)/w;lin=cy-cv*u**2;perfil=np.clip(1-u**2,0,1)**.8
for k in range(4):
    d=ab*(-.8+1.3*k/3 if estica else k/3)*perfil
    # abaixo da linha: conteúdo desce d e a diferença some até o fim do queixo
    s=np.clip((Y-lin)/h,0,3);desl=d*np.where(s<1,1,np.clip(1-(s-1)/1.6,0,1)**2*(3-2*np.clip(1-(s-1)/1.6,0,1)))
    src=np.where(Y>lin+d,Y-desl,np.minimum(Y,lin));o=cv2.remap(im,X,src.astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    if k and not estica:
        a=np.clip(np.minimum(Y-lin,lin+d-Y)/2.5,0,1)*(d>3);prof=np.clip((Y-lin)/np.maximum(d,1),0,1)
        ins=np.stack([20+12*prof,16+12*prof,60+45*prof],-1)
        lg=np.clip((1-((X-cx)/(w*.5))**2-((Y-(lin+d*1.02))/np.maximum(d*.55,1))**2)*4,0,1)[...,None];ins=ins*(1-lg)+np.array([112,105,228])*lg
        o=o*(1-a[...,None])+ins*a[...,None]
    cv2.imwrite(os.path.join(os.path.dirname(os.path.abspath(__file__)),f'{n}{k}.jpg'),np.clip(o,0,255).astype(np.uint8),[1,90])
