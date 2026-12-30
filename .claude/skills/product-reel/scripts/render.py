#!/usr/bin/env python3
"""Frames at 60 per second with real motion blur (several moments of a frame averaged, only where things move fast).
usage, in the project folder:
  render.py film [from to]     film.html + cfg.json -> fb/      the picture without words (slow: about 20 minutes, do it once)
  render.py subs [from to]     subs.html + subs.json over fb/ -> fc/      only the words (a few minutes, again after each change)
  render.py test T T T ...     both at those seconds, side by side in test.png (always look at this before a render)
from / to = frame numbers. When cfg.json changes, only the frames around the change need "film" again.
"""
import json,os,shutil,subprocess,sys,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__)); J=json.load(open('cfg.json')); C=J['cfg']; S=json.load(open('subs.json')); FPS=60; N=int(C['dur']*FPS); Z,ED,CK,PH,FU,BO,EN=[C[k] for k in('zero','ed','click','phone','full','boom','end')]
CUTS=C['hits'][1:-2]
FILM=[(0,.45)]+[(h-.17,h+.24) for h in CUTS]+[(ED-.02,ED+.6),(CK-.78,CK-.2),(CK-.02,CK+.75),(PH,PH+.85),(FU-.52,FU+.05),(BO-.3,BO),(EN,EN+1.35)]+[(q-.06,q+.55) for q in C['sw']]
WORDS=[(k['e']-.17,k['e']) for k in S]+[(w['at']-.02,w['at']+(.66 if w.get('roll') else .22)) for k in S for l in k['lines'] for w in l['words']]
inside=lambda t,L:any(a<=t<b for a,b in L)
if not isinstance(C.get('fl'),list): C['fl']=json.load(open('L/end.json'))
if not os.path.exists('ui/wave.json'): sys.exit('first: mix.py snd.wav --stems, then edui.py MAIN ui/voice.wav ui/fx.wav ui/music.wav')
C['wave']=json.load(open('ui/wave.json'))
json.dump(J,open('.cfg.run.json','w'))
def shoot(page,data,L,d):
    json.dump(L,open(f'{d}/l.json','w')); r=subprocess.run(['node',f'{HERE}/shoot.cjs',page,data,f'{d}/l.json'],capture_output=True,text=True)
    if r.stdout or r.stderr: print(r.stdout[-300:],r.stderr[-300:],flush=True)
def film(ch):
    d=f'tmp_f{ch[0]}'; os.makedirs(d,exist_ok=True); L=[]; M=[]
    for i in range(*ch):
        t=i/FPS; o=f'fb/{i:05d}.jpg'
        if inside(t,FILM) and not BO<=t<EN: fs=[f'{d}/{i}_{j}.jpg' for j in range(12)]; L+=[[t+j/12*.85/FPS,f] for j,f in enumerate(fs)]; M.append((o,fs))
        else: L.append([t,o])
    shoot('film.html','.cfg.run.json',L,d)
    for o,fs in M: Image.fromarray((np.mean([np.asarray(Image.open(f)).astype(np.float32) for f in fs],0)+.5).astype(np.uint8)).save(o,quality=95)
    shutil.rmtree(d); print('film',ch,flush=True)
def area(t):
    for k in S:
        if k['t']-.03<=t<k['e']+.01: return (860,460) if 900<k['y']<1100 else (1160,760) if k['y']>1300 else (0,760)
def over(base,fs,c):
    p=0
    for f in fs: a=np.asarray(Image.open(f).convert('RGBA')).astype(np.float32)/255; p=p+np.dstack([a[...,:3]*a[...,3:],a[...,3]])
    p=p/len(fs); b=np.asarray(Image.open(base)).astype(np.float32)/255; y,h=c; b=b.copy(); b[y:y+h]=b[y:y+h]*(1-p[...,3:])+p[...,:3]; return Image.fromarray((b.clip(0,1)*255+.5).astype(np.uint8))
def subs(ch):
    d=f'tmp_s{ch[0]}'; os.makedirs(d,exist_ok=True); L=[]; M=[]
    for i in range(*ch):
        t=i/FPS; c=area(t)
        if not c: shutil.copy(f'fb/{i:05d}.jpg',f'fc/{i:05d}.jpg'); continue
        n=8 if inside(t,WORDS) else 1; fs=[f'{d}/{i}_{j}.png' for j in range(n)]; L+=[[t+j/n*.85/FPS,f,*c] for j,f in enumerate(fs)]; M.append((i,c,fs))
    if L: shoot('subs.html','subs.json',L,d)
    for i,c,fs in M: over(f'fb/{i:05d}.jpg',fs,c).save(f'fc/{i:05d}.jpg',quality=95)
    shutil.rmtree(d); print('subs',ch,flush=True)
if __name__=='__main__':
    m=sys.argv[1]
    if m=='test':
        T=[float(v) for v in sys.argv[2:]]; os.makedirs('tmp_t',exist_ok=True); shoot('film.html','.cfg.run.json',[[t,f'tmp_t/{i}.jpg'] for i,t in enumerate(T)],'tmp_t'); shoot('subs.html','subs.json',[[t,f'tmp_t/{i}.png',0,1920] for i,t in enumerate(T)],'tmp_t')
        c=min(len(T),7); o=Image.new('RGB',(c*270,-(-len(T)//c)*480))
        for i in range(len(T)): o.paste(over(f'tmp_t/{i}.jpg',[f'tmp_t/{i}.png'],(0,1920)).resize((270,480),Image.LANCZOS),(i%c*270,i//c*480))
        o.save('test.png'); shutil.rmtree('tmp_t'); sys.exit()
    A,B=(int(v) for v in sys.argv[2:4]) if len(sys.argv)>3 else (0,N); os.makedirs({'film':'fb','subs':'fc'}[m],exist_ok=True); B=min(B,N)
    with ThreadPoolExecutor(4) as p: list(p.map({'film':film,'subs':subs}[m],[(a,min(a+60,B)) for a in range(A,B,60)]))
    print('DONE',m,B-A,'frames',flush=True)
