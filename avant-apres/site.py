#!/usr/bin/env python3
"""The pictures of the slider of the site (repository personel-web-site, section #avant-apres): the phone photo and the finished post, the product at exactly the same place.

usage: node slides.mjs WORK snaker.svg WORK/site nike=1 7up=1 redbull=1 nutella=1 heinz=1 --site
       python3 site.py WORK SITE_FOLDER/assets/avant-apres          writes NAME-avant.webp and NAME-apres.webp, 1080 x 1350
In the post the product stands lower than in the phone photo. The phone photo follows it, and the background above the product is stretched softly to fill the top: no mirrored band.
"""
import os
import sys

import cv2
import numpy as np

work, out = sys.argv[1:3]
STRETCH = {"7up": (1.05, 22, 100, 250), "nutella": (1.05, 12, 66, 250), "heinz": (1.05, -8, 120, 186)}      # size and place like "move" in slides.mjs, then how much is free above the product
os.makedirs(out, exist_ok=True)
for n in ("nike", "7up", "redbull", "nutella", "heinz"):
    a = cv2.imread(f"{work}/site/site_{n}_avant.png"); b = cv2.imread(f"{work}/site/site_{n}_apres.png")
    if n in STRETCH:
        z, dx, dy, free = STRETCH[n]; im = cv2.imread(f"{work}/{n}_before.png"); Y, X = np.mgrid[0:2700, 0:2160].astype(np.float32) / 2
        u = np.clip(Y / (dy + z * free), 0, 1); y = np.where(u < 1, (free - dy / z) * u + dy / z * u * u, (Y - dy) / z)
        a = cv2.remap(im, (2 * ((X - 540 - dx) / z + 540)).astype(np.float32), (2 * y).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    for k, im in (("avant", a), ("apres", b)):
        cv2.imwrite(f"{out}/{n}-{k}.webp", cv2.resize(im, (1080, 1350), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_WEBP_QUALITY, 80])
