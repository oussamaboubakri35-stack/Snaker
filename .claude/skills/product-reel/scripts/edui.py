#!/usr/bin/env python3
"""The pictures and curves for the editing software in the film: real thumbnails, real scopes, real sound waves.
usage: edui.py MAIN VOICE.wav EFFECTS.wav MUSIC.wav      (in the project folder, after plate.py and mix.py --stems) -> ui/*.jpg|png, ui/wave.json"""
import json,os,subprocess,sys,numpy as np
from PIL import Image,ImageEnhance
os.makedirs('ui',exist_ok=True); M=sys.argv[1]; P=Image.open(f'p/{M}.png').convert('RGB')
J=json.load(open('plates.json')); raw=Image.open(J[M]['src']).convert('RGB').resize((1080,1920),Image.LANCZOS)      # the blank can, for the close-up of the drops
def over(bg,f,k=1): b=bg.copy(); i=Image.open(f).convert('RGBA'); b.paste(i,(0,0),i); return b
bg=Image.open(f'L/{M}_bg.png').convert('RGB'); can=over(Image.new('RGB',(1080,1920),(20,24,23)),f'L/{M}_can.png'); lim=over(Image.new('RGB',(1080,1920),(20,24,23)),f'L/{M}_lime.png')
bul=Image.new('RGB',(1080,600),(38,28,22)); b=Image.open('p/bullet.png').convert('RGBA'); b=b.resize((800,int(800*b.height/b.width))); bul.paste(b,(140,(600-b.height)//2),b)
bb=lambda f:Image.open(f).getchannel('A').point(lambda v:255*(v>60)).getbbox()
x0,y0,x1,y1=bb(f'L/{M}_lime.png') or (0,0,600,600); cx=(x0+x1)//2; cy=(y0+y1)//2; h=max(300,y1-y0+40)
c0,d0,c1,d1=bb(f'L/{M}_can.png'); mx=850
T={'bullet':bul,'drops':ImageEnhance.Contrast(raw.crop((690,980,930,1120))).enhance(1.35),'can':can.crop((mx-470,560,mx+230,955)),'fruit':lim.crop((cx-int(h*.9),cy-h//2,cx+int(h*.9),cy+h//2)),'bg':bg.crop((0,900,1080,1510))}
for k,i in T.items(): i.resize((int(i.width*62/i.height),62),Image.LANCZOS).save(f'ui/{k}.jpg',quality=92); i.resize((116,66),Image.LANCZOS).save(f'ui/b_{k}.jpg',quality=92)
# scopes: RGB parade of the picture itself
a=np.asarray(P.resize((84,480),Image.BOX)); s=np.zeros((150,252,3))
for c in range(3):
    for x in range(84):
        q=np.histogram(a[:,x,c],150,(0,256))[0][::-1]; s[:,c*84+x,c]+=q**.6; s[:,c*84+x]+=(q**.6*.25)[:,None]
Image.fromarray((np.clip(s/s.max()*2.6,0,1)*255).astype(np.uint8)).resize((252,150)).save('ui/scope.png')
def env(f):
    y=np.abs(np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','8000','-f','f32le','-'],capture_output=True).stdout,np.float32)); n=len(y)//80; e=y[:n*80].reshape(-1,80).max(1); return [round(float(v),3) for v in np.clip(e/np.percentile(e,99.5),0,1)**.8]
json.dump([env(f) for f in sys.argv[2:5]],open('ui/wave.json','w')); print('ui ready')
