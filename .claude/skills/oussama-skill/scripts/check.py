#!/usr/bin/env python3
"""usage: check.py      in the project folder: missing, dark or frozen images, sudden changes, and sheet.png with 48 images of the film"""
import json,os,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
B=json.load(open('film.json'))['song']['bar']; n=round((5.79+16*B+3.13)*60); miss=[i for i in range(n) if not os.path.exists(f'fr/{i:05d}.jpg')]; print('images',n-len(miss),'of',n,'missing',miss[:9])
if miss: raise SystemExit(1)
g=lambda i:np.asarray(Image.open(f'fr/{i:05d}.jpg').convert('L').resize((54,96))).astype(float)
with ThreadPoolExecutor(4) as p: F=np.stack(list(p.map(g,range(n))))
m=F.mean((1,2)); d=np.abs(np.diff(F,axis=0)).mean((1,2)); print('dark',np.where(m<6)[0][:20].tolist(),'frozen',np.where(d<.05)[0][:20].tolist())
print('sudden changes (cuts are normal, black squares or flashes are not):',[f'{(i+1)/60:.2f}s' for i in range(1,n-2) if d[i]>14 and d[i-1]<.5*d[i] and d[i+1]<.5*d[i]])
o=Image.new('RGB',(16*160,3*284))
for k,i in enumerate(np.linspace(8,n-9,48).astype(int)): o.paste(Image.open(f'fr/{i:05d}.jpg').resize((160,284)),(k%16*160,k//16*284))
o.save('sheet.png')
