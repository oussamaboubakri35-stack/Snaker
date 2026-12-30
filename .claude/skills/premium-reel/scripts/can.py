#!/usr/bin/env python3
"""A clean product cut out with its label printed on it. usage: can.py can.json -> p/can.png (transparent, trimmed)
can.json: src, mask, label; can = [middle, half width, top, bottom] of the straight body, cut = pixels of plain body to take out, K = label width"""
import json,sys,numpy as np
from PIL import Image,ImageFilter
from scipy.ndimage import map_coordinates,gaussian_filter
E=json.load(open(sys.argv[1])); U=E.get('up',2); i=Image.open(E['src']).convert('RGB'); W,H=i.width*U,i.height*U; a=np.asarray(i.resize((W,H),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2.2,70,2))).astype(np.float32)/255; m=np.asarray(Image.open(E['mask']).convert('L').resize((W,H),Image.LANCZOS)).astype(np.float32)/255
cx,r,t,b=[v*U for v in E['can']]; C=int(E['cut']*U); y0=int(t+(b-t)*.45); f=int(60*U); q=np.dstack([a,m]); y,x=np.mgrid[0:H,0:W].astype(np.float32)
if C: d=np.roll(q,C,0); w=np.clip((y-(y0+C))/f,0,1)[...,None]; q=np.where((y<y0+C)[...,None],d,d*(1-w)+q*w); q[:C]=0
a,m=q[...,:3],q[...,3]; t+=C; h=b-t; L=np.asarray(Image.open(E['label']).resize((2000,2480),Image.LANCZOS)).astype(np.float32)/255; lh,lw=L.shape[:2]; K=E.get('K',.88); s=np.clip((x-cx)/r,-1,1); l=a.mean(2)
u=np.arcsin(s)*r/h*lh/K+lw/2; v=((y-t-13*U*np.sqrt(1-s*s)+6*U)/h-.5)*lh/K+.5*lh; P=[map_coordinates(L[...,i],[v,u],order=1,cval=0) for i in range(4)]; A=P[3]*(np.abs(s)<.985)*m*(y>t)*(y<b)
lo=gaussian_filter(l,10*U); fine=np.clip((l+.02)/(gaussian_filter(l,3.5*U)+.02),.25,2.6)**.42; z=(np.abs(s)<.9)&(y>t)&(y<b); sh=np.clip(.68+.44*lo/np.percentile(lo[z],95),0,1.1)*fine*(1-.35*np.abs(s)**6); A=(A*.97*(1-.5*np.clip((l-lo-.16)/.2,0,1)))[...,None]
a=a*(1-A)+np.clip(np.stack(P[:3],-1)/np.maximum(P[3][...,None],1e-3)*sh[...,None],0,1)*A; o=Image.fromarray((np.clip(np.dstack([a,np.clip((m-.12)/.8,0,1)]),0,1)*255).astype(np.uint8)); o=o.crop(o.getchannel('A').point(lambda v:255*(v>40)).getbbox()); o.save('p/can.png'); print(o.size,round(o.width/o.height,3))
