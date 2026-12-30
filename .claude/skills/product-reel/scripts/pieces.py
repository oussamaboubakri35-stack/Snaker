#!/usr/bin/env python3
"""usage: pieces.py NAME ...     (in the project folder, after plate.py; first NAME = main product) floating fruit cut out sharp and blurred: L/NAME_fr.png, L/NAME_frb.png, L/near.png"""
import sys
from PIL import Image,ImageFilter
for a,n in enumerate(sys.argv[1:]):
    f=Image.open(f'L/{n}_lime.png'); x0,y0,x1,y1=f.getchannel('A').point(lambda v:255*(v>40)).getbbox() or (95,190,515,590); i=f.crop((x0-10,y0-10,x1+10,y1+10)); i.thumbnail((420,400)); p=Image.new('RGBA',(520,500)); p.paste(i,((520-i.width)//2,(500-i.height)//2)); p.save(f'L/{n}_fr.png')
    b=lambda q,r:q.convert('RGBa').filter(ImageFilter.GaussianBlur(r)).convert('RGBA'); b(p.resize((620,596)),9).save(f'L/{n}_frb.png')
    if not a: b(p,17).save('L/near.png')
