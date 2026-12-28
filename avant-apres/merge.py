#!/usr/bin/env python3
"""Photo set, step 4: the true label back into the made photo, so that every letter is right, and the same outline in both halves.

1. The product of the phone photo (already at its place, align.py) is bent a little until its outline is the outline of the made photo.
2. It takes the light and the water drops of the made photo. What stands in front of it (ice, chips, bread) stays in front.
usage: SAM=MODEL_DIR merge.py WORK_DIR NAME [front=.6] [label=x,y,x,y] [hold=.25,.8] [not=x,y,x,y] [beads=.7]
front: from this height down (0 to 1 in the product) things may hide it. label: take only this part from the phone photo, the rest stays as in the made photo. not: a part to leave as in the made photo (a finger).
hold: the part of the height that already fits; above and below it is stretched. Writes NAME_mix.png (1088 x 1360), NAME_cut.png (the product in it), NAME_grey.png (phone photo on grey, to complete), NAME_fit.png and NAME_fitm.png (phone photo and product, 2160 x 2700)
"""
import sys

import cv2
import numpy as np

from cut import segment

w, h = 1088, 1360


def sides(m, rows):
    """left and right edge of a mask on each of these rows, smoothed"""
    e = np.array([(lambda x: (x[0], x[-1]) if len(x) > 20 else (np.nan, np.nan))(np.nonzero(m[y] > 128)[0]) for y in rows], float); ok = ~np.isnan(e[:, 0])
    return np.stack([np.interp(np.arange(len(rows)), np.nonzero(ok)[0], cv2.GaussianBlur(e[ok, c][None], (0, 0), 3)[0]) for c in (0, 1)], 1)


if __name__ == "__main__":
    work, n = sys.argv[1:3]; O = dict(a.split("=") for a in sys.argv[3:]); front = float(O.get("front", 2)); rd = lambda s, f=1: cv2.imread(f"{work}/{n}_{s}.png", f); g = lambda i: cv2.resize(i, (w, h), interpolation=cv2.INTER_AREA)
    a, B0, m0, i0 = g(rd("a")).astype(np.float32), rd("b"), rd("bm", 0), rd("bin", 0); m = g(m0); ys, xs = np.nonzero(m > 128); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    core = cv2.erode(m, np.ones((25, 25))); pts = [(xs[k] / w, ys[k] / h) for k in np.linspace(0, len(xs) - 1, 14).astype(int)[1:-1] if core[ys[k], xs[k]] > 128 and ys[k] < y0 + (y1 - y0) * min(front, 1)][:6]; z, _ = segment(a.astype(np.uint8), (max(x0 / w - .02, 0), max(y0 / h - .02, 0), min(x1 / w + .02, 1), min(y1 / h + .02, 1)), pts); z = cv2.resize(z * 255, (w, h), interpolation=cv2.INTER_AREA)
    low = int(y0 + (y1 - y0) * min(front, 1)); above = z[:low]
    for row in above:                                                       # a drawing on the label (a knife) is not a thing in front of the product
        q = np.nonzero(row > 128)[0]
        if len(q) > 20:
            row[q[0]:q[-1] + 1] = 255
    Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
    if "hold" in O:
        p, q = (y0 + (y1 - y0) * float(v) for v in O["hold"].split(",")); wide = lambda k: (lambda r: (r[0], r[-1]))(np.nonzero((k > 128).sum(1) > .45 * (x1 - x0))[0]); (to, bo), (td, bd) = wide(m), wide(z); bd = bo if front < 1 else bd
        sy = np.interp(np.arange(h), [td - 1, td, p, q, bd, bd + 1], [to - 1, to, p, q, bo, bo + 1]); sy[:int(td)] = np.arange(int(td)) + to - td; sy[int(bd) + 1:] = np.arange(int(bd) + 1, h) + bo - bd; sy = cv2.GaussianBlur(sy.astype(np.float32)[None], (0, 0), 6)[0]
        m1 = cv2.remap(m, X, np.repeat(sy[:, None], w, 1), cv2.INTER_LINEAR); rows = np.arange(int(td) + 8, min(int(bd) - 8, low)); so, sd = sides(m1, rows), sides(z, rows); full = lambda s: np.stack([np.interp(np.arange(h), rows, cv2.GaussianBlur(s[:, c][None].astype(np.float32), (0, 0), 9)[0]) for c in (0, 1)], 1); so, sd = full(so), full(sd); t = np.linspace(-1, 1, h)      # the difference between the outlines is a calm curve: a finger over the edge does not count
        for c in (0, 1):
            d, k = (so - sd)[rows, c], np.ones(len(rows))
            for _ in range(12):
                f = np.polyfit(t[rows], d, 3, w=k); r = np.abs(d - np.polyval(f, t[rows])); k = 1 / (1 + (r / 2.5) ** 2)
            so[:, c] = sd[:, c] + np.interp(np.arange(h), rows, np.polyval(f, t[rows]))
        sx = np.stack([np.interp(np.arange(w), [sd[y, 0] - 260, sd[y, 0], sd[y, 1], sd[y, 1] + 260], [sd[y, 0] - 260, so[y, 0], so[y, 1], sd[y, 1] + 260]) for y in range(h)]).astype(np.float32); print(n, "top", round(float(td - to)), "bottom", round(float(bd - bo)), "sides at most", round(float(np.abs(so - sd).max())), "px")
        up = lambda k: cv2.resize(k, (B0.shape[1], B0.shape[0]), interpolation=cv2.INTER_CUBIC) * (B0.shape[1] / w); mx, my = up(sx), up(np.repeat(sy[:, None], w, 1)); B0, m0, i0 = (cv2.remap(k, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT) for k in (B0, m0, i0)); m = g(m0)
    cv2.imwrite(f"{work}/{n}_fit.png", B0); cv2.imwrite(f"{work}/{n}_fitm.png", m0); b, i = g(B0).astype(np.float32), g(i0)
    zs = cv2.erode(cv2.GaussianBlur(z, (0, 0), 1.5), np.ones((5, 5))) / 255.; M = cv2.GaussianBlur(cv2.erode(m, np.ones((5, 5))), (0, 0), 1.5).astype(np.float32) / 255 * cv2.GaussianBlur(zs.astype(np.float32), (0, 0), 1.2)
    lin = lambda c: (c / 255) ** 2.2; bl = lambda c, k, s: cv2.GaussianBlur(c * k[..., None], (0, 0), s) / (cv2.GaussianBlur(k, (0, 0), s)[..., None] + 1e-4); zz = (np.minimum(z, m) > 200).astype(np.float32); A, B = lin(a), lin(b); s = (x1 - x0) / 9
    la, lb = bl(A, zz, s), bl(B, zz, s); y = np.clip((la.mean(2) + .03) / (lb.mean(2) + .03), .4, 2.4)[..., None]; tint = (la / la.mean(2, keepdims=True).clip(1e-3)) / (lb / lb.mean(2, keepdims=True).clip(1e-3)).clip(1e-3); C = np.clip(B * y * np.clip(tint, .8, 1.25) ** .5, 0, 1) ** (1 / 2.2) * 255
    L_ = cv2.GaussianBlur(b, (0, 0), 1.6); e = np.hypot(cv2.Sobel(L_, cv2.CV_32F, 1, 0), cv2.Sobel(L_, cv2.CV_32F, 0, 1)).max(2); flat = 1 - cv2.GaussianBlur(cv2.dilate((e > 26).astype(np.float32), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11))), (0, 0), 2.5); L2 = cv2.GaussianBlur(a, (0, 0), 5); e2 = np.hypot(cv2.Sobel(L2, cv2.CV_32F, 1, 0), cv2.Sobel(L2, cv2.CV_32F, 0, 1)).max(2); flat = flat * (1 - cv2.GaussianBlur(cv2.dilate((e2 > float(O.get("ghost", 22))).astype(np.float32), np.ones((13, 13))), (0, 0), 3))    # drops only on the flat colours, never on the letters, and no second outline of the letters of the made photo
    hp = a.mean(2); hp = hp - cv2.GaussianBlur(hp, (0, 0), 7)
    if "beads" in O:                                                        # cold can: pieces with real drops are repeated where the letters left a gap, so that the whole can is wet
        r, q = np.random.default_rng(5), 56; inner = cv2.erode((zz * (flat > .97)).astype(np.uint8), np.ones((3, 3))); area = cv2.boxFilter(inner.astype(np.float32), -1, (q, q)); en = cv2.boxFilter(hp ** 2 * inner, -1, (q, q)); en[area < .93] = 0; assert (en > 0).any(), 'beads: no free piece with drops in this photo, leave it out'; cy, cx = np.nonzero(en > np.percentile(en[en > 0], 55)); tex, tw = np.zeros((h, w), np.float32), np.full((h, w), 1e-3, np.float32); f = np.minimum.outer(np.minimum(np.arange(q), q - 1 - np.arange(q)), np.full(q, 99)); f = np.clip(np.minimum(f, f.T) / 9, 0, 1).astype(np.float32) ** 2
        for yy in range(y0, min(y1, h - q), q - 14):
            for xx in range(x0, min(x1, w - q), q - 14):
                k = r.integers(len(cy)); t = hp[cy[k] - q // 2:cy[k] + q // 2, cx[k] - q // 2:cx[k] + q // 2][:, ::r.choice([-1, 1])]; tex[yy:yy + q, xx:xx + q] += t * f; tw[yy:yy + q, xx:xx + q] += f
        hp = hp * flat + tex / tw * (1 - flat) * float(O["beads"])
    else:
        hp = hp * flat
    C = C + hp[..., None] * float(O.get("drops", .9))
    if "not" in O:
        u, v, U, V = map(float, O["not"].split(",")); L = np.zeros((h, w), np.float32); L[int(y0 + v * (y1 - y0)):int(y0 + V * (y1 - y0)), max(int(x0 + u * (x1 - x0)), 0):int(x0 + U * (x1 - x0))] = 1; M = M * (1 - cv2.GaussianBlur(L, (0, 0), 9))
    if "label" in O:
        L = np.zeros((h, w), np.float32)
        for box in O["label"].split("/"):
            u, v, U, V = map(float, box.split(",")); L[int(y0 + v * (y1 - y0)):int(y0 + V * (y1 - y0)), int(x0 + u * (x1 - x0)):int(x0 + U * (x1 - x0))] = 1
        M = M * cv2.GaussianBlur(L, (0, 0), 5)
    cv2.imwrite(f"{work}/{n}_cut.png", cv2.GaussianBlur(cv2.erode(z, np.ones((3, 3))), (0, 0), 1))
    cv2.imwrite(f"{work}/{n}_mix.png", (C * M[..., None] + a * (1 - M[..., None])).clip(0, 255).astype(np.uint8)); k = (cv2.erode(i, np.ones((9, 9))) > 250)[..., None]; cv2.imwrite(f"{work}/{n}_grey.png", (b * k + 128 * (1 - k)).astype(np.uint8)); print(n, "ok")
