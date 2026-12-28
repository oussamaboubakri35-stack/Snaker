#!/usr/bin/env python3
"""Photo set, last step before the words: the detailed picture, with the letters of the label kept exactly as they were, a little contrast and fine grain.

usage: finish.py WORK_DIR NAME DETAILED.png [LETTERS] [x,y,rx,ry,dark]     LETTERS 0 to 1: how much of the letters comes from NAME_mix.png (default 1). The last value adds one soft shadow on the ground under a product that hangs in the air (place and size 0 to 1). Writes NAME_after.png (2160 x 2700)
"""
import sys

import cv2
import numpy as np

work, n, f = sys.argv[1:4]; let = float(sys.argv[4]) if len(sys.argv) > 4 else 1; a, b = cv2.imread(f).astype(np.float32), cv2.imread(f"{work}/{n}_mix.png").astype(np.float32); h, w = a.shape[:2]; m = cv2.resize(cv2.imread(f"{work}/{n}_cut.png", 0), (w, h)); p = cv2.resize(cv2.imread(f"{work}/{n}_fit.png"), (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)
s = cv2.GaussianBlur(p, (0, 0), 2); e = np.hypot(cv2.Sobel(s, cv2.CV_32F, 1, 0), cv2.Sobel(s, cv2.CV_32F, 0, 1)).max(2); k = cv2.morphologyEx((e > 38).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9))) * (cv2.erode(m, np.ones((15, 15))) > 128); k = cv2.GaussianBlur(cv2.dilate(k.astype(np.float32), np.ones((5, 5))), (0, 0), 3)[..., None] * let
b = b + cv2.GaussianBlur(a, (0, 0), 14) - cv2.GaussianBlur(b, (0, 0), 14); y = a * (1 - k) + b * k; y = cv2.resize(y, (2160, 2700), interpolation=cv2.INTER_LANCZOS4); y = y + (y - cv2.GaussianBlur(y, (0, 0), 2.2)) * .5      # letters under the light of the new picture, then sharp

if len(sys.argv) > 5:
    x, y_, rx, ry, d = map(float, sys.argv[5].split(",")); Y, X = np.mgrid[0:2700, 0:2160].astype(np.float32); q = np.exp(-(((X / 2160 - x) / rx) ** 2 + ((Y / 2700 - y_) / ry) ** 2) ** 1.4); lum = cv2.GaussianBlur(y.mean(2), (0, 0), 12); warm = np.clip((lum - 150) / 60, 0, 1); y = y * (1 - d * q * (1 - .7 * warm))[..., None]      # the lit dust in front stays light
g = cv2.GaussianBlur(np.random.default_rng(3).standard_normal((2700, 2160)).astype(np.float32), (0, 0), 1.5); y = y + (g / g.std())[..., None] * 1.1; cv2.imwrite(f"{work}/{n}_after.png", y.clip(0, 255).astype(np.uint8)); print(n, "letters", round(float(k.mean() * 100), 1), "% of the picture")
