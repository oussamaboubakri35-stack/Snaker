#!/usr/bin/env python3
"""The can in its room, as layers: L/NAME_bg.png (room + floor), L/NAME_can.png (can with its printed label, fruit on the floor), L/NAME_lime.png (floating fruit), p/NAME.png (all together).
usage: plate.py plates.json NAME ...      (in the project folder)
plates.json = {"geo": {...}, "NAME": {"src": photo of the blank can, "mask": from mask.py, "label": transparent label, "base": [r,g,b], "hi": [r,g,b] (room colour, edge and middle, 0 to 1), "K": label width (.84)}}
geo, in pixels of the photo enlarged to 1080x1920: cx, r = middle and half width of the can; top, bottom = straight part of the can; floor = where wall and floor meet; cut = pixels of plain body taken out so that the can isn't too tall; zoom; lift.
"""
import json,sys,numpy as np
from PIL import Image,ImageFilter
from scipy.ndimage import map_coordinates,gaussian_filter
Q=json.load(open(sys.argv[1])); g_={**dict(cx=810,r=161,top=360,bottom=1560,floor=1375,cut=470,zoom=1.2,lift=45,foot=1640),**Q.get("geo",{})}
def make(name):
    q_=Q[name]; src,mask,base,hi,logo,K=q_["src"],q_["mask"],np.array(q_["base"]),np.array(q_["hi"]),q_["label"],q_.get("K",.84)
    W,H=1080,1920; c=np.asarray(Image.open(src).convert('RGB').resize((W,H),Image.LANCZOS)).astype(np.float32)/255; m=np.asarray(Image.open(mask).convert('L').resize((W,H),Image.LANCZOS)).astype(np.float32)/255
    y,x=np.mgrid[0:H,0:W].astype(np.float32); cx,r=float(g_['cx']),float(g_['r'])
    m*=1-((x>cx+r+13)&(y>g_['top']-10)&(y<g_['bottom']+20))
    if q_.get('dark_side'): m*=1-((x>cx+r-7-(y>g_['bottom']+10)*6)&(y>598)&(y<g_['foot']+25))          # the cut-out kept a dark strip beside the can
    lime=m*(x<590)*(y<700); lime_rgb=c.copy()
    m=m*(1-(x<590)*(y<700))
    CUT=g_['cut']; a0,a1=g_['top']+260,g_['top']+340                                                  # a piece of the plain body is taken out, the two parts are blended
    up=np.roll(np.dstack([c,m]),CUT,0); w=np.clip((y-(a0+CUT))/(a1-a0),0,1)[...,None]; zone=((x>cx-r-45)&(y<a1+CUT)&(y>g_['top']-160+CUT-20))[...,None]
    q=np.dstack([c,m]); above=q.copy(); above[...,3]*=~((x>cx-r-45)&(y<g_['top']-160+CUT)); q=np.where(zone,up*(1-w)+q*w,above)
    c,m=q[...,:3],q[...,3]
    S=g_['zoom']; px,py=cx+5,float(g_['foot']); ty=-g_['lift']                                          # then the group comes closer
    def z(a): return map_coordinates(a,[(y-py-ty)/S+py,(x-px)/S+px],order=1,mode='nearest')
    c=np.dstack([z(c[...,i]) for i in range(3)]); m=z(m); f3=lambda X,Y:((X-px)*S+px,(Y-py)*S+py+ty)
    cx,_=f3(cx,0); r=r*S; y0=f3(0,g_['top']+CUT)[1]; y1=f3(0,g_['bottom'])[1]; floor=f3(0,g_['floor'])[1]; print(name,'can',cx,r,y0,y1,'floor',floor)
    c=np.asarray(Image.fromarray((c.clip(0,1)*255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(1.8,80,2))).astype(np.float32)/255; l=c.mean(2)
    g=np.exp(-(((x-520)/620)**2+((y-800)/900)**2))[...,None]; bg=base*(1-.6*g)+hi*.6*g; f=np.clip((y-floor)/90,0,1)[...,None]; bg=bg*(1-f)+base*.86*(1-.35*np.clip((y-floor)/(H-floor),0,1)[...,None])*f
    row=gaussian_filter(np.median(c[:,:60],axis=1,keepdims=True),(12,0,0)); refl=(c-row)*np.clip((y-f3(0,g_['bottom'])[1])/60,0,1)[...,None]*(1-.9*np.clip((x-cx-r-10)/40,0,1)[...,None]); bg=np.clip(bg+np.clip(refl,-.35,.6)*.75,0,1)
    bg*=1-.5*np.exp(-(((x-cx)/(r*1.7))**2+((y-(y1+66))/30)**2))[...,None]
    L=np.asarray(Image.open(logo)).astype(np.float32)/255; lh,lw=L.shape[:2]; s=np.clip((x-cx)/r,-1,1); hh=(y1-y0)
    u=np.arcsin(s)*r/hh*lh/K+lw/2; v=((y-y0-14*np.sqrt(1-s*s)+7)/hh-.5)*lh/K+.5*lh
    P=[map_coordinates(gaussian_filter(L[...,i],.6),[v,u],order=1,cval=0) for i in range(4)]; A=P[3]*(np.abs(s)<.985)*m*(y>y0-6)
    lo=gaussian_filter(l,20); fine=np.clip((l+.02)/(gaussian_filter(l,7)+.02),.25,2.6); zone=(np.abs(s)<.9)&(y>y0)&(y<y1); shade=np.clip(.66+.46*lo/np.percentile(lo[zone],95),0,1.1)*fine**.42*(1-.35*np.abs(s)**6)
    pr=np.stack(P[:3],-1)/np.maximum(P[3][...,None],1e-3)*shade[...,None]; A=(A*.97*(1-.5*np.clip((l-lo-.16)/.2,0,1)))[...,None]; c=c*(1-A)+np.clip(pr,0,1)*A
    sv=lambda a,n:Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(n)
    sv(bg+np.random.default_rng(1).normal(0,.004,(H,W))[...,None],f'L/{name}_bg.png'); sv(np.dstack([c,m]),f'L/{name}_can.png'); sv(np.dstack([lime_rgb,lime]),f'L/{name}_lime.png')
    o=bg*(1-m[...,None])+c*m[...,None]; o=o*(1-lime[...,None])+lime_rgb*lime[...,None]; sv(o,f'p/{name}.png')
for n in sys.argv[2:]: make(n)
