import json,os
R='/home/user/forsale-reels/capitulo-01'; V2=R+'/v2'; IA='/tmp/claude-0/s/150881876499/scratchpad/ia'; P=IA+'/prod'; W='/tmp/claude-0/s/150881876499/scratchpad/wan'
FPS=24; OW,OH=704,1248
def cena(c):
    j=json.load(open(f'{V2}/quadros/{c}.json')); N=json.load(open(R+'/audio/tempos.json'))[c]['quadros']; ts=j['trechos']
    for i,t in enumerate(ts):
        t['a']=0 if i==0 else round(t['inicio']*FPS); t['b']=N if i==len(ts)-1 else round(ts[i+1]['inicio']*FPS)
        n=t['b']-t['a']; t['n']=n; t['F']=-(-(n-1)//4)*4+1; t['img']=os.path.join(V2,t['img'])
        t['lat']=f"{P}/{t['id']}_s{t.get('seed',1)}.pt"; t['cru']=f"{P}/{t['id']}_s{t.get('seed',1)}.npy"
    if os.path.exists(P+'/prompts.json'):
        q=json.load(open(P+'/prompts.json'))
        for t in ts: t['prompt']=q.get(t['id'],t['prompt'])
    return ts,N
def sementes(ts,arq=P+'/sementes.json'):
    """troca a semente de trechos refeitos: {"cena01_t2":7}"""
    s=json.load(open(arq)) if os.path.exists(arq) else {}
    for t in ts:
        k=s.get(t['id'],1); t['seed']=k; t['lat']=f"{P}/{t['id']}_s{k}.pt"; t['cru']=f"{P}/{t['id']}_s{k}.npy"
    return ts
