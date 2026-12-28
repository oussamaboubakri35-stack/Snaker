#!/usr/bin/env python3
"""Step 2: the "before" picture. The phone photo stays as it is; only the empty edges of the post are filled (LaMa, Apache-2.0), with the same grain.

usage: before.py WORK_DIR lama.onnx [NAME ...]     writes NAME_before.png (2160 x 2700)
"""
import sys

import cv2
import numpy as np
import onnxruntime as ort

W, H = 2160, 2700
work, model, names = sys.argv[1], sys.argv[2], sys.argv[3:] or ["warda", "boga", "harissa", "manar", "oxo"]
net = ort.InferenceSession(model, providers=["CPUExecutionProvider"])


def fill(im, hole):
    x = cv2.resize(im, (512, 512), interpolation=cv2.INTER_AREA)[..., ::-1].astype(np.float32) / 255; m = cv2.dilate((cv2.resize(hole, (512, 512), interpolation=cv2.INTER_AREA) > 0).astype(np.float32), np.ones((5, 5)))       # a wide mask: no dark edge may enter the net
    y = net.run(None, {net.get_inputs()[0].name: x.transpose(2, 0, 1)[None], net.get_inputs()[1].name: m[None, None]})[0][0].transpose(1, 2, 0)[..., ::-1]
    return cv2.resize(np.ascontiguousarray(y), (im.shape[1], im.shape[0]), interpolation=cv2.INTER_CUBIC)


def plain(im, ok):
    """a plain table or wall: its colour goes on smoothly outside the photo, a little darker towards the corners like on a phone"""
    w, acc, tot = ok.astype(np.float32), 0, 0
    small, ws = cv2.resize(im.astype(np.float32) * w[..., None], (270, 338), interpolation=cv2.INTER_AREA), cv2.resize(w, (270, 338), interpolation=cv2.INTER_AREA)
    for k in (3, 7, 16, 36, 80, 170):                                       # near colours first, far colours only where nothing is near
        b, c = cv2.GaussianBlur(small, (0, 0), k, borderType=cv2.BORDER_REFLECT), cv2.GaussianBlur(ws, (0, 0), k, borderType=cv2.BORDER_REFLECT); q = np.clip(c * 1.6, 0, 1) ** 2 * (1 - tot) + 1e-7; acc, tot = acc + b / (c + 1e-6)[..., None] * q[..., None], tot + q
    f = cv2.GaussianBlur(acc / tot[..., None], (0, 0), 5); y, x = np.mgrid[0:338, 0:270]; f = f * (1.06 - .36 * np.clip(np.hypot((x / 270 - .5) * .9, y / 338 - .5) - .12, 0, 1))[..., None]
    return cv2.resize(f, (W, H), interpolation=cv2.INTER_CUBIC)


def grain(s, seed=1):
    r = np.random.default_rng(seed); g = cv2.GaussianBlur(r.standard_normal((H, W)).astype(np.float32), (0, 0), 2.2); return np.clip(g / g.std(), -2.5, 2.5)[..., None] * s


for n in names:
    im, inside, prod = cv2.imread(f"{work}/{n}_photo.png"), cv2.imread(f"{work}/{n}_in.png", 0), cv2.imread(f"{work}/{n}_mask.png", 0)
    if n in ("harissa", "oxo"):                                             # the photo stops very near the product on one side
        far = 60 if n == "harissa" else 16; safe = cv2.erode(cv2.copyMakeBorder(inside, 1, 1, 1, 1, cv2.BORDER_CONSTANT), np.ones((2 * far + 1,) * 2))[1:-1, 1:-1] if n == "harissa" else cv2.erode(inside, np.ones((2 * far + 1,) * 2))
        if n == "harissa":
            y = plain(im, (safe > 128) & (cv2.dilate(prod, np.ones((25, 25))) == 0))
        else:
            y = fill(np.where((safe > 128)[..., None], im, 0).astype(np.uint8), 255 - safe); d = cv2.distanceTransform((safe < 128).astype(np.uint8), cv2.DIST_L2, 5)[..., None] / 260; y = cv2.GaussianBlur(y, (0, 0), 5) * np.clip(1.02 - .22 * d, .6, 1)
        a = cv2.GaussianBlur(cv2.erode(safe, np.ones((2 * far + 1,) * 2) if n == "harissa" else np.ones((31, 31))), (0, 0), far * .55)[..., None] / 255.; a = np.maximum(a, cv2.GaussianBlur(prod, (0, 0), 1.5)[..., None] / 255.); out = im * a + (y + grain(2.2)) * (1 - a); cv2.imwrite(f"{work}/{n}_before.png", np.clip(out, 0, 255).astype(np.uint8)); print(n, flush=True); continue
    inside = cv2.erode(inside, np.ones((13, 13))); prod_fat = cv2.dilate(prod, np.ones((61, 61))); bg = im.copy()
    hole = np.maximum(255 - inside, prod_fat); bg[hole > 0] = np.median(im[(hole == 0)], 0) if (hole == 0).any() else 0
    # the product is taken out first, so that the filled edges are only table or wall, never a copy of the product. Grown ring by ring from the photo outwards
    y = fill(bg, hole); a = cv2.GaussianBlur(cv2.erode(255 - hole, np.ones((61, 61))), (0, 0), 9)[..., None] / 255.; bg = bg * a + y * (1 - a)
    ok = hole == 0; g = im.astype(float) - cv2.GaussianBlur(im, (0, 0), 6); ys, xs = np.nonzero(ok); rng = np.random.default_rng(1); s = [g[..., c][ok].std() for c in range(3)] if ok.any() else [2, 2, 2]; s = [min(3.5, q) for q in s]
    noise = cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 2.2); noise /= noise.std(); noise = np.clip(noise, -2.5, 2.5)[..., None] * np.mean(s) * .8; bg = bg + noise * (1 - a)
    keep = cv2.GaussianBlur(cv2.erode(inside, np.ones((81, 81))), (0, 0), 14)[..., None] / 255.; edge = prod[..., None] / 255.; keep = np.maximum(keep, edge); out = im * keep + bg * (1 - keep)
    cv2.imwrite(f"{work}/{n}_before.png", np.clip(out, 0, 255).astype(np.uint8)); print(n, flush=True)
