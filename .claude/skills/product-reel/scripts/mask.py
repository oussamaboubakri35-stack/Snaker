#!/usr/bin/env python3
"""usage: mask.py PICTURE OUT.png [--cut]     the shape of the object as a grey mask; with --cut the object itself, cropped, on transparent (to print it on a label)"""
import sys
from PIL import Image
from rembg import new_session, remove
i = Image.open(sys.argv[1]).convert("RGB"); m = remove(i, session=new_session("birefnet-general-lite"), only_mask=True)
if "--cut" in sys.argv:
    s = (i.width * 2, i.height * 2); q = i.resize(s, 3).convert("RGBA"); q.putalpha(m.resize(s, 3)); q.crop(q.getbbox()).save(sys.argv[2])
else: m.save(sys.argv[2])
