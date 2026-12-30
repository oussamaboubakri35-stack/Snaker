#!/usr/bin/env python3
"""The last shot, as layers that can move: L/end_bg.png, L/end_fg.png, L/end_f0..2.png (floating fruit), L/end.json (their middles).
usage: poster.py poster.json      (in the project folder)
poster.json: src = the poster photo (896x1120, blank can in the middle), mask, label, base, hi; can = [middle, half width, top, bottom] of the straight part of the can and cut = pixels of plain body to take out, all in photo pixels.
"""
import json,sys,numpy as np
from PIL import Image,ImageFilter
from scipy.ndimage import map_coordinates,gaussian_filter,label,binary_dilation
E=json.load(open(sys.argv[1]))
W,H=1080,1920; T=70; k=1080/896
im=Image.open(E['src']).convert('RGB').resize((1080,1350),Image.LANCZOS); a=np.asarray(im).astype(np.float32)/255; m=np.asarray(Image.open(E['mask']).convert('L').resize((1080,1350),Image.LANCZOS)).astype(np.float32)/255
y,x=np.mgrid[0:1350,0:1080].astype(np.float32); cx,r=E['can'][0]*k,E['can'][1]*k
# shorter can
TOP,BOT=E['can'][2:]; C=int(E['cut']*k); b0,b1=int((TOP+199)*k),int((TOP+254)*k); LX,RX=E['can'][0]-E['can'][1]-25,E['can'][0]+E['can'][1]+26; z=((x>LX*k)&(x<RX*k)); q=np.dstack([a,m]); up=np.roll(q,C,0); w=np.clip((y-(b0+C))/(b1-b0),0,1)[...,None]
sl=gaussian_filter(a[:,int((LX-16)*k):int((LX-2)*k)].mean(1,keepdims=True),(8,0,0)); sr_=gaussian_filter(a[:,int((RX+2)*k):int((RX+15)*k)].mean(1,keepdims=True),(8,0,0)); wx=np.clip((x-LX*k)/((RX-LX)*k),0,1)[...,None]; side=np.dstack([sl*(1-wx)+sr_*wx,np.zeros_like(m)]); top=np.where((y<(TOP-86)*k+C)[...,None],side,up)
q=np.where((z&(y<b1+C))[...,None],np.where((y<b0+C)[...,None],top,up*(1-w)+q*w),q); a,m=q[...,:3],q[...,3]
a=np.asarray(Image.fromarray((a.clip(0,1)*255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(1.6,60,2))).astype(np.float32)/255; c0=a.copy()
Y,X=y/k,x/k; lum=a.mean(2,keepdims=True); bgk=(np.clip(1-m,0,1)*np.clip((lum[...,0]-.30)/.22,0,1))[...,None]; base=np.array(E['base']); glow=np.exp(-(((X-448)/430)**2+((Y-430)/520)**2))[...,None]
tint=lum**1.05*(base*(1-.62*glow)+np.array(E['hi'])*(.62*glow))*1.12; a=a*(1-.80*bgk)+tint*.80*bgk
# label
L=np.asarray(Image.open(E['label'])).astype(np.float32)/255; lh,lw=L.shape[:2]; y0,y1=(TOP+E['cut'])*k,BOT*k; hh=y1-y0; K=.90; s=np.clip((x-cx)/r,-1,1)
u=np.arcsin(s)*r/hh*lh/K+lw/2; v=((y-y0-12*np.sqrt(1-s*s)+6)/hh-.5)*lh/K+.5*lh; P=[map_coordinates(gaussian_filter(L[...,i],.6),[v,u],order=1,cval=0) for i in range(4)]; A=P[3]*(np.abs(s)<.985)*m*(y>y0-5)
l=c0.mean(2); lo=gaussian_filter(l,14*k); fine=np.clip((l+.02)/(gaussian_filter(l,5*k)+.02),.25,2.6); zn=(np.abs(s)<.9)&(y>y0)&(y<y1); sh=np.clip(.84+.25*lo/np.percentile(lo[zn],95),0,1.06)*fine**.42
A=(A*.96*(1-.5*np.clip((l-lo-.16)/.2,0,1)))[...,None]; a=a*(1-A)+np.clip(np.stack(P[:3],-1)/np.maximum(P[3][...,None],1e-3)*sh[...,None],0,1)*A
a=np.clip(a,0,1); a=a+.10*(a-.5)*(1-np.abs(2*a-1))
# layers
lab,n=label(m>.35); fl=[]
for i in range(1,n+1):
    p=lab==i; ys,xs=np.where(p)
    if len(ys)>5000 and ys.max()<720*k and not (xs.min()<cx<xs.max()): fl.append((len(ys),i,xs.mean(),ys.mean()))
print([(int(s),int(cx_),int(cy_)) for s,_,cx_,cy_ in fl]); fm=np.zeros_like(m); info=[]
for j,(_,i,ex,ey) in enumerate(sorted(fl,reverse=True)):
    p=gaussian_filter(binary_dilation(lab==i,iterations=8).astype(np.float32),1.5)*m; fm=np.maximum(fm,p); o=np.zeros((H,W,4),np.float32); o[T:T+1350]=np.dstack([a,p]); Image.fromarray((o*255).astype(np.uint8)).save(f'L/end_f{j}.png'); info.append([ex,ey+T])
hole=np.clip(m*1.3,0,1); hole=np.maximum(hole,gaussian_filter((hole>.05).astype(np.float32),4)); hole[int(700*k):]=0; wt=1-hole; fill=np.stack([gaussian_filter(a[...,i]*wt,46)/np.maximum(gaussian_filter(wt,46),1e-3) for i in range(3)],-1); bg=a*wt[...,None]+fill*hole[...,None]
def ext(c):
    o=np.zeros((H,W,3),np.float32); o[T:T+1350]=c; o[:T]=gaussian_filter(c[:6].mean(0,keepdims=True),(0,30,0)); n=H-T-1350; rf=c[-n:][::-1]
    for i in range(5): sg=6+i*14; g=gaussian_filter(rf,(sg*.7,sg,0),mode='nearest'); o[T+1350+i*n//5:T+1350+(i+1)*n//5]=g[i*n//5:(i+1)*n//5]
    o[T+1336:]=gaussian_filter(o[T+1336:],(5,2,0),mode='nearest'); return o*(1-.5*np.clip((np.arange(H)[:,None,None]-1330)/260,0,1))
B=ext(bg); G=ext(a); Image.fromarray((B.clip(0,1)*255).astype(np.uint8)).save('L/end_bg.png')
fa=np.zeros((H,W),np.float32); fa[T:T+1350]=np.clip(m-fm,0,1); Image.fromarray((np.dstack([G,fa]).clip(0,1)*255).astype(np.uint8)).save('L/end_fg.png'); json.dump(info,open('L/end.json','w')); print(info)
