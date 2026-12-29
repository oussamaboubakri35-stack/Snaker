#!/usr/bin/env python3
"""Reel, step 1: the campaign photos made tall (9:16), without the product, so that it can move alone, and their depth.

usage: tall.py WORK_DIR in NAME...                 writes WORK_DIR/tall/NAME_in.png: the photo with grey where something must be filled. Then photo.py with jobs_reel.json
       tall.py WORK_DIR out NAME=FILLED.png...     puts the real photo back on the filled one, and writes tall/NAME.png, tall/NAME_full.png (with the product, for move.py)
       DEPTH=MODEL_DIR tall.py WORK_DIR depth NAME...   Depth Anything V2 Small (Apache 2.0): tall/NAME_depth.png, white = near
"""
import os
import sys

import cv2
import numpy as np

W, H, TOP, K = 1080, 1920, 285, 1.5
WIPE = {"heinz": (672, 600, 744, 845)}                                                  # a thin line left by the old edge, on a plain background: smoothed (x0, y0, x1, y1)
WIDE = {"redbull": 1536}                                                             # the camera goes to the right: a longer wall
work, what, names = sys.argv[1], sys.argv[2], sys.argv[3:]; os.makedirs(f"{work}/tall", exist_ok=True)
pics = lambda n, s: [cv2.resize(cv2.imread(f"{work}/{n}_{k}.png", g), (round(1080 * s), round(1350 * s)), interpolation=cv2.INTER_AREA) for k, g in (("after", 1), ("cut", 0))]
if what == "in":
    for n in names:
        a, m = pics(n, 1); a[cv2.dilate(m, np.ones((13, 13))) > 20] = 128; c = np.full((H, WIDE.get(n, W), 3), 128, np.uint8); c[TOP:TOP + 1350, :W] = a; cv2.imwrite(f"{work}/tall/{n}_in.png", c)
if what == "out":
    for x in names:
        n, f = x.split("="); w, h = round(WIDE.get(n, W) * K), round(H * K); a, m = pics(n, K); y, x1 = round(TOP * K), a.shape[1]
        G = cv2.resize(cv2.imread(f), (w, h), interpolation=cv2.INTER_LANCZOS4).astype(np.float32); G += .5 * (G - cv2.GaussianBlur(G, (0, 0), 2.2)); T = np.zeros_like(G); T[y:y + a.shape[0], :x1] = a; V = np.zeros((h, w), np.float32); V[y:y + a.shape[0], :x1] = 1
        M = np.zeros_like(V); M[y:y + a.shape[0], :x1] = m / 255.; hole = cv2.dilate(M, np.ones((21, 21))) > .08; near = cv2.erode(np.float32(~hole), np.ones((9, 9))); near = cv2.GaussianBlur(near, (0, 0), 3.5); S = np.float32(V > 0) * (~hole)
        for s, z in ((300, 8), (110, 8), (28, 2)):                                   # same colours as the real photo, from far to near
            lo = lambda q: cv2.resize(q, (w // z, h // z), interpolation=cv2.INTER_AREA); b = cv2.GaussianBlur(lo(S), (0, 0), s / z)[..., None]; q = cv2.GaussianBlur(lo((T - G) * S[..., None]), (0, 0), s / z); c = q / np.maximum(b, 1e-4) * (1 if s > 200 else np.clip(b * 5, 0, 1)); G += cv2.resize(np.float32(c), (w, h), interpolation=cv2.INTER_CUBIC)
        e = 46; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); d = np.minimum(yy - y, y + a.shape[0] - 1 - yy); d = np.minimum(d, x1 - 1 - xx) if w > x1 else d; r = np.clip(d / e, 0, 1); r = (r * r * (3 - 2 * r) * near)[..., None]; P = G * (1 - r) + T * r
        if n in WIPE:
            x0, y0, xe, ye = [round(v * K) for v in WIPE[n]]; q = np.linspace(0, 1, xe - x0)[None, :, None]; L, Q = [cv2.GaussianBlur(P[y0:ye, c - 8:c + 8].mean(1, keepdims=True), (1, 0), sigmaX=.1, sigmaY=12).reshape(-1, 1, 3) for c in (x0, xe)]; v = np.clip(np.minimum(np.arange(ye - y0), ye - y0 - 1 - np.arange(ye - y0)) / 24, 0, 1)[:, None, None]; P[y0:ye, x0:xe] = P[y0:ye, x0:xe] * (1 - v) + v * (L * (1 - q) + Q * q + np.random.default_rng(1).normal(0, 2.2, (ye - y0, xe - x0, 1)))
        cv2.imwrite(f"{work}/tall/{n}.png", np.clip(P, 0, 255).astype(np.uint8)); F = P * (1 - M[..., None]) + T * M[..., None]; cv2.imwrite(f"{work}/tall/{n}_full.png", np.clip(F, 0, 255).astype(np.uint8)); print(n, P.shape)
if what == "depth":
    import torch
    from PIL import Image
    from transformers import AutoImageProcessor, AutoModelForDepthEstimation
    M = os.environ["DEPTH"]; pr, mo = AutoImageProcessor.from_pretrained(M), AutoModelForDepthEstimation.from_pretrained(M)
    for n in names:
        im = Image.open(f"{work}/tall/{n}.png").convert("RGB"); im = im.resize((im.width // 2, im.height // 2))
        with torch.no_grad(): d = mo(**pr(images=im, return_tensors="pt")).predicted_depth[0].numpy()
        lo, hi = np.percentile(d, (1, 99)); d = np.clip((d - lo) / (hi - lo), 0, 1); cv2.imwrite(f"{work}/tall/{n}_depth.png", cv2.resize((d * 255).astype(np.uint8), im.size, interpolation=cv2.INTER_CUBIC)); print(n, "depth")
