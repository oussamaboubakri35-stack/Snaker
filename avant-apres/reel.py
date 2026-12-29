#!/usr/bin/env python3
"""Reel, step 4: the film (1080 x 1920, 30 images a second). Phone photo -> the line passes -> the campaign photo, alive: camera, dust, vapour, light, shadow. Everything falls on the beat.

usage: reel.py WORK_DIR sound.wav OUT.mp4 [T1,T2,... | FROM-TO]     with times it only writes those images (OUT_T.jpg); with 120-240 only those frames, without sound
WORK_DIR: NAME_before.png, NAME_after.png, NAME_cut.png (photo set), parts/ (reel.mjs), tall/NAME.png and tall/NAME_depth.png (tall.py), move/NAME/000.png... (move.py)
"""
import glob
import os
import subprocess
import sys

import cv2
import numpy as np

FPS, BEAT, W, H, TOP = 30, 60 / 138, 1080, 1920, 285
# name, start, moment the line passes, end (in beats of the music)
SHOTS = [("nike", 0, 3, 8), ("7up", 8, 10, 14), ("redbull", 14, 16, 21), ("nutella", 21, 23, 27), ("heinz", 27, 29, 36)]
END, LIFT, SLAM = 42, 30.5, 32
cv2.setNumThreads(1); f32 = np.float32
if __name__ == "__main__":
    work = sys.argv[1]
clip = lambda x: np.clip(x, 0., 1.) if isinstance(x, np.ndarray) else min(1., max(0., float(x)))
remap = lambda im, x, y, how=cv2.INTER_LINEAR, edge=cv2.BORDER_CONSTANT: cv2.remap(im, x.astype(f32), y.astype(f32), how, borderMode=edge)
ease = lambda x: (lambda t: t * t * t * (t * (6 * t - 15) + 10))(clip(x))
out3 = lambda x: 1 - (1 - clip(x)) ** 3
back = lambda x: (lambda t: 1 + 2.2 * (t - 1) ** 3 + 1.2 * (t - 1) ** 2)(clip(x))                 # goes a little too far, then comes back
YY, XX = np.mgrid[0:H, 0:W].astype(f32); cache = {}


def keep(k, f):
    if k not in cache:
        cache[k] = f()
    return cache[k]


def read(f, flag=1):
    im = cv2.imread(f"{work}/{f}", flag)
    if im is None:
        raise FileNotFoundError(f)
    return im


# ---------------------------------------------------------------- drawn parts
def part(n):
    def go():
        a = read(f"parts/{n}.png", -1).astype(f32); ys, xs = np.nonzero(a[..., 3]); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; a = a[y0:y1, x0:x1]; a[..., :3] *= a[..., 3:] / 255; return a, x0, y0
    return keep("p" + n, go)


def lay(n, s=1., dx=0., dy=0., c=None, turn=0.):
    """a drawn part, moved: colour (already multiplied) and opacity for the whole image"""
    a, x0, y0 = part(n); h, w = a.shape[:2]; cx, cy = c or (x0 + w / 2, y0 + h / 2); M = cv2.getRotationMatrix2D((float(cx - x0), float(cy - y0)), float(turn), float(s)); M[:, 2] += [x0 + dx, y0 + dy]
    b = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR); return b[..., :3], b[..., 3:] / 255


def put(f, n, k=1., s=1., dx=0., dy=0., turn=0.):
    if k <= .004:
        return f
    c, a = lay(n, s, dx, dy, None, turn); return f * (1 - a * k) + c * k


# ---------------------------------------------------------------- the phone
def before(n, t, T, empty=False):
    """the photo in the window of the phone, held in the hand, still when the picture is taken"""
    im = keep("b" + n, lambda: cv2.resize(read(f"{n}_before.png"), (2160, 2700)).astype(f32)); q = 1. if empty else 1 - ease(t / T); s = (1 + .05 * q) / 2; dx, dy, r = 10 * np.sin(4.1 * t + 1) * q, 8 * np.sin(5.3 * t + 2) * q, .55 * np.sin(3.6 * t + .5) * q
    M = cv2.getRotationMatrix2D((1080, 1350), r, s); M[:, 2] += [540 - 1080 + dx, 675 - 1350 + dy]; p = cv2.warpAffine(im, M, (1080, 1350), flags=cv2.INTER_AREA if s < .5 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); foc = 10 * (1 - clip(t / .2)); p = cv2.GaussianBlur(p, (0, 0), foc) if foc > .4 else p
    f = np.zeros((H, W, 3), f32); f[TOP:TOP + 1350] = p; return f


# ---------------------------------------------------------------- the campaign photo, in layers
# far, near: how much the far and the near things grow when the camera comes closer. piv: the point that stays. word: depth of the word
CAM = {"nike": dict(z=.075, x=26, piv=(540, 960)), "7up": dict(z=.085, x=-22, piv=(530, 900)), "redbull": dict(z=.05, x=0, piv=(620, 1000)), "nutella": dict(z=.08, x=26, piv=(540, 950)), "heinz": dict(z=.07, x=-18, piv=(540, 900))}


def tall(n):
    """the empty scene and its depth (0 far, 1 near), the product alone with its opacity"""
    def go():
        P = read(f"tall/{n}.png").astype(f32); D = read(f"tall/{n}_depth.png", 0).astype(f32) / 255; k = P.shape[0] / H; D = cv2.GaussianBlur(cv2.resize(D, (P.shape[1], P.shape[0])), (0, 0), 9 * k)
        c = cv2.resize(read(f"{n}_cut.png", 0), (2160, 2700)).astype(f32) / 255; a = cv2.resize(read(f"{n}_after.png"), (2160, 2700)).astype(f32); ys, xs = np.nonzero(c > .02); y0, y1, x0, x1 = max(0, ys.min() - 60), min(2700, ys.max() + 60), max(0, xs.min() - 60), min(2160, xs.max() + 60)
        m = c[y0:y1, x0:x1, None]; hard = (m[..., 0] < .9).astype(np.uint8); cv2.setNumThreads(4); q = a[y0:y1, x0:x1].copy(); i = cv2.erode(1 - hard, np.ones((3, 3))) > 0
        w = cv2.GaussianBlur(i.astype(f32), (0, 0), 5)[..., None]; q = np.where(i[..., None], q, cv2.GaussianBlur(q * i[..., None], (0, 0), 5) / np.maximum(w, 1e-3) * (w > 1e-3) + q * (w <= 1e-3)); cv2.setNumThreads(1)      # the edge takes the colour of the product, not of the old background
        base = int((TOP + (y1 - 60) / 2) * k); cx = int((x0 + x1) / 4 * k); d = float(np.median(D[max(0, base - 6):base + 6, cx - 40:cx + 40])); return dict(P=P, D=D, k=k, prod=np.dstack([q * m, m * 255]), at=(x0 / 2, TOP + y0 / 2), d=d, box=((x0 + 60) / 2, TOP + (y0 + 60) / 2, (x1 - 60) / 2, TOP + (y1 - 60) / 2))
    return keep("t" + n, go)


class Cam:
    """a camera that comes closer (q from 0 to 1) and slides a little: near things move more than far ones"""
    def __init__(s, n, q, dx=0., dy=0., pan=0.):
        c = CAM[n]; s.n, s.q, s.z, s.x, s.piv, s.dx, s.dy, s.pan = n, q, c["z"] * q, c["x"] * q, c["piv"], dx, dy, pan; s.T = tall(n)

    def grow(s, d): return 1 + s.z * (.30 + .95 * d)
    def slide(s, d): return s.x * (d - s.T["d"]) + s.dx

    def grid(s, bump=None):
        """for every point of the image: where to read in the empty scene"""
        T = s.T; k = T["k"]; X, Y = XX + s.pan, YY
        d = remap(T["D"], X * k, Y * k, cv2.INTER_LINEAR, cv2.BORDER_REPLICATE); g = s.grow(d); x = s.piv[0] + (X - s.piv[0] - s.slide(d)) / g; y = s.piv[1] + (Y - s.piv[1] - s.dy) / g
        return x, (y if bump is None else y + bump * clip((d - .25) * 2).astype(f32)), d

    def plate(s, bump=None, sway=None):
        x, y, d = s.grid(bump); x = x if sway is None else x + sway(x, y).astype(f32); k = s.T["k"]; f = remap(s.T["P"], x * k, y * k, cv2.INTER_LINEAR, cv2.BORDER_REFLECT_101); return f, x, y, d

    def rigid(s, d):
        """zoom and shift of something flat at depth d"""
        return s.grow(d), s.slide(d) - s.pan, s.dy

    def word(s, n, d=0., dy=0., k=1.):
        g, x, y = s.rigid(d); c, a = lay(n, g, x, y + dy, s.piv); return c * k, a * k

    def product(s, dx=0., dy=0., turn=0., blur=0., size=1.):
        T = s.T; g, x, y = s.rigid(T["d"]); px, py = T["at"]; bx = T["box"]; cx, cy = (bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2; N = 1 if abs(blur) < 6 else int(min(14, 2 + abs(blur) / 8)); acc = 0
        for i in range(N):
            o = blur * ((i + .5) / N - .5); R = cv2.getRotationMatrix2D((float(cx - px) * 2, float(cy - py) * 2), float(turn), float(.5 * g * size)); u, v = s.piv[0] + (cx - s.piv[0]) * g + x + dx, s.piv[1] + (cy - s.piv[1]) * g + y + dy + o; R[:, 2] += [u - (cx - px) * 2, v - (cy - py) * 2]; acc = acc + cv2.warpAffine(T["prod"], R, (W, H), flags=cv2.INTER_AREA if g * size < 1 else cv2.INTER_LINEAR)
        acc = acc / N; return acc[..., :3], acc[..., 3:] / 255


# where something may move in the picture (top, bottom: 0 to 1), how much it must change to count (from, to), softness of the edge
LIVE = {"nike": (.40, .80, 16, 46, 9)}


def living(n, f, t, x, y, rate=24.):
    """vapour, dust: where the moving picture has changed since its first image we take it, everywhere else the sharp photo stays. Gives the image and how much is taken at each point"""
    fs = keep("m" + n, lambda: sorted(glob.glob(f"{work}/move/{n}/*.png")))
    if not fs: return f, np.zeros((H, W, 1), f32)
    top, low, lo, hi, soft = LIVE[n]; zero = keep(f"z{n}", lambda: cv2.GaussianBlur(cv2.imread(fs[0]).astype(f32), (0, 0), 2))

    def get(i):
        v = cv2.imread(fs[i]).astype(f32); h, w = v.shape[:2]; d = cv2.GaussianBlur(np.abs(cv2.GaussianBlur(v, (0, 0), 2) - zero).max(2), (0, 0), soft); m = clip((d - lo) / (hi - lo)); q = (np.arange(h, dtype=f32) / h)[:, None]; m = m * m * (3 - 2 * m) * clip((q - top) / .06) * clip((low - q) / .06); return np.dstack([v, m]).astype(f32)
    q = min(max(0., t * rate), len(fs) - 1.001); i = int(q); a = q - i; v = keep(f"m{n}{i}", lambda: get(i)) * (1 - a) + keep(f"m{n}{i + 1}", lambda: get(i + 1)) * a; [cache.pop(f"m{n}{j}", None) for j in range(max(0, i - 6), i)]
    h, w = v.shape[:2]; v = remap(v, (x + .5) * w / W - .5, (y + .5) * h / H - .5, cv2.INTER_CUBIC, cv2.BORDER_REPLICATE); m = clip(v[..., 3:]); return f * (1 - m) + v[..., :3] * m, m


def vapour(t, x, y, rate=24., first=0):
    """how white the air is: the vapour of the moving picture "heinz" (white on plain red, so it is easy to take alone), read at x, y (0 to 1)"""
    fs = keep("mv", lambda: sorted(glob.glob(f"{work}/move/heinz/*.png")))
    if not fs: return np.zeros((H, W, 1), f32)

    def get(i):
        v = cv2.imread(fs[i])[..., 1].astype(f32); z = keep("zv", lambda: cv2.GaussianBlur(cv2.imread(fs[0])[..., 1].astype(f32), (0, 0), 4)); h = v.shape[0]; q = (np.arange(h, dtype=f32) / h)[:, None]; return clip((v - np.minimum(z, 40) - 14) / 200) * clip((.455 - q) / .07)
    q = min(max(0., t * rate) + first, len(fs) - 1.001); i = int(q); a = q - i; v = keep(f"mv{i}", lambda: get(i)) * (1 - a) + keep(f"mv{i + 1}", lambda: get(i + 1)) * a; [cache.pop(f"mv{j}", None) for j in range(max(0, i - 6), i)]
    h, w = v.shape; return clip(remap(v, x * w - .5, y * h - .5, cv2.INTER_CUBIC))[..., None]


# ---------------------------------------------------------------- small things that fly
def grains(n, seed, make):
    return keep(f"g{n}{seed}", lambda: make(np.random.default_rng(seed)))


def specks(f, P, V, r, col, a, lit=1., rough=None):
    """small round things with the blur of their movement. P, V: place and speed (pixels per second), r: radius, col: colour, a: opacity. rough: turn of each one, for broken pieces"""
    L = np.zeros((H, W), f32); C = np.zeros((H, W, 3), f32)
    for j, ((x, y), (vx, vy), q, c, o) in enumerate(zip(P, V, r, col, a)):
        if o <= .01 or not (-60 < x < W + 60 and -60 < y < H + 60): continue
        e = .5 / FPS; ln = np.hypot(vx, vy) * e; o = o * min(1., 1.6 * q / (q + ln / 2)); y0, y1, x0, x1 = [int(v) for v in (y - abs(vy) * e - 4 * q - 4, y + abs(vy) * e + 4 * q + 4, x - abs(vx) * e - 4 * q - 4, x + abs(vx) * e + 4 * q + 4)]; y0, x0 = max(0, y0), max(0, x0); y1, x1 = min(H, y1), min(W, x1)
        if y1 <= y0 or x1 <= x0: continue
        m = np.zeros((y1 - y0, x1 - x0), np.uint8); s = 16; 
        if rough is not None and q > 1.8:
            k = np.random.default_rng(j); t = np.linspace(0, 2 * np.pi, 8)[:-1] + rough[j]; z = q * k.uniform(.55, 1.25, 7); cv2.fillPoly(m, [np.int32(np.stack([(x - x0 + z * np.cos(t) * 1.25) * s, (y - y0 + z * np.sin(t)) * s], 1))], 255, cv2.LINE_AA, 4)
        else: cv2.line(m, (int((x - vx * e / 2 - x0) * s), int((y - vy * e / 2 - y0) * s)), (int((x + vx * e / 2 - x0) * s), int((y + vy * e / 2 - y0) * s)), 255, max(1, int(round(2 * q))), cv2.LINE_AA, 4)
        g = cv2.GaussianBlur(m, (0, 0), max(.5, q * (.32 if rough is None else .12))).astype(f32) / 255 * o
        A = L[y0:y1, x0:x1]; C[y0:y1, x0:x1] = C[y0:y1, x0:x1] * (1 - g[..., None]) + f32(c) * lit * g[..., None]; L[y0:y1, x0:x1] = A + g * (1 - A)
    return f * (1 - L[..., None]) + C


def branches():
    """the soft shadow of olive branches, larger than the image so that it can move"""
    r = np.random.default_rng(6); S = np.zeros((2400, 1600), np.uint8)
    for x, y, an, ln in ((1650, 150, 2.75, 1150), (1650, 640, 2.95, 900), (1200, -60, 2.2, 820), (1650, 1150, 2.8, 560)):
        for k in range(26):
            q = k / 26; px, py, a = x + np.cos(an + .35 * q) * ln * q, y + np.sin(an + .35 * q) * ln * q, an + .35 * q + (1 if k % 2 else -1) * r.uniform(.45, .95); l, w = r.uniform(95, 165) * (1 - .4 * q), r.uniform(15, 24) * (1 - .3 * q); t = np.linspace(0, np.pi, 14); e = np.concatenate([np.stack([l * t / np.pi, w * np.sin(t)], 1), np.stack([l * t[::-1] / np.pi, -w * np.sin(t)], 1)]); R = np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]]); cv2.fillPoly(S, [np.int32((e @ R + [px, py]) * 16)], 255, cv2.LINE_AA, 4)
            z = (k + 1) / 26; cv2.line(S, (int(px), int(py)), (int(x + np.cos(an + .35 * z) * ln * z), int(y + np.sin(an + .35 * z) * ln * z)), 255, 7, cv2.LINE_AA)
    return cv2.GaussianBlur(S, (0, 0), 8).astype(f32) / 255


def shine(prod, box, u, amp=.5, width=70, lean=.12):
    """a band of light that slides over the product"""
    x0, y0, x1, y1 = box; c = x0 - 160 + (x1 - x0 + 320) * u; g = np.exp(-((XX - c - (YY - y0) * lean) / width) ** 2)[..., None]; return prod * (1 + amp * g) + g * amp * 16 * (prod.max(2, keepdims=True) > 1)


over = lambda f, ca: f * (1 - ca[1]) + ca[0]


def paint(f, ca, front=None, wall=False):
    """a big word behind the product. front: what floats in front of it (vapour, dust). wall: painted on the wall"""
    c, a = ca
    if front is not None:
        a = a * (1 - front); c = c * (1 - front)
    return f * (1 - a) + f * c / 255 * 1.04 if wall else f * (1 - a) + c


def nike(u, q, last):
    c = Cam("nike", q); f, x, y, d = c.plate(); f, m = living("nike", f, u + .12, x, y); V = f
    f = paint(f, c.word("w_nike1", 0, 130 * (1 - out3((u + .80) / .5)), clip((u + .80) / .10))); f = paint(f, c.word("w_nike2", .05, 130 * (1 - out3((u + .72) / .5)), clip((u + .72) / .10)))
    up = out3((u - .18) / 1.5); dip = np.sin(np.pi * clip((u - .02) / .3)) * 12; p, a = c.product(6 * up, dip - 42 * up + 5 * np.sin(2.4 * u) * up, -3.2 * up + .5 * np.sin(1.9 * u) * up); p = shine(p, c.T["box"], ease((u - .5) / 1.3), .42, 60); f = f * (1 - a) + p; k = m * a * .5 * clip((YY - 1010) / 130)[..., None]; f = f * (1 - k) + V * k      # some dust passes in front of the sole

    def make(g):                                                                                  # dry earth thrown up by the sole
        k = 90; an = g.uniform(-2.75, -.4, k); sp = g.uniform(160, 760, k); return dict(p=np.stack([g.uniform(250, 860, k), g.uniform(1150, 1235, k)], 1), v=np.stack([np.cos(an) * sp, np.sin(an) * sp * .9], 1), r=g.uniform(1.0, 2.6, k) ** 1.9, c=f32([[30, 44, 70]]) * g.uniform(.5, 1.2, (k, 1)), t=g.uniform(0, .10, k))
    G = grains("nike", 5, make); s = clip(u - G["t"] - .06) * .85 * (u > 0); s = np.maximum(0, (u - G["t"] - .06) * .62)[:, None]; g = f32([[0, 760]]); P = G["p"] + G["v"] * s + .5 * g * s * s; V = (G["v"] + g * s) * .62; return specks(f, P, V, G["r"], G["c"], (s[:, 0] > 0) * clip((1330 + 60 * G["r"] / 6 - P[:, 1]) / 30), 1., np.arange(90) + s[:, 0] * 5)


def up7(u, q, last):
    c = Cam("7up", q); f, x, y, d = c.plate(sway=lambda x, y: 9 * np.sin(y / 95 + 2.1 * u + np.sin(x / 160)) * clip((1010 - y) / 160) * clip(u + .3)); m = vapour(u + .3, .5 + (x / W - .5) * .72, y / H * .72, 15., 22) * .30 * clip((u + .3) / .5); f = f * (1 - m) + f32([222, 240, 226]) * m
    f = paint(f, c.word("w_7up", .1, 120 * (1 - out3((u + .24) / .5)), clip((u + .24) / .12)), m * .8); p, a = c.product()

    def make(g):                                                                                  # water that runs down the cold metal
        k = 9; return dict(x=g.uniform(.10, .92, k), y=g.uniform(.12, .55, k), t=g.uniform(-.2, 1.1, k), v=g.uniform(150, 330, k), r=g.uniform(4.5, 7.5, k))
    x0, y0, x1, y1 = c.T["box"]; G = grains("7up", 11, make)
    for i in range(len(G["x"])):
        w = u - G["t"][i]
        if w <= 0: continue
        px = x0 + (x1 - x0) * G["x"][i]; py = y0 + (y1 - y0) * G["y"][i] + G["v"][i] * (w - .10 * np.sin(7 * w + i)); g, sx, sy = c.rigid(c.T["d"]); px = c.piv[0] + (px - c.piv[0]) * g + sx + 3 * np.sin(py / 40 + i); py = c.piv[1] + (py - c.piv[1]) * g + sy; r = G["r"][i]
        yy, xx = slice(int(max(0, py - 260)), int(min(H, py + 3 * r))), slice(int(px - 4 * r), int(px + 4 * r)); X, Y = XX[yy, xx] - px, YY[yy, xx] - py; drop = np.exp(-((X / r) ** 2 + (np.where(Y < 0, Y * .55, Y) / r) ** 2) ** 2); tail = np.exp(-(X / (r * .55)) ** 2) * clip(1 + Y / 240) ** 2 * (Y < 0); s = p[yy, xx]; k = a[yy, xx, 0]
        s = s * (1 + (.10 * tail - .38 * drop * clip(-Y / r + .3))[..., None]) + ((95 * drop * clip(Y / r + .2) + 150 * np.exp(-(((X + r * .3) / (r * .28)) ** 2 + ((Y + r * .35) / (r * .3)) ** 2)) + 12 * tail) * k)[..., None]; p[yy, xx] = s
    p = shine(p, c.T["box"], ease((u - .25) / 1.2), .34, 46, .04); f = f * (1 - a) + p
    return put(f, "f_7up", out3((u - .28) / .25), 1, 40 * (1 - out3((u - .28) / .4)))


def wing(open_, side, root, size):
    """the shadow of a wing: long feathers that turn around the shoulder. open_: 0 closed, 1 open"""
    pts = []
    for i in range(9):                                                                             # the long feathers, from the tip of the wing to the body
        k = i / 8; an = np.deg2rad((-76 + 92 * k) * open_ + (80 + 12 * k) * (1 - open_)); ln = size * (1 - .56 * k ** 1.1) * (.62 + .38 * open_); w = size * (.052 + .022 * k); u = np.array([np.cos(an), np.sin(an)]); n = np.array([-u[1], u[0]]); o = np.array(root) * 1. + np.array([side * size * .02 * (8 - i) * open_, size * .035 * i])
        L = [o + (u * ln * a + n * w * b) * [side, 1] for a, b in ((0, -.7), (.35, -1.0), (.75, -.95), (.93, -.6), (1, 0), (.95, .55), (.75, .9), (.35, .9), (0, .7))]; pts.append(np.array(L))
    arm = [np.array(root) + np.array([side * size * a * np.cos(np.deg2rad(-66 * open_ + 80 * (1 - open_)) if a else 0), size * a * np.sin(np.deg2rad(-66 * open_ + 80 * (1 - open_)))]) for a in (0, .30, .46)]; return pts, arm


def redbull(u, q, last):
    pan = 330 * ease((u - .10) / 1.2); c = Cam("redbull", q, pan=pan); f, x, y, d = c.plate(); o = back((u - .42) / .62) * (1 - .20 * np.sin(np.pi * clip((u - 1.16) / .42))) if u > .42 else 0.
    f = paint(f, c.word("w_redbull", 0, 0, clip((u + .22) / .2)), None, True)
    if o > .01:                                                                                      # the shadow of the can opens its wings (in the coordinates of the wall)
        S = np.zeros((H, 1536), np.uint8); X0, Y0, X1 = 785, 905, 1070
        for side, rx in ((-1, X0 + 45), (1, X1 - 30)):
            F, arm = wing(o, side, (rx, Y0), 560)
            for p in F: cv2.fillPoly(S, [np.int32(p * 16)], 255, cv2.LINE_AA, 4)
            cv2.polylines(S, [np.int32(np.array(arm) * 16)], False, 255, 84, cv2.LINE_AA, 4)
        S = cv2.GaussianBlur(S, (0, 0), 3.2).astype(f32) / 255; s = remap(S, x, y); k = c.T["k"]; lum = keep("lum", lambda: cv2.GaussianBlur(cv2.cvtColor(np.uint8(np.clip(c.T["P"], 0, 255)), cv2.COLOR_BGR2GRAY).astype(f32), (0, 0), 2.6 * k))
        now = np.clip(remap(lum, x * k, y * k) / keep("sun", lambda: float(np.median(lum[int(330 * k):int(560 * k), int(300 * k):int(1000 * k)]))), .30, 1.); s = s * clip((1262 - y) / 12) * clip(o * 6)
        f = f * (1 - s[..., None] * (1 - np.minimum(1, f32([.345, .315, .300]) / now[..., None])))       # what is already in the shadow does not get darker
    p, a = c.product(); p = shine(p, tuple(v - pan if i % 2 == 0 else v for i, v in enumerate(c.T["box"])), ease((u - .1) / 1.4), .40, 42, 0); return f * (1 - a) + p


def nutella(u, q, last):
    c = Cam("nutella", q); f, x, y, d = c.plate(); f = paint(f, c.word("w_nutella", 0, 110 * (1 - out3((u + .24) / .5)), clip((u + .24) / .12)), None, True)
    p, a = c.product(); p = shine(p, c.T["box"], ease((u - .15) / 1.5), .36, 80, .10); f = f * (1 - a) + p
    lv = keep("lv", branches); g = remap(lv, x + 210 + 20 * np.sin(1.5 * u + y / 900), y + 200 + 12 * np.sin(2.1 * u + x / 700)); f = f * (1 - .30 * (g * clip(1.25 - 1.1 * d))[..., None] * f32([.80, .95, 1.0]))                  # the shadow of a branch in front of the window
    s = ease((u + .30) / .95); w = clip(s * 2.6 - (x + .55 * y) / 1500)[..., None]; w = w * w * (3 - 2 * w); dim = (np.maximum(f, 0) / 255) ** 1.12 * 255 * f32([.60, .47, .40]); f = dim * (1 - w) + f * w * f32([.97, 1.0, 1.035])                                                    # the sun comes in from the window

    def make(g):
        k = 60; return dict(p=np.stack([g.uniform(0, W, k), g.uniform(250, 1300, k)], 1), v=np.stack([g.uniform(4, 26, k), g.uniform(-22, 8, k)], 1), r=g.uniform(.9, 2.6, k), f=g.uniform(0, 6, k))
    G = grains("nutella", 3, make); P = G["p"] + G["v"] * (u + 1); f = specks(f, P, G["v"], G["r"], np.tile(f32([[190, 232, 255]]), (60, 1)), .55 * clip(np.sin(1.6 * u + G["f"])) * s); return put(f, "f_nutella", out3((u - .34) / .16), 1.25 - .25 * out3((u - .34) / .35), 0, 0, 5 * (1 - out3((u - .34) / .35)))


def heinz(u, q, last):
    b = u / BEAT + 29; hit = (b - SLAM) * BEAT; go = (b - LIFT) * BEAT; k = np.exp(-7 * max(0, hit)) if hit >= 0 else 0.; sh = 17 * k * np.sin(52 * hit) if hit >= 0 else 0.
    c = Cam("heinz", q, 5 * k * np.sin(41 * max(hit, 0)), sh); f, x, y, d = c.plate(20 * np.sin(np.pi * clip(hit / .22)) if hit > 0 else None); m = vapour(u + .1, x / W, y / H, 20.) * .34; f = f * (1 - m) + f32([232, 226, 246]) * m
    if hit >= -.02: f = paint(f, c.word("w_heinz", 0, 0, clip((hit + .02) / .04)) if hit > .16 else (lambda s: (lambda l: (l[0], l[1]))(lay("w_heinz", c.grow(0) * s, c.slide(0), c.dy, (540, 520))))(1 + .16 * (1 - out3((hit + .02) / .2))))
    fall = lambda h: -1500 * clip(-h / .15) ** 1.0                                                # comes down in 0.15 s
    rise = lambda g: -1500 * clip(g / .30) ** 2.4 + 16 * np.sin(np.pi * clip((g + .14) / .14))        # goes down a little, then up
    if b < SLAM - .4: dy, vy = rise(go), (rise(go + .5 / FPS) - rise(go - .5 / FPS))
    else: dy, vy = fall(hit) + 10 * k * np.sin(30 * max(0, hit)), fall(hit + .25 / FPS) - fall(hit - .25 / FPS)
    if dy > -1450:
        p, a = c.product(0, dy, .9 * k * np.sin(24 * max(0, hit)), vy); f = f * (1 - a) + (shine(p, c.T["box"], ease((hit - .1) / 1.1), .40, 60) if hit > 0 else p)

    def salt(g):                                                                                    # thrown up when the bottle lands
        n = 420; an = g.uniform(-3.05, -.09, n); sp = g.uniform(260, 1500, n) * g.uniform(.5, 1, n); return dict(p=np.stack([540 + g.normal(0, 95, n), 1205 + g.normal(0, 30, n)], 1), v=np.stack([np.cos(an) * sp * .8, np.sin(an) * sp], 1), r=g.uniform(1.0, 2.2, n) ** 1.9, c=f32([[236, 243, 250]]) * g.uniform(.8, 1.03, (n, 1)))

    def rain(g):                                                                                    # salt that falls all the time
        n = 70; return dict(x=g.uniform(60, 1020, n), y=g.uniform(-2400, 1300, n), v=g.uniform(520, 760, n), r=g.uniform(.8, 1.5, n) ** 2, e=g.uniform(1080, 1560, n))
    if hit > 0:
        G = grains("heinz", 2, salt); s = hit * .8; g = f32([[0, 1500]]); P = G["p"] + G["v"] * s + .5 * g * s * s; f = specks(f, P, (G["v"] + g * s) * .8, G["r"], G["c"], clip((1720 - P[:, 1]) / 60) * clip(1.9 - hit))
    G = grains("heinz", 8, rain); Y = G["y"] + G["v"] * u; f = specks(f, np.stack([G["x"], Y], 1), np.stack([0 * Y, G["v"]], 1), G["r"], np.tile(f32([[232, 240, 248]]), (70, 1)), .62 * clip((G["e"] - Y) / 20))
    l = (b - LIFT + .25) * BEAT; e = clip(1 - (hit + .16) / .06); return put(f, "f_heinz1", clip(l / .05) * e, back(l / .22) * .4 + .6, 0, 0, -2.5 * (1 - out3(l / .3)) - 2) if l > 0 and e > 0 else f


DRAW = {"nike": nike, "7up": up7, "redbull": redbull, "nutella": nutella, "heinz": heinz}


def finish(f):
    """darker where Instagram writes, softer corners"""
    y = YY / H; v = keep("v", lambda: (1 - .30 * clip((.12 - y) / .12) - .46 * clip((y - .77) / .23) - .13 * clip((np.hypot((XX - 540) / 760, (YY - 960) / 1200) - .62) / .6))[..., None].astype(f32)); return f * v


def line_at(n, b, t0, tw):
    """place of the line between the two pictures (pixels from the left): from right to left"""
    x = b - tw
    if n == "nike":                                                                                  # first shot: it comes, goes back, then passes
        K = [(-1.75, 1140), (-1.0, 660), (-.45, 800), (.35, -60)]
        for (a, p), (c, r) in zip(K, K[1:]):
            if x < c: return p + (r - p) * (ease((x - a) / (c - a)) if x > a else 0.)
        return -60.
    return 1140 - 1200 * ease((x + .42) / .84)


def shot(n, a, w, e, t):
    b = t / BEAT; u = (b - w) * BEAT; L = line_at(n, b, a, w); hold = (w - a) * BEAT - (.85 if n == "nike" else .22); A = B = None
    if L > 0:
        s = t - a * BEAT; B = put(before(n, s, hold), "phone")
        if n == "nike": B = put(B, "hook", 1, 1 + .07 * (1 - out3((s + .10) / .35)))
        if n == "redbull": B = put(B, "f_redbull", out3((s - .10) / .12), .9 + .1 * out3((s - .10) / .25))
        fl = clip(1 - abs(s - hold) / .06); B = B * (1 - fl * .8) + 255 * fl * .8
    if L < W:
        q = ease(max(0., u - .1) / ((e - w) * BEAT + .55)) * 1.25 if n != "redbull" else ease(max(0., u) / ((e - w) * BEAT + .3)); A = put(finish(DRAW[n](u, q, (e - w) * BEAT)), "sig", 1)
    if B is None: f = A
    elif A is None: f = B
    else:
        m = clip(L - XX[:1] + .5)[..., None]; f = B * m + A * (1 - m); g = np.exp(-((XX[:1] - L) / 26) ** 2)[..., None]; f = f * (1 - .30 * g); l = clip(3.2 - np.abs(XX[:1] - L))[..., None]; f = f * (1 - l) + 255 * l
    if L < W and B is not None:
        if L > -50: f = put(f, "handle", 1, 1, L - 540)
        f = put(f, "avant", 1, 1, L - 540 - 150)
        f = put(f, "apres", 1, 1, L - 540 + 158)
    elif B is not None: f = put(f, "avant", out3((t - a * BEAT - .02) / .12), 1)
    else: f = put(f, "apres", out3(u / .15) * clip((1.25 - u) / .2), .8 + .2 * back(u / .28))
    return f


def last(t):
    """the phone again, over an empty table: your product goes here. It leads back to the first image"""
    d = (END - SHOTS[-1][3]) * BEAT; f = before("table", t, d, True); k = ease((t - .30) / .35); y = f[TOP:TOP + 1350]; y *= 1 - .35 * k; f = put(f, "phone")
    if t < .62: f = put(f, "focus", (1 if t > .28 or int(t / .07) % 2 == 0 else .3) * clip((.62 - t) / .12), 1.12 - .12 * out3(t / .22))
    f = put(f, "end1", out3((t - .36) / .14), 1 + .16 * (1 - out3((t - .36) / .3))); f = put(f, "end2", out3((t - .36 - BEAT / 2) / .14), 1 + .22 * (1 - out3((t - .36 - BEAT / 2) / .3)))
    r = t - 2 * BEAT; f = put(f, "end3", clip(r / .06), .7 + .3 * back(r / .3) + .018 * np.sin(9 * max(0, r - .5)) * (r > .5)); f = put(f, "logo", out3((t - 2.5 * BEAT) / .25), 1, 0, -26 * (1 - out3((t - 2.5 * BEAT) / .35))); fl = clip(1 - abs(t - d + .07) / .07); return f * (1 - fl * .85) + 255 * fl * .85


def frame(t):
    b = t / BEAT + 1e-6
    for n, a, w, e in SHOTS:
        if b < e: return shot(n, a, w, e, t)
    return last(t - SHOTS[-1][3] * BEAT)


def final(i):
    f = frame(i / FPS); r = np.random.default_rng(i); g = r.standard_normal((H // 2, W // 2)).astype(f32); f = f + cv2.resize(cv2.GaussianBlur(g, (0, 0), .7), (W, H), interpolation=cv2.INTER_LINEAR)[..., None] * 3.0; return np.clip(f + .5, 0, 255).astype(np.uint8)


if __name__ == "__main__":
    wav, out = sys.argv[2:4]; arg = sys.argv[4] if len(sys.argv) > 4 else ""; total = round(END * BEAT * FPS)
    if arg and "-" not in arg:
        for t in map(float, arg.split(",")): cv2.imwrite(f"{out[:-4]}_{t:05.2f}.jpg", final(round(t * FPS)), [1, 92])
        sys.exit()
    if arg:                                                                                          # one part, without sound
        a, z = map(int, arg.split("-")); p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-threads", "1", "-preset", "ultrafast", "-qp", "8", out], stdin=subprocess.PIPE); [p.stdin.write(final(i).tobytes()) for i in range(a, min(z, total))]; p.stdin.close(); sys.exit(p.wait())
    N = 4; cut = [round(total * i / N) for i in range(N + 1)]; tmp = [f"{out[:-4]}_part{i}.mkv" for i in range(N)]; ps = [subprocess.Popen([sys.executable, __file__, work, wav, tmp[i], f"{cut[i]}-{cut[i + 1]}"]) for i in range(N)]
    if any([p.wait() for p in ps]): sys.exit("a part failed")
    open(out + ".txt", "w").write("".join(f"file '{os.path.abspath(f)}'\n" for f in tmp))
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", out + ".txt", "-i", wav, "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-maxrate", "16M", "-bufsize", "24M", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", out]); [os.remove(f) for f in tmp + [out + ".txt"]]; sys.exit(r.returncode)
