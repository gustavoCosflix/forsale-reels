# monta uma parte de "A caixa misteriosa": python montar.py <parte 1 a 6, 7 = propaganda da piscina, 8 = parte 7 da novelinha, 9 = 3 dicas, 10 = parte 8 da novelinha, 11 = janeiro, 12 = parte 9 da novelinha, 13 = 3 tipos> <voz 1|2|3>
# voz em cb/V<voz>_<i>.wav, clipes em wan/v_<cena>.mp4; gera gerador/roteiro-caixa<parte>.js, os quadros e o som
import sys,os,json,subprocess as sp,wave,difflib,re,unicodedata,cv2,numpy as np
pt,vz=int(sys.argv[1]),sys.argv[2];SC='/tmp/claude-0/s/170987390195/scratchpad/';G='/home/user/forsale-reels/gerador/';R=44100;TMP=SC+f'caixa/p{pt}v{vz}/';os.makedirs(TMP,exist_ok=True)
T=["Chegaram as minhas compras! Mas tem uma caixa a mais.","Essa aqui não tem nome. E tem um cheiro estranho.","Eu não queria abrir. Mas aí, ela se mexeu!","Eu abri bem devagarinho. E dois olhos olharam pra mim.","Olha só, era um gatinho! Bem pequenininho, e com frio.","Eu enrolei ele na minha coberta.","No fundo da caixa tinha um bilhete: cuida dele pra mim.","Humano, a gente pode ficar com ele?","Três da manhã. E ele acordado, me olhando!","Eu dei a minha cama pra ele. Ele preferiu a caixa!","Aí ele derrubou o vaso, e ficou olhando pra mim.","Agora ele dormiu na minha pata. E eu não posso me mexer!","Começaram os fogos. E eu morro de medo!","Mas o gatinho estava com mais medo que eu.","Aí eu esqueci o meu medo, e abracei ele.","Nessa virada, fica pertinho do seu bichinho.","Último dia do ano. E o gatinho fez uma lista de metas!","Meta número um: derrubar tudo da mesa.","Meta número dois: dormir na minha cabeça.","E a meta número três: ficar com a gente pra sempre.","Falta pouco pra virada! E a gente já está pronto.","Esse ano, eu ganhei o melhor presente.","Ele chegou numa caixa sem nome. E virou a minha família.","Feliz Ano Novo! De mim, e do gatinho.","Que calor é esse? Eu já estou derretendo!","Aí chegou uma caixa gigante! E dessa vez, não era gatinho!","Era uma piscina! Olha que linda!","E vem com bomba, filtro, escada e capa!","Humano, enche logo! Eu já estou de boia!","Socorro! O gatinho sumiu!","Procurei embaixo do sofá. Só achei uma meia!","Ele estava dentro da caixa dele, dormindo!","E ele ainda não tem nome! Pipoca, Biscoito ou Bolinha?","Eu comprei uma cama, e veio desse tamanho!","Dica número um: veja a medida em centímetros.","Dica número dois: soma o preço com o frete.","Dica número três: olhe as fotos de quem já comprou.","Chamei o gatinho de Pipoca. Ele nem olhou pra mim!","Chamei de Bolinha. Ele virou de costas!","Aí eu abri um biscoito. E ele veio correndo!","Será que o nome dele é Biscoito? O que você acha?","Janeiro chegou! E a minha carteira está vazia!","Eu ia comprar só uma coisinha. Comprei tudo isso!","Agora eu anoto tudo, antes de comprar.","E você? Gastou demais em dezembro?","Sumiu a minha bandana! Eu não saio sem ela!","Procurei no cesto de roupa. Procurei na casa toda!","Aí eu olhei pro gatinho. E adivinha quem estava usando!","Ficou lindo nele! Eu pego de volta, ou deixo?","Tem três tipos de gente que compra pela internet.","O primeiro enche o carrinho. E nunca compra nada!","O segundo olha o pacote de cinco em cinco minutos.","O terceiro esquece o que comprou. Qual deles é você?"]
CL=(os.environ.get('CENAS') or 'a1 a2 a3b a4 b1 b2 b3 b4 c1p c2 c3p c4 d1 d2 d3 d4 e1b e2 e3 e4 f1 f2 f3 f4 p1 p2 p3c p4c p5c g1 g2 g3 g4 h1n h2n h3 h4 j1 j2 j3 j4 l1 l2 l3 l4 m1 m2 m3 m4 n1 n2 n3 n4').split();ids=range(24,29) if pt==7 else range(29,33) if pt==8 else range(33,37) if pt==9 else range(4*pt-3,4*pt+1) if pt>9 else range(4*(pt-1),4*pt);E=len(ids)-1;FIM=2.0 if pt==1 else 2.6
limpa='silenceremove=start_periods=1:start_threshold=-58dB:detection=rms:window=0.01,afade=t=in:d=0.005,areverse,silenceremove=start_periods=1:start_threshold=-42dB,areverse,highpass=f=85,equalizer=f=300:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=1:g=3,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=3,loudnorm=I=-15:TP=-2'
def le(f):
    w=wave.open(f);return np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)/32768
fs=[]
for i in ids:
    f=TMP+f'f{i}.wav';sp.run(['ffmpeg','-v','error','-y','-i',SC+f'cb/V{vz}_{i}.wav','-af',limpa,'-ar',str(R),'-ac','1',f],check=True);fs.append(f)
o=sp.run([SC+'ia/v/bin/python','tr.py']+fs,capture_output=True,text=True,cwd=SC+'cb').stdout.strip().split('\n')
nz=lambda s:re.sub(r'\W','',unicodedata.normalize('NFD',s.lower()).encode('ascii','ignore').decode())
C=[0];cen=[];V=[]
for n,i in enumerate(ids):
    ou=re.findall(r"\(['\"](.*?)['\"], ([\d.]+), ([\d.]+), ([\d.]+)\)",re.sub(r'np\.float64\(([\d.]+)\)',r'\1',o[n]));ou=[(x[0],float(x[1]),float(x[2]),float(x[3])) for x in ou]
    a=le(fs[n]);a=a[:int((ou[-1][2]+.28)*R)].copy();q=min(len(a),int(.08*R));a[-q:]*=np.linspace(1,0,q);ini=.2;L=len(a)/R;d=round((ini+L+(FIM if n==E else .4))*30)/30
    s=np.zeros(int(round(d*R)));s[int(ini*R):int(ini*R)+len(a)]=a
    ws=T[i].split()
    print(i,round(L,2),' '.join(x[0] for x in ou),'| conf',round(np.mean([x[3] for x in ou]),2))
    t=[None]*len(ws)
    for tag,i1,i2,j1,j2 in difflib.SequenceMatcher(None,[nz(w) for w in ws],[nz(x[0]) for x in ou],autojunk=False).get_opcodes():
        if tag=='equal' or i2-i1==j2-j1:
            for k in range(i2-i1):t[i1+k]=ou[j1+k][1]
    kn=[k for k in range(len(ws)) if t[k] is not None];t=np.interp(range(len(ws)),kn+[len(ws)],[t[k] for k in kn]+[L])
    cen.append({'pal':[[w,round(ini+float(x),2)] for w,x in zip(ws,t)],'fim':round(ini+L,2)});C.append(round(C[-1]+d,4));V.append(s)
v=np.concatenate(V);N=len(v)
# trilha original e bem baixa: parte 1 curiosa (menor), parte 2 carinhosa (maior)
M=np.zeros(N+3*R);hz=lambda m:440*2**((m-69)/12);B=60/(92 if pt==1 else 80)
def ad(t,s):
    i=int(t*R)
    if i<N:M[i:i+len(s)]+=s[:len(M)-i]
def nota(m,g,q):
    t=np.arange(int(1.6*R))/R;return g*(np.sin(2*np.pi*hz(m)*t)+.3*np.sin(4*np.pi*hz(m)*t)+.08*np.sin(6*np.pi*hz(m)*t))*np.exp(-t*q)*np.minimum(1,t*200)
AC=[(45,[57,60,64]),(41,[57,60,65]),(38,[57,62,65]),(40,[56,59,64])] if pt==1 else [(48,[60,64,67]),(45,[60,64,69]),(41,[60,65,69]),(43,[59,62,67])]
c=0
while c*4*B<N/R:
    b,n=AC[c%4];t0=c*4*B;ad(t0,nota(b,.5,2));ad(t0+2*B,nota(b+7,.3,2.5))
    for q,z in enumerate([n[0],n[1],n[2],n[1],n[0]+12,n[2],n[1],n[2]] if pt==2 else [n[0],None,n[1],n[2],None,n[1],n[2],None]):
        if z:ad(t0+q*B/2,nota(z+12,.2,4 if pt==2 else 9))
    c+=1
M=M[:N]/np.abs(M[:N]).max()
env=np.convolve(abs(v),np.ones(R//4)/(R//4),'same');M*=.15-.095*np.minimum(1,env/.04);f=int(.7*R);M[-f:]*=np.linspace(1,0,f);M[:R//10]*=np.linspace(0,1,R//10)
fala=np.abs(v)>.02;print('fala acima da música (dB):',round(20*np.log10(np.sqrt((v[fala]**2).mean())/np.sqrt((M[fala]**2).mean())),1))
x=v+M;x*=.89/abs(x).max();w=wave.open(TMP+'som.wav','wb');w.setparams((1,2,R,0,'NONE',''));w.writeframes((x*32767).astype('<i2').tobytes())
# quadro intermediário pelo movimento entre dois quadros (evita tranco quando a cena fica mais lenta)
OF=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);fl={}
def meio(fr,p):
    a=min(len(fr)-1,int(p));r=p-a
    if r<.08 or a+1>=len(fr):return fr[a]
    if r>.92:return fr[a+1]
    A,B=fr[a],fr[a+1];g=lambda z:cv2.cvtColor(z,cv2.COLOR_BGR2GRAY);k=(id(fr),a)
    if k not in fl:fl.clear();fl[k]=(OF.calc(g(A),g(B),None),OF.calc(g(B),g(A),None))
    F,K=fl[k];h,w=F.shape[:2];X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32))
    m=lambda I,f,q:cv2.remap(I,X-q*f[...,0],Y-q*f[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return cv2.addWeighted(m(A,F,r),1-r,m(B,K,1-r),r,0)
# quadros (grava por cima; os que sobrarem de antes não são usados)
D=G+f'_v/caixa{pt}';os.makedirs(D,exist_ok=True);tot=0;ini=[]
for n,i in enumerate(ids):
    k=CL[i];m=SC+f'wan/v_{k}.mp4'
    c=cv2.VideoCapture(m);fr=[]
    while 1:
        ok,z=c.read()
        if not ok:break
        fr.append(z)
    q=round((C[n+1]-C[n])*30);dur=len(fr)/24;vel=min(1,dur/(q/30));print(k,'velocidade',round(vel,2),'duração',round(q/30,2));ini.append(tot)
    for j in range(q):
        z=fr[min(len(fr)-1,round(j/30*vel*24))] if k=='p4c' else meio(fr,j/30*vel*24);w=round(z.shape[1]*1920/z.shape[0]);z=cv2.resize(z,(w,1920),interpolation=cv2.INTER_LANCZOS4);e=(w-1080)//2;z=z[:,e:e+1080]
        z=cv2.addWeighted(z,1.45,cv2.GaussianBlur(z,(0,0),2.4),-.45,0);tot+=1;cv2.imwrite(f'{D}/{tot:04d}.jpg',z,[1,94])
f=open(G+'fareja/fogos.js').read();f=f[f.index('const css'):f.index('const S=[')].replace('O FAREJA · os fogos',{7:'O FAREJA · publicidade',8:'A CAIXA MISTERIOSA · parte 7',9:'O FAREJA · 3 dicas',10:'A CAIXA MISTERIOSA · parte 8',11:'O FAREJA · janeiro',12:'A CAIXA MISTERIOSA · parte 9',13:'O FAREJA · 3 tipos'}.get(pt,f'A CAIXA MISTERIOSA · parte {pt}'))
f=f.replace("'<div class=ia>personagem feito com IA</div>'","''") # sem faixa no meio da tela (pedido do dono, 30/12); os avisos vão na legenda e no selo de IA
if pt>7:f=f.replace('top:290px','top:264px') # texto acima da cabeça, sem encostar no personagem
cta=["Parte 2<br><b>hoje à noite</b>","Qual o nome dele?<br><b>Comenta aqui!</b>","Já aconteceu<br><b>com você?</b>","Manda pra quem<br><b>tem um bichinho</b>","Qual a sua meta?<br><b>Comenta aqui!</b>","Segue a gente<br><b>em 2027!</b>","O link tá<br><b>na legenda!</b>","<b>Comenta o nome!</b>","<b>Salva esse vídeo!</b>","<b>Comenta o nome!</b>","<b>Conta aqui!</b>","<b>Pego ou deixo?</b>","<b>Qual é você?</b>"][pt-1]
f+=f"""const I_={json.dumps(ini)},N_={tot};
const cta=u=>{{const k=back((u-D_[{E}].fim-.15)/.3);return k>0?`<div class=leg style="font-size:96px;transform:scale(${{k}})">{cta}</div>`:''}};
const S={list(range(E+1))}.map(i=>({{h:'',cena:u=>`<div class=q><img decoding=sync src="_v/caixa{pt}/${{String(Math.max(1,Math.min(N_,I_[i]+Math.floor(u*30+1e-6)+1))).padStart(4,'0')}}.jpg"></div>`,html:u=>tit+(i=={E}&&u>D_[{E}].fim+.15?cta(u):leg(i,u))+ia}}));
"""
open(G+f'roteiro-caixa{pt}.js','w').write('C='+json.dumps(C)+';const D_='+json.dumps(cen,ensure_ascii=False)+';\n// A caixa misteriosa; gerado por gerador/fareja-video/caixa/montar.py\n'+f);print('total',C[-1],tot)
