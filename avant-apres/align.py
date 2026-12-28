#!/usr/bin/env python3
"""Photo set, step 3: puts the phone photo and the finished photo on top of each other, so that the product goes on across the line.

The product is found again in the finished photo. The finished photo is cropped, then the phone photo is moved, turned and scaled onto it.
usage: align.py WORK_DIR NAME AFTER.png [ZOOM CX CY]     TURN=6 SIZES=.7-1.2 limits the search. Writes NAME_a.png (after, 2160 x 2700), NAME_b.png (phone photo at the same place), NAME_bin.png (where the photo is), NAME_bm.png (product)
"""
import os
import sys

import cv2
import numpy as np

W, H = 2160, 2700


def small(i, w):
    return cv2.resize(i, None, fx=w / i.shape[1], fy=w / i.shape[1], interpolation=cv2.INTER_AREA)


def feat(i):
    """colour without the slow light changes (3 layers) and edges (1 layer)"""
    q = cv2.cvtColor(i, cv2.COLOR_BGR2LAB).astype(np.float32); e = np.hypot(cv2.Sobel(q[..., 0], cv2.CV_32F, 1, 0), cv2.Sobel(q[..., 0], cv2.CV_32F, 0, 1)); return np.dstack([(q - cv2.GaussianBlur(q, (0, 0), i.shape[1] / 10)) / 60, e[..., None] / 160])


def match(a, ma, b, turn=24, sizes=(.45, 1.4), n=240):
    """similarity that carries picture a (product mask ma) onto picture b: the product is tried at every size and angle, then the best place is refined"""
    A, MA, B = small(a, n), small(ma, n), feat(small(b, n)); ys, xs = np.nonzero(MA > 128); cx, cy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2

    def trial(sc, an):
        d = int(np.hypot(np.ptp(xs), np.ptp(ys)) * sc) + 12; R = cv2.getRotationMatrix2D((cx, cy), an, sc); R[:, 2] += [d / 2 - cx, d / 2 - cy]; t, m = cv2.warpAffine(A, R, (d, d)), cv2.warpAffine(MA, R, (d, d)); y, x = np.nonzero(m > 128); y0, y1, x0, x1 = y.min(), y.max() + 1, x.min(), x.max() + 1
        if y1 - y0 >= B.shape[0] or x1 - x0 >= B.shape[1]:
            return -9, sc, an, R
        m = (cv2.erode(m, np.ones((3, 3)))[y0:y1, x0:x1] > 128).astype(np.float32); T = feat(t)[y0:y1, x0:x1] * m[..., None]; num = sum(cv2.matchTemplate(B[..., c], T[..., c], cv2.TM_CCORR) for c in range(4)); den = np.sqrt(np.maximum(sum(cv2.matchTemplate(B[..., c] ** 2, m, cv2.TM_CCORR) for c in range(4)), 1e-3) * (T ** 2).sum())
        _, v, _, (px, py) = cv2.minMaxLoc(num / den); R[:, 2] += [px - x0, py - y0]; return v, sc, an, R
    best = max((trial(sc, an) for sc in np.geomspace(*sizes, 20) for an in np.linspace(-turn, turn, max(2 * turn // 4, 2) + 1)), key=lambda r: r[0])
    for k, da in ((.03, 2), (.015, 1), (.007, .5)):
        best = max([best] + [trial(best[1] * (1 + i * k), best[2] + j * da) for i in (-1, 0, 1) for j in (-1, 0, 1)], key=lambda r: r[0])
    return np.diag([b.shape[1] / n, b.shape[1] / n, 1.]) @ np.vstack([best[3], [0, 0, 1]]) @ np.diag([n / a.shape[1], n / a.shape[1], 1.]), best[0]


def refine(a, ma, b, M, n=540):
    """last pixels: a free affine (then a perspective) fit of the edges and tones inside the product; kept only when it stays close to M"""
    q = lambda w: np.diag([n / w, n / w, 1.]); g = lambda i: (lambda y: (y - cv2.GaussianBlur(y, (0, 0), 14)) / (np.sqrt(cv2.GaussianBlur((y - cv2.GaussianBlur(y, (0, 0), 14)) ** 2, (0, 0), 14)) + 9))(cv2.cvtColor(small(i, n), cv2.COLOR_BGR2GRAY).astype(np.float32)); A, B, m = g(a), g(b), (cv2.erode(small(ma, n), np.ones((5, 5))) > 128).astype(np.uint8)
    X = np.linalg.inv(q(b.shape[1]) @ M @ np.linalg.inv(q(a.shape[1]))); X /= X[2, 2]; ys, xs = np.nonzero(m); box = np.float32([[xs.min(), ys.min()], [xs.max(), ys.min()], [xs.max(), ys.max()], [xs.min(), ys.max()]])[None]; pos = lambda Z: cv2.perspectiveTransform(box, np.linalg.inv(Z)); p0 = pos(X); best, note = X, "start"
    for kind, name in ((cv2.MOTION_AFFINE, "affine"), (cv2.MOTION_HOMOGRAPHY, "perspective")):
        try:
            w = np.float32(best if kind == cv2.MOTION_HOMOGRAPHY else best[:2]); r, w = cv2.findTransformECC(B, A, w, kind, (3, 300, 1e-6), m, 7); w = np.float64(w); Z = w if w.shape[0] == 3 else np.vstack([w, [0, 0, 1]]); far = np.abs(pos(Z) - p0).max() / n
            if far < .06:
                best, note = Z / Z[2, 2], f"{name} {r:.2f} (moved {far * 100:.1f} %)"
        except cv2.error:
            pass
    return np.linalg.inv(q(b.shape[1])) @ np.linalg.inv(best) @ q(a.shape[1]), note


if __name__ == "__main__":
    work, name, f = sys.argv[1:4]; z, cx, cy = map(float, sys.argv[4:7]) if len(sys.argv) > 4 else (1, .5, .5)
    a, m, i = cv2.imread(f"{work}/{name}_photo.png"), cv2.imread(f"{work}/{name}_mask.png", 0), cv2.imread(f"{work}/{name}_in.png", 0); b = cv2.imread(f); M, v = match(a, m, b, *((int(os.environ["TURN"]), tuple(map(float, os.environ["SIZES"].split("-")))) if "TURN" in os.environ else ())); M, note = refine(a, m, b, M)
    s = z * W / b.shape[1]; C = np.array([[s, 0, W / 2 - cx * b.shape[1] * s], [0, s, H / 2 - cy * b.shape[0] * s], [0, 0, 1.]]); C[0, 2], C[1, 2] = np.clip(C[0, 2], W - b.shape[1] * s, 0), np.clip(C[1, 2], H - b.shape[0] * s, 0)
    T = C @ M; T /= T[2, 2]; w = lambda q, fl=cv2.INTER_CUBIC: cv2.warpPerspective(q, T, (W, H), flags=fl); cv2.imwrite(f"{work}/{name}_a.png", cv2.warpAffine(b, C[:2], (W, H), flags=cv2.INTER_LANCZOS4)); cv2.imwrite(f"{work}/{name}_b.png", w(a)); cv2.imwrite(f"{work}/{name}_bin.png", w(i)); cv2.imwrite(f"{work}/{name}_bm.png", w(m))
    print(name, "likeness", round(v, 3), note, "| turn", round(float(np.degrees(np.arctan2(T[1, 0], T[0, 0]))), 1), "scale", round(float(np.hypot(T[0, 0], T[1, 0])), 2))
