#!/usr/bin/env python3
"""A clean cut-out for white paper, without a pale halo.
usage: cut.py PHOTO MASK OUT.png [--gray] [--fabric] [--up 2]     (MASK from mask.py)
--gray = black and white; --fabric = thin cloth or glass photographed on white: what is light lets the paper through"""
import sys,numpy as np
from PIL import Image,ImageFilter
A=sys.argv; U=int(A[A.index('--up')+1]) if '--up' in A else 2
i=Image.open(A[1]).convert('RGB'); W,H=i.width*U,i.height*U; i=i.resize((W,H),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,60,2)); a=np.asarray(i).astype(float)/255; m=np.asarray(Image.open(A[2]).convert('L').resize((W,H),Image.LANCZOS)).astype(float)/255
if '--fabric' in A: k=np.clip((1-a.min(2)-.03)/.97,0,1); al=np.clip(np.maximum(k*1.02,m*.62*np.clip(k*6,0,1)),0,1)*np.clip(m*3,0,1); a=np.clip((a-(1-al[...,None]))/np.maximum(al[...,None],.02),0,1)
else:
    al=np.clip((m-.14)/.78,0,1); e=np.concatenate([a[:,:6].reshape(-1,3),a[:,-6:].reshape(-1,3)]); bg=np.median(e,0)      # the colour of the wall is taken out of the soft edge
    a=np.clip((a-(1-al[...,None])*bg)/np.maximum(al[...,None],.08),0,1)
if '--gray' in A: a=np.dstack([a@np.array([.3,.59,.11])]*3)
q=Image.fromarray((np.dstack([a,al])*255).astype(np.uint8)); q=q.crop(q.getchannel('A').point(lambda v:255*(v>30)).getbbox()); q.thumbnail((1400,2400),Image.LANCZOS); q.save(A[3]); print(q.size,'width / height = %.3f'%(q.width/q.height))
