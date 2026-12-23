"""ids.py N: lista 'cena trecho' da parte N; sai com 3 se faltar o JSON de alguma cena"""
import sys; from partes import *
cs,X=capitulo(); L=[round(l*FPS) for l in LIM]; n=int(sys.argv[1]); a,b=L[n-1],L[n]
if any(x<b and x+m>a and not os.path.exists(f'{V2}/quadros/{c}.json') for c,x,m in cs): sys.exit(3)
for t in todos(cs):
    if t['B']>a and t['A']<b: print(t['id'][:6],t['id'])
