#!/usr/bin/env python3
"""Photo set, extra step: one small badge with letters (AIR MAX) goes from the phone photo onto the same badge of the made photo.

usage: patch.py WORK_DIR NAME "x,y x,y x,y x,y" "x,y x,y x,y x,y" [after]     the same 4 points of the outline in NAME_fit.png and in NAME_a.png (pixels of a 1088 x 1360 picture, in order around the badge)
Changes NAME_mix.png, or NAME_after.png when the last word is after.
"""
import sys

import cv2
import numpy as np

work, n = sys.argv[1:3]; P, Q = (np.float32([p.split(",") for p in a.split()]) for a in sys.argv[3:5]); to = sys.argv[5] if len(sys.argv) > 5 else "mix"; mix = cv2.imread(f"{work}/{n}_{to}.png").astype(np.float32); H, W = mix.shape[:2]; z = W / 1088; P, Q = P * z, Q * z; b = cv2.resize(cv2.imread(f"{work}/{n}_fit.png"), (W, H), interpolation=cv2.INTER_AREA).astype(np.float32); K = lambda v: np.ones((2 * int(round(v * z / 2)) + 1,) * 2)
M = cv2.getPerspectiveTransform(P, Q); t = cv2.warpPerspective(b, M, (W, H), flags=cv2.INTER_CUBIC); hull = np.zeros((H, W), np.uint8); c = Q.mean(0); cv2.fillConvexPoly(hull, np.int32(c + (Q - c) * 1.25), 255)
lab = lambda i: cv2.cvtColor((i / 255).clip(0, 1), cv2.COLOR_BGR2LAB); red = lambda i: ((lab(i)[..., 1] > 22) & (hull > 0)).astype(np.uint8); k = cv2.morphologyEx(red(t) & red(mix), cv2.MORPH_CLOSE, K(5))      # only where both are the coloured badge
T, X = lab(t), lab(mix); q = cv2.erode(k, K(2)) > 0; T = (T - T[q].mean(0)) * [1.15, .8, .8] + X[q].mean(0); w = cv2.GaussianBlur(cv2.erode(k, K(2)).astype(np.float32), (0, 0), 1.1 * z)[..., None]
cv2.imwrite(f"{work}/{n}_{to}.png", ((cv2.cvtColor(T.astype(np.float32), cv2.COLOR_LAB2BGR) * 255) * w + mix * (1 - w)).clip(0, 255).astype(np.uint8)); print(n, "badge", int(q.sum()), "px")
