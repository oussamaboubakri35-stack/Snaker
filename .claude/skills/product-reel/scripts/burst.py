#!/usr/bin/env python3
"""The can explodes: 144 frames at 60 per second in b/, moved from ONE photo of the burst (juice and pieces fly out fast, then slow motion, real motion blur).
usage: burst.py burst.json [frame,frame,...]      (in the project folder; a few frame numbers = a quick test)
burst.json: src, mask, label, base, hi (as in plates.json); can = [middle, half width]; label_y, label_mid; shape = outline of what stays (can and its torn hole), in photo pixels; still / still_round = other things that must not move (ice on the floor, a leaf stuck on the can); hole = where everything flies from. All but shape in 1080x1920 pixels.
"""
import json,os,sys,numpy as np
from multiprocessing import Pool
from PIL import Image,ImageDraw,ImageFilter
from scipy.ndimage import map_coordinates,gaussian_filter,median_filter,maximum_filter
B=json.load(open(sys.argv[1]))
W,H=1080,1920; c=np.asarray(Image.open(B['src']).convert('RGB').resize((W,H),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6,60,2))).astype(np.float32)/255
m=np.asarray(Image.open(B['mask']).convert('L').resize((W,H),Image.LANCZOS)).astype(np.float32)/255; y,x=np.mgrid[0:H,0:W].astype(np.float32); l=c.mean(2)
base=np.array(B['base']); hi=np.array(B['hi']); g=np.exp(-(((x-560)/620)**2+((y-850)/900)**2))[...,None]; bg=base*(1-.6*g)+hi*.6*g; f=np.clip((y-1375)/90,0,1)[...,None]; bg=bg*(1-f)+base*.86*(1-.35*np.clip((y-1375)/545,0,1)[...,None])*f
sm=np.asarray(Image.fromarray((c*255).astype(np.uint8)).resize((180,320),Image.BOX)).astype(np.float32); room=np.stack([median_filter(sm[...,i],size=61) for i in range(3)],-1); room=np.asarray(Image.fromarray(room.astype(np.uint8)).resize((W,H),Image.BICUBIC)).astype(np.float32)/255
row=np.minimum(room,np.percentile(c[:200],60,axis=(0,1))*1.15); d=np.clip(c-row,0,1); k=np.clip((d.max(2)-.10)/.22,0,1); k=np.maximum(k*np.clip(1-(y-1560)/60,.55,1),0)     # drops and juice are brighter than the dark room
A=np.maximum(m,k)[...,None]; o=np.clip(c+(1-A)*0,0,1)*A+bg*(1-A)
L=np.asarray(Image.open(B['label'])).astype(np.float32)/255; lh,lw=L.shape[:2]; cx,r=B['can']
s=np.clip((x-cx)/r,-1,1); sc=700/lh; u=np.arcsin(s)*r/sc/1.0*.86+lw/2; v=(y-B['label_y']-10*np.sqrt(1-s*s))/sc*.86+B['label_mid']; S=[map_coordinates(gaussian_filter(L[...,i],.6),[v,u],order=1,cval=0) for i in range(4)]
lo=gaussian_filter(l,17); fine=np.clip((l+.02)/(gaussian_filter(l,6)+.02),.25,2.6)**.42; green=np.clip((c[...,1]-c[...,0])*12,0,1)*(l<.55); P=S[3]*(np.abs(s)<.98)*m*(y>B['label_y']-40)
pr=np.stack(S[:3],-1)/np.maximum(S[3][...,None],1e-3)*(.9*fine)[...,None]; P=(P*.95*(1-.6*np.clip((l-lo-.16)/.2,0,1)))[...,None]; o=o*(1-P)+np.clip(pr,0,1)*P
b_all=dict(o=np.clip(o,0,1).astype(np.float32),bg=bg.astype(np.float32),m=m,k=k.astype(np.float32))
Image.fromarray((np.clip(o,0,1)*255).astype(np.uint8)).save('p/burst.png')
o,bg,m,k=(b_all[v] for v in('o','bg','m','k'))
p=Image.new('L',(W,H)); q=ImageDraw.Draw(p); P=B['shape']
q.polygon([(a*1.5,b*1.5) for a,b in P],fill=255); [q.rectangle(tuple(v),fill=255) for v in B['still']]; st=np.asarray(p.filter(ImageFilter.GaussianBlur(5))).astype(np.float32)/255
stc=st.copy(); [q.ellipse(tuple(v),fill=255) for v in B['still_round']]; st=np.asarray(p.filter(ImageFilter.GaussianBlur(3))).astype(np.float32)/255
y=np.mgrid[0:H,0:W][0]; fl=np.clip((y-1560)/60,0,1)
A=np.maximum(m,k); S=A*np.maximum(st,fl)                                         # can, ice on the floor, reflections: do not move
J=m*(1-np.maximum(st,fl)); K=k*(1-m)*(1-np.maximum(st,fl))                       # juice and pieces / fine drops
G=gaussian_filter
near=np.clip(G((maximum_filter((stc>.3).astype(np.float32),41)).astype(np.float32),5),0,1)*np.clip((y-B['label_y']+45)/40,0,1)   # no copy of the can edge in the moving layers
J=J*(1-near); K=K*(1-near)*np.clip((K-.30)/.35,0,1)
J=np.clip((J-.12)/.8,0,1)
lay=lambda a:Image.fromarray((np.dstack([o,a]).clip(0,1)*255).astype(np.uint8),'RGBA')
def pre(a):
    r=np.dstack([o*a[...,None],a]).astype(np.float32); return [Image.fromarray(r[...,i]) for i in range(4)]
LJ,LK=pre(J),pre(K); LB=[Image.fromarray(np.asarray(i.filter(ImageFilter.BoxBlur(0)) if 0 else i)) for i in LK]
cx,cy=B['hole']; FPS=60; N=144
def tr(L,s,rot,dy,ox=0,oy=0):
    c,n=np.cos(rot)/s,np.sin(rot)/s; X,Y=cx+ox,cy+oy+dy; M=(c,n,cx-c*X-n*Y,-n,c,cy+n*X-c*Y); return np.dstack([np.asarray(i.transform((W,H),Image.AFFINE,M,Image.BICUBIC)) for i in L])
def pos(t):
    e=1-np.exp(-t/.11); return .16+.85*e+.016*t, .10+.98*e+.13*t, 34*t*t*.55
def frame(i):
    t=i/FPS+.012; f=bg.copy(); can=o*S[...,None]; f=f*(1-S[...,None])+can
    n=5 if t<.35 else 1; a=np.zeros((H,W,4),np.float32)
    for j in range(n):
        u=t+j/n/FPS*.9; sj,sk,g=pos(u); d=tr(LK,sk,-.03*u,g*1.5); b=tr(LJ,sj,.018*u,g); b=np.clip(b,0,1); d=np.clip(d,0,1); a+=b+d*(1-b[...,3:])
    a/=n; f=f*(1-np.clip(a[...,3:],0,1))+a[...,:3]
    sf=S*st; f=f*(1-(sf*np.clip((y-1050)/40,0,1))[...,None])+o*(sf*np.clip((y-1050)/40,0,1))[...,None]   # front of the can stays in front
    s=2.1+1.5*t; b=tr(LK,s,.2,60*t,40,-60)                                              # big soft drops near the lens
    b=np.dstack([np.asarray(Image.fromarray(gaussian_filter(np.asarray(Image.fromarray(b[...,q]).resize((270,480),Image.BOX)),3)).resize((W,H),Image.BICUBIC)) for q in range(4)]); b=np.clip(b*.55*min(1,t/.15),0,1); f=f*(1-b[...,3:])+b[...,:3]
    Image.fromarray((np.clip(f,0,1)*255).astype(np.uint8)).save(f'b/{i:03d}.jpg',quality=95)
if __name__=='__main__':
    os.makedirs('b',exist_ok=True); L=[int(v) for v in sys.argv[2].split(',')] if len(sys.argv)>2 else range(N)
    with Pool(3) as q: q.map(frame,L,chunksize=1)
