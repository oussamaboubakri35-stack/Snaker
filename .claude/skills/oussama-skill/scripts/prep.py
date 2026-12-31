#!/usr/bin/env python3
"""usage: prep.py      in the project folder, after site.cjs. Reads film.json and fills a/: melting letters, posts, posters, portrait, clips and videos cut into images (60 per second)."""
import json,os,shutil,subprocess,sys,numpy as np
from concurrent.futures import ThreadPoolExecutor
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from PIL import Image,ImageOps
J=json.load(open('film.json')); I={}; os.makedirs('a/p',exist_ok=True)
for i,y in enumerate(np.linspace(1979,2050,10)):
    if not os.path.exists(f'a/f/C{i}.ttf'): instancer.instantiateVariableFont(TTFont('a/f/Climate.ttf'),{'YEAR':float(y)}).save(f'a/f/C{i}.ttf')
if os.path.exists('a/hero.jpg'):  # the top of the page as a visitor sees it: scroll animations leave its texts on top of each other in the long picture
    m=Image.open('a/site0.jpg').convert('RGB'); m.paste(Image.open('a/hero.jpg'),(0,0)); m.save('a/site0.jpg',quality=92)
def pic(f): return ImageOps.exif_transpose(Image.open(f))
I['posts']=[]
for i,f in enumerate(J['posts']): m=pic(f).convert('RGB'); m.thumbnail((1080,1600),Image.LANCZOS); m.save(f'a/p/post{i}.jpg',quality=93); I['posts'].append(round(m.height/m.width,4))
D=J['trades']['design']['posters']; assert D,'trades.design.posters needs at least one picture'
for i in range(4): ImageOps.fit(pic(D[i%len(D)]).convert('RGB'),(720,1280),Image.LANCZOS).save(f'a/p/poster{i}.jpg',quality=93)
m=pic(J['me']).convert('RGBA'); assert np.asarray(m)[...,3].min()<20,'"me" must be a cut-out: a PNG with a transparent background'
m=m.crop(m.getchannel('A').getbbox()) if J.get('crop_me') else m; m.thumbnail((1200,1500),Image.LANCZOS); m.save('a/p/me.png'); I['me']=round(m.height/m.width,4)
def rate(f): a,b=subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=r_frame_rate','-of','csv=p=0',f],capture_output=True,text=True,check=True).stdout.strip().strip(',').split('/'); return float(a)/float(b)
def cut(f,at,sec,fps,n,w,h,d,q=3):
    shutil.rmtree(d,ignore_errors=True); os.makedirs(d); smooth=f'minterpolate=fps={fps}:mi_mode=mci:mc_mode=aobmc:vsbmc=1,' if fps==60 and rate(f)<50 else f'fps={fps},'
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(at),'-t',str(sec+.3),'-i',f,'-vf',f'{smooth}scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}','-frames:v',str(n),'-q:v',str(q),d+'/%03d.jpg'],check=True)
    k=len(os.listdir(d)); assert k>=n-2,f'{f}: only {k} of {n} images after second {at}; choose an earlier second'
    for j in range(k+1,n+1): shutil.copy(f'{d}/{k:03d}.jpg',f'{d}/{j:03d}.jpg')
C=J['clips']; assert len(C)>=8,'at least 8 clips'; assert len(J['videos'])==3 and all(len(v['at'])==4 for v in J['videos']),'exactly 3 videos with 4 seconds each'; I['clips']=len(C); M=J['trades']['motion']; I['boom']=int(round((M['to']-M['from'])*60))
T=[(c['file'],c['at'],3,30,88,450,800,f'a/c{i}') for i,c in enumerate(C)]+[(M['file'],M['from'],M['to']-M['from'],60,I['boom'],1080,1920,'a/boom',2)]+[(v['file'],s,1,60,60,1080,1920,f'a/v{i}{j}',2) for i,v in enumerate(J['videos']) for j,s in enumerate(v['at'])]
with ThreadPoolExecutor(3) as p: list(p.map(lambda a:cut(*a),T))
json.dump(I,open('a/info.json','w')); print('ready',I)
