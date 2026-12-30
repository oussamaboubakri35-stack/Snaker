#!/usr/bin/env python3
"""usage, in the project folder:  render.py test T T T ...   -> test.png     |     render.py film [from to]   -> fr/00000.jpg ... (60 per second, real motion blur while the camera arrives and leaves)"""
import json,os,shutil,subprocess,sys,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__)); SH=f'{H}/shoot.cjs'; C=json.load(open('film.json')); N=int(C['dur']*60); S=[s['t'] for s in C['scenes']]; E=S[1:]+[1e9]
def shoot(L,d):
    json.dump(L,open(d+'/l.json','w')); r=subprocess.run(['node',SH,'film.html','film.json',d+'/l.json'],capture_output=True,text=True); r.stdout+r.stderr and print((r.stdout+r.stderr)[-400:],flush=True)
fast=lambda t:any(a<=t<a+.42 or b-.2<=t<b for a,b in zip(S,E))
def part(c):
    d=f'tmp_{c[0]}'; os.makedirs(d,exist_ok=True); L=[]; M=[]
    for i in range(*c):
        t=i/60; end=min([b for b in E if b>t])-1e-4
        if fast(t): f=[f'{d}/{i}_{j}.jpg' for j in range(8)]; L+=[[min(t+j/8*.8/60,end),q] for j,q in enumerate(f)]; M.append((i,f))
        else: L.append([t,f'fr/{i:05d}.jpg'])
    shoot(L,d)
    for i,f in M: Image.fromarray((np.mean([np.asarray(Image.open(q)).astype(np.float32) for q in f],0)+.5).astype(np.uint8)).save(f'fr/{i:05d}.jpg',quality=95)
    shutil.rmtree(d); print(c,flush=True)
if sys.argv[1]=='test':
    T=[float(v) for v in sys.argv[2:]]; os.makedirs('t',exist_ok=True); shoot([[t,f't/{i}.jpg'] for i,t in enumerate(T)],'t'); c=min(6,len(T)); o=Image.new('RGB',(c*324,-(-len(T)//c)*576))
    for i in range(len(T)): o.paste(Image.open(f't/{i}.jpg').resize((324,576),Image.LANCZOS),(i%c*324,i//c*576))
    o.save('test.png')
else:
    a,b=(int(v) for v in sys.argv[2:4]) if len(sys.argv)>3 else (0,N); os.makedirs('fr',exist_ok=True)
    with ThreadPoolExecutor(4) as p: list(p.map(part,[(k,min(k+40,b,N)) for k in range(a,min(b,N),40)]))
    print('DONE',len(os.listdir('fr')),'of',N)
