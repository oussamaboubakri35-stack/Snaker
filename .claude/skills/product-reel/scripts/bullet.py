#!/usr/bin/env python3
"""usage: bullet.py PHOTO MASK X0     the flying bullet (without its case) from a side view that points right; X0 = where the case ends in the photo. Writes p/bullet.png"""
import sys
import numpy as np
from PIL import Image,ImageFilter
from scipy.ndimage import gaussian_filter
X0=int(sys.argv[3]); im=Image.open(sys.argv[1]).convert('RGB'); m=Image.open(sys.argv[2]).convert('L')
ma=np.asarray(m); ys,xs=np.where(ma[:,X0:]>128); x0,x1=X0,X0+xs.max()+3; y0,y1=ys.min()-3,ys.max()+4; print(x0,x1,y0,y1)
box=(x0,y0,x1,y1); W=720; H=round((y1-y0)*720/(x1-x0)/1.22)
a=np.asarray(im.crop(box).resize((W,H),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,70,2))).astype(np.float32)/255; al=np.asarray(m.crop(box).resize((W,H),Image.LANCZOS)).astype(np.float32)/255
Y,X=np.mgrid[0:H,0:W].astype(np.float32); c=(Y-H/2)/(H/2)
back=7+20*np.clip(np.abs(c)*1.02,0,1)**6; al*=np.clip((X-back)/2.5,0,1)                       # rounded base
a*=(.35+.65*np.clip((X-back)/46,0,1)**.7)[...,None]                                          # the base turns into shadow
for g in(120,134,148): a*=(1-.42*np.exp(-((X-g-6*c*c)/2.6)**2))[...,None]                    # cannelure ring
u=((X+Y*.55)%64)/64; groove=np.exp(-((u-.5)/.05)**2)*np.clip((X-165)/40,0,1)*np.clip((330-X)/60,0,1); a*=(1-.3*groove)[...,None]
rim=np.clip(np.abs(c)-.62,0,1)/.38; a+=rim[...,None]*np.array([.03,.22,.13])                 # green room in the metal
Image.fromarray((np.dstack([np.clip(a,0,1),al])*255).astype(np.uint8),'RGBA').save('p/bullet.png'); print(W,H)
