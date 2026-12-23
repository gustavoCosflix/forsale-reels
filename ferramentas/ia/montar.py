"""montar.py cenaNN: corrige cor, corta para 9:16, amplia para 1080x1920, grava trechos, cena com o mix e folha de contato.
ajustes.json opcional: {"cena01_t2":{"desl":2}} = pula os 2 primeiros quadros do trecho."""
import sys,os,subprocess,json,numpy as np,cv2
from concurrent.futures import ProcessPoolExecutor
from PIL import Image,ImageDraw
from comum import *; import cor
FF=subprocess.run(['which','ffmpeg'],capture_output=True,text=True).stdout.strip()
if not FF: import imageio_ffmpeg; FF=imageio_ffmpeg.get_ffmpeg_exe()
AJ=json.load(open(P+'/ajustes.json')) if os.path.exists(P+'/ajustes.json') else {}
def ampliar(q):
    m=(OW-702)//2; q=cv2.resize(q[:,m:m+702],(1080,1920),interpolation=cv2.INTER_LANCZOS4)
    b=cv2.GaussianBlur(q,(0,0),1.6); return cv2.addWeighted(q,1.35,b,-.35,0)
def tratar(t):
    cv2.setNumThreads(1); s=t['cru'].replace('.npy','_cor.npy')
    if not os.path.exists(s) or os.path.getmtime(s)<os.path.getmtime(t['cru']):
        ref=np.array(Image.open(t['img']).convert('RGB').resize((OW,OH),Image.LANCZOS)); np.save(s,cor.corrigir(np.load(t['cru']),ref))
    return s
def gravar(arq,seq,n,ini,mix):
    c=[FF,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','24','-i','-','-ss',str(ini/FPS),'-t',str(n/FPS),'-i',mix,
       '-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
       '-c:v','libx264','-preset','medium','-crf','15','-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart',arq]
    p=subprocess.Popen(c,stdin=subprocess.PIPE)
    for q in seq: p.stdin.write(ampliar(q).tobytes())
    p.stdin.close(); assert p.wait()==0
if __name__=='__main__':
    C=sys.argv[1]; ts,N=cena(C); ts=sementes(ts); mix=f'{R}/audio/{C}_mix.wav'; assert sum(t['n'] for t in ts)==N
    if len(sys.argv)>2:
        for t in ts:
            if t['id'] in sys.argv[2:]:
                a=np.load(tratar(t)); d=AJ.get(t['id'],{}).get('desl',0); gravar(f"{V2}/trechos/{t['id']}.mp4",(a[min(k+d,len(a)-1)] for k in range(t['n'])),t['n'],t['a'],mix); print('trecho gravado',t['id'],flush=True)
        sys.exit()
    with ProcessPoolExecutor(3) as ex: S=list(ex.map(tratar,ts))
    def q(i):
        t=ts[i]; d=AJ.get(t['id'],{}).get('desl',0); a=np.load(S[i],mmap_mode='r'); return (a[min(k+d,len(a)-1)] for k in range(t['n']))
    for i,t in enumerate(ts): gravar(f"{V2}/trechos/{t['id']}.mp4",q(i),t['n'],t['a'],mix)
    gravar(f'{V2}/{C}.mp4',(f for i in range(len(ts)) for f in q(i)),N,0,mix)
    g=[]
    for i,t in enumerate(ts):
        f=list(q(i))
        for k in np.linspace(0,t['n']-1,5).astype(int):
            im=Image.fromarray(cv2.resize(f[k],(264,468),interpolation=cv2.INTER_AREA)); ImageDraw.Draw(im).text((5,5),f"{t['id'][-2:]} {(t['a']+k)/FPS:.2f}s",fill='yellow',stroke_width=2,stroke_fill='black'); g.append(np.array(im))
    Image.fromarray(np.vstack([np.hstack(g[i:i+10]) for i in range(0,len(g)-len(g)%10,10)]+([np.hstack(g[-5:]+[np.zeros_like(g[0])]*5)] if len(g)%10 else []))).save(f'{V2}/{C}_folha.jpg',quality=88)
