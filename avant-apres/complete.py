#!/usr/bin/env python3
"""Photo set, step 5: the full "before". The surroundings come from the completed picture (photo.py, prompt b_NAME), the product stays the true phone photo.

usage: complete.py WORK_DIR NAME COMPLETED.png     reads NAME_fit.png, NAME_fitm.png, NAME_grey.png; writes NAME_before.png (2160 x 2700)
"""
import sys

import cv2
import numpy as np

from align import H, W, match, refine

work, n, f = sys.argv[1:4]; a, m, p = cv2.imread(f"{work}/{n}_fit.png"), cv2.imread(f"{work}/{n}_fitm.png", 0), cv2.imread(f); M, v = match(a, m, p, 6, (.7, 1.15)); M, note = refine(a, m, p, M); T = np.linalg.inv(M); T /= T[2, 2]
y = cv2.warpPerspective(p, T, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).astype(np.float32); g = cv2.resize(cv2.imread(f"{work}/{n}_grey.png"), (W, H)).astype(int); inside = ((np.abs(g - 128).max(2) > 3) * 255).astype(np.uint8); inside = cv2.morphologyEx(inside, cv2.MORPH_CLOSE, np.ones((41, 41)))
A = a.astype(np.float32); near = cv2.dilate(m, np.ones((141, 141))); k = (near > 128) & (cv2.dilate(m, np.ones((31, 31))) < 9) & (cv2.erode(inside, np.ones((61, 61))) > 128); gain = np.clip(np.median(A[k], 0) / np.median(y[k], 0).clip(1), .93, 1.05); y = y * gain      # same exposure as the true photo around the product
r = np.random.default_rng(1); e = cv2.GaussianBlur(r.standard_normal((H, W)).astype(np.float32), (0, 0), 1.8); y += np.clip(e / e.std(), -2.5, 2.5)[..., None] * 2.4; w = cv2.GaussianBlur(cv2.erode(m, np.ones((5, 5))), (0, 0), 1.8)[..., None] / 255.
cv2.imwrite(f"{work}/{n}_before.png", (A * w + y * (1 - w)).clip(0, 255).astype(np.uint8)); print(n, "likeness", round(v, 2), note, "light", gain.round(2), "size of the product", round(float(np.hypot(M[0, 0], M[1, 0]) * W / p.shape[1]), 2))
