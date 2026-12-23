"""Correção de cor: ajusta, em Lab, um mapa suave (LUT 3D regularizada) quadro->imagem inicial usando a correspondência espacial
(cena quase parada), robusto a pixels que se moveram. Fixo no clipe. corrigir(v uint8 TxHxWx3, ref uint8) -> uint8."""
import numpy as np,cv2
def _lab(x): return cv2.cvtColor(x.astype(np.float32)/255,cv2.COLOR_RGB2LAB)
def ajustar(v,ref,n=(17,13,13),lam=2.0,pt=8):
    T,H,W=v.shape[:3]; s=(W//4,H//4); R=_lab(cv2.resize(ref,s,interpolation=cv2.INTER_AREA)); A=[]
    for i in np.linspace(0,T-1,pt).astype(int): A.append(_lab(cv2.resize(v[i],s,interpolation=cv2.INTER_AREA)))
    A=np.stack(A); D=R[None]-A
    # peso: bordas/pixels em movimento contam pouco
    med=np.median(A,0); mov=np.abs(A-med).sum(-1); g=cv2.GaussianBlur(R,(0,0),2); tex=np.abs(R-g).sum(-1)
    w0=np.exp(-(mov/6)**2)*np.exp(-(tex[None]/10)**2)
    # pares incoerentes (outro objeto no mesmo lugar): matiz muito diferente ou diferença longe da mediana
    dd=D-np.median(D.reshape(-1,3),0); ca=np.linalg.norm(A[...,1:],axis=-1); cr=np.linalg.norm(R[...,1:],axis=-1)[None]
    cs=(A[...,1:]*R[None,...,1:]).sum(-1)/np.maximum(ca*cr,1); w0=w0*np.exp(-(np.linalg.norm(dd,axis=-1)/22)**2)*np.where(np.minimum(ca,cr)>12,np.clip((cs-.8)/.15,0,1),1)+1e-9
    lo=np.array([0,-90,-90.]); hi=np.array([100,95,95.]); N=np.array(n)
    c=((A.reshape(-1,3)-lo)/(hi-lo)*(N-1)).clip(0,N-1.001); d=D.reshape(-1,3); w0=w0.reshape(-1)
    i0=c.astype(int); f=c-i0; L=np.zeros((*n,3)); w=w0.copy()
    for it in range(4):
        num=np.zeros((*n,3)); den=np.zeros(n)
        for k in range(8):
            o=np.array([k>>2&1,k>>1&1,k&1]); ww=w*np.prod(np.where(o,f,1-f),1); j=tuple((i0+o).T)
            np.add.at(den,j,ww)
            for q in range(3): np.add.at(num[...,q],j,ww*d[:,q])
        # grade suave: difusão entre vizinhos, com prior de correção global
        glob=(num.sum((0,1,2))/den.sum())
        L[:]=np.where(den[...,None]>1,num/np.maximum(den,1)[...,None],glob); K=lam*np.percentile(den[den>1],40)
        for _ in range(300):
            P=np.pad(L,((1,1),)*3+((0,0),),'edge')
            m=(P[2:,1:-1,1:-1]+P[:-2,1:-1,1:-1]+P[1:-1,2:,1:-1]+P[1:-1,:-2,1:-1]+P[1:-1,1:-1,2:]+P[1:-1,1:-1,:-2])/6
            L=(num+K*m)/(den[...,None]+K)
        r=d-aplica_pts(c,L); e=np.abs(r).sum(1); w=w0/(1+(e/8)**2)
    return L,lo,hi
def aplica_pts(c,L):
    i0=c.astype(int); f=(c-i0).astype(np.float32); o=0
    for k in range(8):
        b=np.array([k>>2&1,k>>1&1,k&1]); o=o+np.prod(np.where(b,f,1-f),1)[:,None]*L[tuple((i0+b).T)]
    return o
def lut_rgb(M,n=33):
    L,lo,hi=M; N=np.array(L.shape[:3]); g=np.linspace(0,255,n)
    r=np.stack(np.meshgrid(g,g,g,indexing='ij'),-1).reshape(1,-1,3).astype(np.float32); a=_lab(r)[0]
    c=((a-lo)/(hi-lo)*(N-1)).clip(0,N-1.001); b=(a+aplica_pts(c,L)).astype(np.float32)[None]; b[...,0]=b[...,0].clip(0,100)
    return (cv2.cvtColor(b,cv2.COLOR_LAB2RGB)[0].clip(0,1)*255).reshape(n,n,n,3).astype(np.float32)
def aplicar(v,lut):
    n=lut.shape[0]; o=np.empty_like(v); rng=np.random.default_rng(0)
    for t in range(len(v)):
        c=(v[t].reshape(-1,3).astype(np.float32)/255*(n-1)).clip(0,n-1.001); y=aplica_pts(c,lut)
        o[t]=(y+rng.uniform(-.5,.5,y.shape)).round().clip(0,255).reshape(v[t].shape)
    return o
def _baixa(v,ref,luts,ks,sig):
    """resíduo espacial de frequência muito baixa (névoa, luz do fundo) que o LUT global não explica; mediana no tempo"""
    H,W=ref.shape[:2]; s=(W//8,H//8); R=_lab(cv2.resize(ref,s,interpolation=cv2.INTER_AREA)); E=[]
    for k,L in zip(ks,luts): E.append(R-_lab(aplicar(cv2.resize(v[k],s,interpolation=cv2.INTER_AREA)[None],L)[0]))
    E=np.clip(np.stack(E),-14,14); e=np.median(E,0).astype(np.float32); return cv2.GaussianBlur(e,(0,0),sig/8,borderType=cv2.BORDER_REPLICATE)
def corrigir(v,ref,sig=56,forca=.8):
    """LUT que acompanha a deriva de cor no tempo (chaves densas no começo, onde a cor muda rápido) + ajuste espacial suave"""
    T=len(v); ks=[k for k in (0,2,4,6,8,11,14,18,24,32,40,48,60,72,96) if k<T-1]+[T-1]; luts=[]
    for k in ks:
        a,b=(k,k+1) if k<8 else (max(0,k-4),min(T,k+5)); luts.append(lut_rgb(ajustar(v[a:b],ref,pt=1 if k<8 else 5)))
    for i in range(1,len(ks)-1):
        if ks[i]>8: luts[i]=(luts[i-1]+2*luts[i]+luts[i+1])/4
    e=_baixa(v,ref,luts,ks,sig); H,W=ref.shape[:2]; e=cv2.resize(e,(W,H),interpolation=cv2.INTER_CUBIC)*forca; o=np.empty_like(v); rng=np.random.default_rng(0)
    for t in range(T):
        i=min(np.searchsorted(ks,t,'right')-1,len(ks)-2) if T>1 else 0; f=(t-ks[i])/(ks[i+1]-ks[i]); L=luts[i]*(1-f)+luts[i+1]*f; n=L.shape[0]
        y=np.concatenate([aplica_pts((q.reshape(-1,3).astype(np.float32)/255*(n-1)).clip(0,n-1.001),L) for q in np.array_split(v[t],8)]).reshape(H,W,3).astype(np.float32)
        l=cv2.cvtColor(y/255,cv2.COLOR_RGB2LAB); g=np.clip(l[...,:1]/25,0,1)  # não clareia o preto puro
        l+=e*(.3+.7*g); l[...,0]=l[...,0].clip(0,100); y=cv2.cvtColor(l,cv2.COLOR_LAB2RGB)*255
        o[t]=(y+rng.uniform(-.5,.5,y.shape)).round().clip(0,255)
    return o
if __name__=='__main__':
    import sys,imageio.v3 as iio; from PIL import Image
    v=iio.imread(sys.argv[1]); k=int(sys.argv[4]) if len(sys.argv)>4 else 0
    r=np.array(Image.open(sys.argv[2]).convert('RGB').resize((v.shape[2],v.shape[1]),Image.LANCZOS))
    iio.imwrite(sys.argv[3],corrigir(v[k:],r),fps=24,codec='libx264',quality=9)
