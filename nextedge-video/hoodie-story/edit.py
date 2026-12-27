#!/usr/bin/env python3
"""NEXT EDGE, "7atta ena": she buys a hoodie, he sees it, he goes in and comes out with the same one. Then the shop goes dark and the logo rises.

usage: edit.py FOOTAGE_DIR WORK_DIR out.mp4 [--encode]        FOOTAGE_DIR: IMG_0264/0266/0268/0270.mov, music.mp3
WORK_DIR holds the hoodie masks of mask.py (h266.npz, h270.npz) and the logo of logo3d.py (logo/0000.png ...).
--encode: only make the sound and the file again. ONLY=8-9.3 or ONLY=2,5.5,8 in front: only the frames of these seconds.
The footage and the music are the client's: never commit them.
"""
import json
import os
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache

import cv2
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont
from scipy.interpolate import PchipInterpolator
from scipy.signal import butter, fftconvolve, sosfilt

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS, SR = 1080, 1920, 30, 48000
FONTS = "/usr/share/fonts/opentype/inter/"
INK, BONE = (14, 14, 14), (242, 242, 238)
BEAT, DROP = 60 / 129.2, 9.31
B = lambda n: DROP + n * BEAT                                           # n beats after the drop (before it when negative)
LEN = B(31)
clamp = lambda x, a=0., b=1.: float(min(b, max(a, x)))
inout = lambda x: (lambda u: u * u * u * (u * (6 * u - 15) + 10))(clamp(x))          # starts and lands softly
land = lambda x: 1 - (1 - clamp(x)) ** 4                                             # quick, with a long soft landing

# name: from, to, clip, {reel time: time in the clip}, {reel time: camera (centre x, centre y, zoom)}. Curves pass through these points without a jerk.
SHOTS = {
    "out": (0.0, B(-17), 264, {0: .30, B(-17): 1.72}, {0: (.5, .5, 1.0), B(-17): (.5, .44, 1.12)}),
    "walk": (B(-17), B(-15), 264, {B(-17): 1.76, B(-15): 2.76}, {B(-17): (.52, .47, 1.66), B(-16): (.485, .465, 1.72), B(-15): (.37, .45, 1.74)}),
    "meet": (B(-15), B(-12), 266, {B(-15): 4.42, B(-12): 6.12}, {B(-15): (.5, .5, 1.1), B(-12): (.46, .46, 1.22)}),
    "see": (B(-12), B(-8), 266, {B(-12): 6.62, B(-10): 7.58, B(-8): 8.5}, {B(-12): (.46, .41, 1.42), B(-10.4): (.48, .39, 1.56), B(-9.2): (.52, .37, 1.86), B(-8): (.53, .37, 1.93)}),
    "laugh": (B(-8), B(-4), 266, {B(-8): 9.2, B(-6): 10.3, B(-4): 11.3}, {B(-8): (.46, .42, 1.3), B(-7): (.44, .405, 1.36), B(-5.8): (.50, .39, 1.5), B(-4): (.64, .41, 1.36)}),
    "go": (B(-4), DROP, 268, {B(-4): .35, B(-2.3): 1.2, B(-1): 3.05, DROP: 4.95}, {B(-4): (.48, .5, 1.02), B(-2): (.5, .47, 1.12), DROP: (.675, .50, 1.55)}),
    "back": (DROP, B(12), 270, {DROP: 2.05, B(3): 3.25, B(4): 4.95, B(7): 6.25, B(9): 7.05, B(12): 7.9},
             {DROP: (.675, .50, 1.55), B(2.6): (.66, .50, 1.42), B(4.8): (.5, .5, 1.045), B(6): (.505, .5, 1.055), B(8): (.58, .53, 1.3), B(12): (.60, .54, 1.5)}),
    "split": (B(12), B(16), 0, {}, {}),
    "night": (B(16), B(22), 270, {B(15): 9.95, B(23): 11.15}, {B(15): (.5, .5, 1.24), B(16.5): (.499, .5, 1.17), B(17.4): (.488, .5, 1.105), B(18.7): (.457, .5, 1.025), B(20.5): (.463, .5, .95), B(23): (.467, .5, .925)}),
    "logo": (B(22), LEN + .1, 0, {}, {}),
}
NAMES = list(SHOTS)
MIX = {"meet": ("whip", 1, .30), "see": ("zoom", 1, .26), "laugh": ("zoom", -1, .26), "go": ("whip", -1, .30), "walk": ("zoom", 1, .26), "logo": ("fade", 1, .5)}      # how a shot arrives: kind, direction, seconds
GLOW = [(B(7), B(9), "back", "h270"), (B(-10), B(-8), "see", "h266")]         # the hoodie keeps its colour, everything else goes grey
WORDS = [(-.6, B(-15.35), "CHRET|HOODIE JDID.", 1400), (B(-11.9), B(-8.1), "MNIN|JEBTOU?!", 1400), (B(-7.8), B(-4.2), "MEN|NEXT EDGE.", 1400), (B(.8), B(4.6), "7ATTA|ENA.", 1400), (B(12.3), B(15.9), "NAFS|EL HOODIE.", 1400)]
GRADE = {264: (1.03, 1.0, 1.0), 266: (.96, 1.0, 1.02), 268: (.97, 1.0, 1.02), 270: (1.055, 1.115, 1.11)}          # blue, green, red: 270 made equal to 268, so only the man changes at the drop
Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - .20 * np.clip(np.hypot((X / W - .5) * 1.15, (Y / H - .5)) / .72, 0, 1) ** 3)[..., None]
foot = work = None


@lru_cache(None)
def curve(name, k):
    q = SHOTS[name][k]; ks = sorted(q); v = np.array([q[a] for a in ks], float); return PchipInterpolator(ks, v, extrapolate=True)


@lru_cache(24)
def raw(n, i):
    d = f"{work}/src/{n}"; return cv2.imread(f"{d}/{min(max(1, i + 1), len(os.listdir(d))):04d}.jpg")


@lru_cache(None)
def steady_of(n):
    return json.load(open(f"{work}/steady_{n}.json"))


@lru_cache(None)
def hood(h):
    return dict(np.load(f"{work}/{h}.npz"))


def steady(a):
    """how to move each frame of clip n so the shop front stays still, the same for 268 and 270: the shop then does not jump when he comes back out"""
    foot, work, n, t0, t1 = a; out = f"{work}/steady_{n}.json"
    if os.path.exists(out):
        return
    small = lambda f: cv2.cvtColor(cv2.resize(f, (540, 960), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY); src = lambda n, i: cv2.imread(f"{work}/src/{n}/{i + 1:04d}.jpg")
    orb = cv2.ORB_create(4000, fastThreshold=8); area = np.zeros((960, 540), np.uint8); area[190:720] = 255; ka, da = orb.detectAndCompute(small(src(270, 20)), area); M = {}; area[190:800] = 255
    for i in range(max(0, round(t0 * FPS) - 2), min(len(os.listdir(f"{work}/src/{n}")), round(t1 * FPS) + 3)):
        k, d = orb.detectAndCompute(small(src(n, i)), area); m = sorted(cv2.BFMatcher(cv2.NORM_HAMMING, True).match(d, da), key=lambda x: x.distance)[:700]
        A, _ = cv2.estimateAffinePartial2D(np.float32([k[x.queryIdx].pt for x in m]), np.float32([ka[x.trainIdx].pt for x in m]), ransacReprojThreshold=2.0); M[i] = [A[0, 0], A[0, 1], A[0, 2] / 540, A[1, 0], A[1, 1], A[1, 2] / 960]
    ks = sorted(M); V = np.array([M[k] for k in ks]); G = np.exp(-.5 * (np.arange(-6, 7) / 2.) ** 2); G /= G.sum(); V = np.stack([np.convolve(np.pad(V[:, j], 6, "edge"), G, "valid") for j in range(6)], 1)
    json.dump({str(k): x.tolist() for k, x in zip(ks, V)}, open(out, "w"))


def matrix(cam, size, n, i, box=(W, H), hold=1.):
    """from the pixels of the clip to the pixels of the reel"""
    w, h = size; cx, cy, z = cam; S = np.eye(3)
    if n in (268, 270):
        st = steady_of(n); a, b, tx, c, d, ty = st[str(min(max(i, min(map(int, st))), max(map(int, st))))]; S = S * (1 - hold) + hold * np.array([[a, b, tx * w], [c, d, ty * h], [0, 0, 1]])
    s = box[1] / h * z; hx, hy = box[0] / 2 / s / w, box[1] / 2 / s / h; cx, cy = (cx, cy) if n in (0, 270) and z < 1.25 and box[0] == W else (clamp(cx, hx, 1 - hx), clamp(cy, hy, 1 - hy))
    return np.array([[s, 0, box[0] / 2 - cx * w * s], [0, s, box[1] / 2 - cy * h * s], [0, 0, 1]]) @ S


def take(n, src, speed, cam, box=(W, H), hold=1.):
    """the picture of clip n at time src: frames made in between when slow, a real blur when fast"""
    f = max(0., src * FPS)

    def warp(i):
        M = matrix(cam, raw(n, i).shape[1::-1], n, i, box, hold)[:2]; go = lambda edge: cv2.warpAffine(raw(n, i), M, box, flags=cv2.INTER_AREA if cam[2] < 1.05 and n != 270 else cv2.INTER_CUBIC, borderMode=edge); x = go(cv2.BORDER_REFLECT)
        if cam[2] < 1.1 and n == 270:                                                                     # wider than the clip: the wall of the sign goes on plain, without a mirrored letter
            y = min(box[1], max(0, int(M[1, 1] * .335 * raw(n, i).shape[0] + M[1, 2]))); x[:y] = go(cv2.BORDER_REPLICATE)[:y]
        return x
    if abs(speed - 1) < .025 or speed <= 0:
        return warp(round(f)).astype(np.float32)
    gx, gy = np.meshgrid(np.arange(box[0], dtype=np.float32), np.arange(box[1], dtype=np.float32)); done = {}
    q = lambda x: cv2.cvtColor(cv2.resize(x, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY); D = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); g = lambda x: cv2.resize(x, box) * 2
    mv = lambda im, F, k: cv2.remap(im, gx + F[..., 0] * k, gy + F[..., 1] * k, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)

    def between(p):
        i, u = int(p), p - int(p)
        if u < .06 or u > .94:
            return warp(i + (u > .5)).astype(np.float32)
        if i not in done:
            a, b = warp(i), warp(i + 1); done[i] = a, b, g(D.calc(q(a), q(b), None)), g(D.calc(q(b), q(a), None))
        a, b, fa, fb = done[i]; return mv(a, fa, -u) * (1 - u) + mv(b, fb, -(1 - u)) * u
    return between(f) if speed <= 1.5 else np.mean([between(max(0., p)) for p in np.linspace(f - speed * .22, f + speed * .22, 13).tolist()], 0)


def grade(x, n, sharp=.35):
    x = x * np.float32(GRADE.get(n, (1, 1, 1))) / 255.; l = x @ np.float32([.11, .59, .30])
    x = l[..., None] + (x - l[..., None]) * 1.10; x = np.clip(x, 0, 1); x = x * (1 - .16) + .16 * (x * x * (3 - 2 * x)) + .012 * (1 - x) ** 6            # a little contrast, blacks not crushed
    return x + sharp * (x - cv2.GaussianBlur(x, (0, 0), 1.6)) if sharp else x


def film(x, k, bloom=.16, grain=.011):
    """light that spills a little around bright things, and a fine grain"""
    s = cv2.resize(np.clip(x, 0, 1), (W // 4, H // 4), interpolation=cv2.INTER_AREA); s = np.clip(s - .62, 0, 1) * 2.2; s = cv2.GaussianBlur(s, (0, 0), 9) * .6 + cv2.GaussianBlur(s, (0, 0), 28) * .7
    x = 1 - (1 - np.clip(x, 0, 1)) * (1 - np.clip(bloom * cv2.resize(s, (W, H)), 0, 1)); r = np.random.default_rng(k).standard_normal((H // 2, W // 2)).astype(np.float32)
    return x + grain * (cv2.resize(r, (W, H), interpolation=cv2.INTER_CUBIC) * (1 - .6 * x.mean(2)))[..., None]


# ---------------------------------------------------------------- words
@lru_cache(None)
def word(s, size, color, track=0, face="InterDisplay-Black"):
    f = ImageFont.truetype(FONTS + face + ".otf", size); w = sum(f.getlength(c) + track for c in s) - track if track else f.getlength(s); L = Image.new("RGBA", (round(w) + 40, round(size * 1.3)), color + (0,)); d = ImageDraw.Draw(L)
    if track:
        x = 20
        for c in s:
            d.text((x, L.height / 2), c, font=f, fill=color + (255,), anchor="lm"); x += f.getlength(c) + track
    else:
        d.text((L.width / 2, L.height / 2), s, font=f, fill=color + (255,), anchor="mm")
    return np.asarray(L).astype(np.float32) / 255.


def put(x, A, cx, cy, o=1., clip=None, dy=(0,), scale=1.):
    """a word on the picture, at any position between pixels; dy = several places at once, for the blur of the movement; clip = only seen between these heights and sides"""
    h, w = A.shape[:2]; a = np.zeros((H, W), np.float32)
    for d in dy:
        a += cv2.warpAffine(A[..., 3], np.float32([[scale, 0, cx - w * scale / 2], [0, scale, cy + d - h * scale / 2]]), (W, H), flags=cv2.INTER_LINEAR)
    a = a / len(dy) * o
    if clip:
        m = np.zeros_like(a); x0, x1, y0, y1 = (round(v) for v in clip); m[max(0, y0):max(0, y1), max(0, x0):max(0, x1)] = 1; a = a * m
    r = np.flatnonzero(a.any(1))
    if len(r):
        s = slice(r[0], r[-1] + 1); al = a[s][..., None]; x[s] = x[s] * (1 - al) + A[0, 0, 2::-1] * al


def label(x, words, t, end, y):
    """first word slides up out of a line; then the black tag opens and its word slides up inside. They leave the same way."""
    a, b = words.split("|"); A, C = word(a, 118, BONE), word(b, 132, BONE); g = lambda t0, d: land((t - t0) / d); leave = inout(1 - end / .24); y1, y2 = y - 128, y + 50
    slide = lambda t0, dist: [((1 - land((t - t0 + e) / .5)) - inout(1 - (end - e) / .24)) * dist for e in np.linspace(-.5 / FPS, .5 / FPS, 5)]
    if t > 0:
        sh = word(a, 118, (0, 0, 0)); S = np.zeros((A.shape[0] + 80, A.shape[1] + 80, 4), np.float32); S[40:-40, 40:-40, 3] = sh[..., 3]; S[..., 3] = np.clip(cv2.GaussianBlur(S[..., 3], (0, 0), 15) * 1.5, 0, 1)
        put(x, S, W / 2, y1 + 4, g(0, .5) * (1 - leave)); put(x, A, W / 2, y1, 1, (0, W, y1 - 66, y1 + 62), slide(0, 130))
    t0 = BEAT * .5
    if t > t0:
        w = (C.shape[1] - 40) / 2 + 34; o = g(t0, .5) * (1 - leave); h = 80; c = W / 2; l, r = c - w * o, c + w * o
        if r - l > 90:
            for q, col in ((0, INK), (8, BONE), (12, INK)):
                m = np.clip(np.minimum(np.minimum(X[y2 - h:y2 + h] - l - q, r - q - X[y2 - h:y2 + h]), h - q - np.abs(Y[y2 - h:y2 + h] - y2)) + .5, 0, 1)[..., None]; x[y2 - h:y2 + h] = x[y2 - h:y2 + h] * (1 - m) + np.float32(col[::-1]) / 255. * m
            put(x, C, c, y2, 1, (l + 14, r - 14, y2 - h + 13, y2 + h - 13), slide(t0 + .08, 150))


# ---------------------------------------------------------------- the shots
def highlight(x, name, s, c, t):
    for g0, g1, gn, h in GLOW:
        if gn == name and g0 - .02 <= t < g1 + .02:
            n = SHOTS[name][2]; H_ = hood(h); ks = sorted(map(int, H_)); f = clamp(s * FPS, ks[0], ks[-1]); m = 0
            for i, u in ((int(f), 1 - f % 1), (min(int(f) + 1, ks[-1]), f % 1)):                                    # the outline moves between the frames too
                q = H_[str(i)]; cs, _ = cv2.findContours(q, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); q = cv2.drawContours(np.zeros_like(q), cs, -1, 255, -1)
                m = m + u * cv2.warpAffine(q, matrix(c, q.shape[1::-1], n, i)[:2], (W, H), flags=cv2.INTER_CUBIC).astype(np.float32) / 255.
            m = np.clip((cv2.GaussianBlur(m, (0, 0), 3.2) - .5) * 2.2 + .5, 0, 1); o = inout((t - g0) / .32) * inout((g1 - t) / .24)
            E = lambda k: cv2.GaussianBlur(cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))), (0, 0), 1.6); ring = np.clip(E(25) - E(9), 0, 1)
            ys, xs = np.nonzero(m > .5); cx, cy = xs.mean(), ys.mean(); an = (np.arctan2(Y - cy, X - cx) / (2 * np.pi) + .25) % 1; ring = ring * np.clip((inout((t - g0) / .62) * 1.08 - an) / .08, 0, 1)            # the line draws itself around the hoodie
            grey = np.repeat((x @ np.float32([.11, .59, .30]))[..., None], 3, 2) * .52; hot = np.clip(x * (1.0 if n == 266 else 1.22), 0, 1); y = grey * (1 - m[..., None]) + hot * m[..., None]
            x = x * (1 - o) + y * o; r = (ring * inout((g1 - t) / .24))[..., None]; x = x * (1 - r) + np.float32(BONE[::-1]) / 255. * r
    return x


def night(x, c, i, t):
    """the lights of the shop go out one after the other, only the sign stays on"""
    M = np.linalg.inv(matrix(c, (W, H), 0, 0)); u, v = (X * M[0, 0] + M[0, 2]) / W, (Y * M[1, 1] + M[1, 2]) / H                                        # place in the clip, 0 to 1
    top = .349 - .004 * u; step = lambda a, w: np.clip(a / w + .5, 0, 1); win = step(v - top, .004) * step(.708 - v, .006); floor = step(v - .708, .006)

    def lamp(b):                                                                                     # a tube that blinks twice, then dies
        k = (t - B(b)) / .30
        return 1. if k < 0 else (.25 if k < .18 else .85 if k < .34 else .12 if k < .52 else .5 if k < .62 else .5 * np.exp(-(k - .62) * 7))
    l = [lamp(b) for b in (18.5, 18, 19)]; e = (l[0] * np.clip(1 - np.abs(u - .10) / .36, 0, 1) + l[1] * np.clip(1 - np.abs(u - .46) / .36, 0, 1) + l[2] * np.clip(1 - np.abs(u - .82) / .36, 0, 1)); e = e / (np.clip(1 - np.abs(u - .10) / .36, 0, 1) + np.clip(1 - np.abs(u - .46) / .36, 0, 1) + np.clip(1 - np.abs(u - .82) / .36, 0, 1) + 1e-3)
    m = sum(l) / 3; k = win * e + floor * (m * .5 + e * .5) + (1 - win - floor) * (.42 + .58 * m); g = (x @ np.float32([.11, .59, .30]))[..., None]
    sign = step(v - .185, .02) * step(.30 - v, .02) * np.clip((g[..., 0] - .42) * 3, 0, 1); dark = g * np.float32([.30, .19, .12]) * .62; y = x * k[..., None] + dark * (1 - k[..., None]); y = y * (1 - sign[..., None]) + x * (1.0 + .10 * (1 - m)) * sign[..., None]
    s = cv2.resize(sign[..., None] * x, (W // 4, H // 4), interpolation=cv2.INTER_AREA); s = cv2.GaussianBlur(s, (0, 0), 10) * .5 + cv2.GaussianBlur(s, (0, 0), 34) * .9; y = y + cv2.resize(s, (W, H)) * np.float32([1.0, .84, .74]) * .55 * (1 - m)
    fl = np.exp(-((v - .90) / .09) ** 2) * np.exp(-((u - .5) / .42) ** 2) * floor; return y + (fl * (1 - m) * .10)[..., None] * np.float32([1.0, .82, .66]) * (g * 1.6 + .25)


def picture(name, t):
    a, b, n, *_ = SHOTS[name]
    if name == "split":
        return split(t)
    if name == "logo":
        i = clamp((t - B(22)) * FPS, 0, 139); p = cv2.imread(f"{work}/logo/{round(i):04d}.png"); x = cv2.resize(p, (W, H), interpolation=cv2.INTER_LANCZOS4).astype(np.float32) / 255.; x = x + .55 * (x - cv2.GaussianBlur(x, (0, 0), 2.2)); return np.clip(x, 0, 1)
    s = float(curve(name, 3)(t)); sp = float(curve(name, 3).derivative()(t)); c = curve(name, 4)(t)
    if name == "night":
        return night(grade(take(n, s, .3, c), n, .4), c, 0, t)
    hold = float(inout((t - B(-4)) / (B(-1) - B(-4)))) if n == 268 else 1.
    return highlight(grade(take(n, s, sp, c, (W, H), hold), n, .55 if n == 270 else .35), name, s, c, t)


HALF = [(264, .95, 2.72, {.95: (.525, .50, 1.75), 1.75: (.53, .53, 1.62), 2.2: (.485, .545, 1.52), 2.72: (.33, .545, 1.45)}), (270, 7.92, 9.30, {7.92: (.60, .66, 1.24), 8.7: (.60, .66, 1.2), 9.30: (.49, .66, 1.18)})]


def split(t):
    """her and him side by side; the halves glide in, and glide away over the shop at night"""
    t0, t1 = SHOTS["split"][:2]; u = clamp((t - t0) / (t1 - t0), 0, 1.03); go = t > t1 - .30; base = picture("night", t) if go else picture("back", min(t, t0 + .02)) if t < t0 + .5 else np.zeros((H, W, 3), np.float32); x = base; w = W // 2
    for j, (c, a, b, ca) in enumerate(HALF):
        s = a + (b - a) * u; ks = sorted(ca); cam = PchipInterpolator(ks, [ca[k] for k in ks])(clamp(s, ks[0], ks[-1])); p = grade(take(c, s, (b - a) / (t1 - t0), cam, (w, H)), c); D = lambda t: ((1 - land((t - t0) / .6)) - inout((t - t1 + .30) / .6)) * H * (1 if j else -1); d = D(t); k = max(1, int(abs(D(t + .5 / FPS) - D(t - .5 / FPS)) * .8) | 1)          # blur of the glide, as long as the way made in the frame
        P = np.dstack([p, np.ones((H, w), np.float32)]); P = cv2.copyMakeBorder(P, k, k, 0, 0, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0)) * np.pad(np.ones((H, 1, 1), np.float32), ((k, k), (0, 0), (0, 0))); P = cv2.blur(cv2.blur(P, (1, k)), (1, max(1, k // 3 | 1))) if k > 2 else P
        P = cv2.warpAffine(P, np.float32([[1, 0, 0], [0, 1, d - k]]), (w, H), flags=cv2.INTER_LINEAR); x[:, w * j:w * j + w] = x[:, w * j:w * j + w] * (1 - P[..., 3:]) + P[..., :3]
    o = land((t - t0 - .1) / .5) * (1 - inout((t - t1 + .30) / .35)); hh = H / 2 * o; m = (np.clip(4.5 - np.abs(X - w + .5), 0, 1) * np.clip(hh - np.abs(Y - H / 2), 0, 1))[..., None]; x = x * (1 - m) + np.float32(BONE[::-1]) / 255. * m
    for k, (s, cx) in enumerate((("HIYA", W // 4), ("HOUWA", W * 3 // 4))):
        A = word(s, 58, INK); o = land((t - t0 - .28 - k * .12) / .45) * (1 - inout((t - t1 + .40) / .25)); q = ((A.shape[1] - 40) / 2 + 24) * o
        if q > 1:
            m = np.clip(np.minimum(q - np.abs(X[350:440] - cx), 41 - np.abs(Y[350:440] - 395)) + .5, 0, 1)[..., None]; x[350:440] = x[350:440] * (1 - m) + np.float32(BONE[::-1]) / 255. * m; put(x, A, cx, 395, 1, (cx - q + 8, cx + q - 8, 356, 434), [(1 - o) * 60])
    return x


def whip(a, b, u, v, d):
    """the camera turns quickly from one shot to the next: u = how far, v = speed, for the blur"""
    s = np.hstack([a, b] if d > 0 else [b, a]).astype(np.float32); q = (clamp(u) if d > 0 else 1 - clamp(u)) * W; k = max(1, int(abs(v) * W * .8) | 1)
    s = cv2.blur(cv2.blur(s, (k, 1), borderType=cv2.BORDER_REPLICATE), (max(1, k // 3 | 1), 1), borderType=cv2.BORDER_REPLICATE) if k > 2 else s
    return cv2.warpAffine(s, np.float32([[1, 0, -q], [0, 1, 0]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def zoom(x, k, blur):
    """closer by k, with a blur towards the middle"""
    acc = 0
    for e in np.linspace(-.5, .5, 7):
        z = max(1., k * (1 + e * blur)); acc = acc + cv2.warpAffine(x, np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H * .42 * (1 - z)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return acc / 7


def frame(k):
    t = k / FPS; i = next(j for j, n in enumerate(NAMES) if SHOTS[n][0] - 1e-6 <= t < SHOTS[n][1] - 1e-6); name = NAMES[i]; x = None
    for j in (i, i + 1):                                                                               # inside the passage from one shot to the next?
        if 0 < j < len(NAMES) and NAMES[j] in MIX:
            kind, d, L = MIX[NAMES[j]]; at = SHOTS[NAMES[j]][0]
            if abs(t - at) < L / 2:
                u = (t - at) / L + .5; a, b = picture(NAMES[j - 1], t), picture(NAMES[j], t); e = inout(u); v = (inout(u + .5 / FPS / L) - inout(u - .5 / FPS / L))
                if kind == "whip":
                    x = whip(a, b, e, v, d)
                elif kind == "zoom":
                    k0 = .30; f = inout((u - .30) / .40); za, zb = (1 + k0 * e, 1 + 0 * e) if d > 0 else (1 + 0 * e, 1 + k0 * (1 - e)); x = zoom(a, za, v * .5) * (1 - f) + zoom(b, zb if d < 0 else 1 + .10 * (1 - e), v * .5) * f
                else:
                    x = a * (1 - inout(u * 1.25)) + b * inout(u * 1.25 - .25)
                break
    x = picture(name, t) if x is None else x; x = x * (VIG if name != "logo" else 1)
    for at, how, fall in ((DROP, .75, 8), (B(16), .22, 7), (B(26), .16, 6)):                                         # light on the big moments, fading slowly
        if 0 <= t - at < .6:
            x = x + how * np.exp(-(t - at) * fall) * (1 - x * .5)
    x = film(x, k, .16 if name not in ("logo", "night") else .30, .010 if name != "logo" else .014)
    for a, b, w, y in WORDS:
        if a <= t < b:
            label(x, w, t - a, b - t, y)
    a, b = B(19.3), B(22.1)
    if a < t < b:
        o = inout((t - a) / .55) * inout((b - t) / .40); put(x, word("W ENTI?", 150, BONE, 14), W / 2, 1000, o, None, (0,), .94 + .06 * inout((t - a) / (b - a)))
    bar = round(150 * inout((t - B(16)) / 1.1)); x = np.clip(x, 0, 1)
    if bar:
        x[:bar] = 0; x[H - bar:] = 0
    return x * (1 - inout((t - LEN + .55) / .5))


def frames(a):
    global foot, work
    foot, work, ks = a; cv2.setNumThreads(1)
    for k in ks:
        cv2.imwrite(f"{work}/f/{k:04d}.png", (np.clip(frame(k), 0, 1) * 255 + .5).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
    return len(ks)


# ---------------------------------------------------------------- sound: the client's music, made 13 beats longer with its own bars
def sound(path):
    rd = lambda p: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
    m = rd(f"{foot}/music.mp3"); N = int(LEN * SR); out = np.zeros((N + 4 * SR, 2), np.float32); at = lambda b: int(B(b) * SR)
    f = lambda x, kind, fr, o=2: sosfilt(butter(o, fr, kind, fs=SR, output="sos"), x, axis=0); rng = np.random.default_rng(2); T = np.arange(int(2.6 * SR)) / SR
    room = f(rng.standard_normal((len(T), 2)), "low", 4200) * np.exp(-2.9 * T)[:, None]; room /= np.sqrt((room ** 2).sum(0)); wet = lambda x: np.stack([fftconvolve(x[:, c], room[:, c]) for c in (0, 1)], 1).astype(np.float32)

    def lay(b0, b1, to, how=None, gain=1.):                                                             # bars b0 to b1 of the music, placed at beat `to`
        e = int(.006 * SR); x = m[at(b0) - e: min(len(m), at(b1) + e)].copy(); w = np.linspace(0, 1, 2 * e)[:, None]; x[:2 * e] *= w; x[-2 * e:] *= w[::-1]; x = (how(x) if how else x) * gain; i = at(to) - e; out[i:i + len(x)] += x[: len(out) - i]

    def muffle(fr):                                                                                     # a filter that closes or opens: a few fixed filters, faded into each other
        def go(x):
            u = np.linspace(0, 1, len(x)); fc = np.interp(u, *zip(*fr)); bank = [250, 500, 1000, 2000, 4000, 9000]; L = np.clip(np.interp(np.log2(fc), np.log2(bank), range(6)), 0, 4.999); Y_ = [f(x, "low", b, 2) for b in bank]; y = np.zeros_like(x)
            for k in range(6):
                y += Y_[k] * np.clip(1 - np.abs(L - k), 0, 1)[:, None].astype(np.float32)
            return y
        return go
    e = int(.006 * SR); out[: at(18) - e] = m[: at(18) - e][: len(out)] if len(m) >= at(18) - e else np.pad(m, ((0, at(18) - e - len(m)), (0, 0)))
    lay(8, 12, 18, muffle([(0, 7000), (.3, 1500), (.6, 600), (1, 420)]), .95); lay(12, 16, 22, muffle([(0, 420), (.45, 900), (.8, 5000), (1, 9000)]), .95)            # the lights go out; the logo builds up, with the drum roll of the song
    lay(16, 17.95, 26); lay(8, 11, 28, lambda x: muffle([(0, 9000), (.4, 1500), (1, 300)])(x) * np.linspace(1, 0, len(x))[:, None].astype(np.float32) ** 1.2)                      # its second drop on the finished logo, then it goes away
    tail = wet(out[at(27): at(28)]); i = at(27); out[i:i + len(tail)] += tail[: len(out) - i] * .30; dip = wet(out[at(17): at(18)]); i = at(17); out[i:i + len(dip)] += dip[: len(out) - i] * .22

    def fx(name, t, db, speed=1., low=None, rev=False, pan=0., room_=0.):                                      # real recordings (CC0), quiet under the music
        x, sr = sf.read(f"{HERE}/../../ras-el-3am/sound/sfx/{name}.flac"); x = np.interp(np.arange(0, len(x) - 1, speed * sr / SR), np.arange(len(x)), x); x = f(x, "low", low) if low else x; x = x[::-1] if rev else x
        x = x / (np.sqrt(np.convolve(x ** 2, np.ones(2400) / 2400, "same").max()) + 1e-9) * 10 ** (db / 20); s = np.stack([x * np.sqrt((1 - pan) / 2), x * np.sqrt((1 + pan) / 2)], 1).astype(np.float32) * 1.414; s = np.vstack([s, np.zeros((len(room), 2), np.float32)]) + (wet(np.vstack([s, np.zeros((1, 2), np.float32)])) * room_ if room_ else 0); i = int((t - (len(x) / SR if rev else 0)) * SR); j = max(0, -i); s = s[j:]; i = max(0, i); s = s[: len(out) - i]; out[i:i + len(s)] += s
    fx("whoosh", B(-15) - .22, -27); fx("whoosh", B(-4) - .22, -27); fx("shutter", B(-10), -29); fx("shutter", B(7), -29); fx("impact", DROP, -26); fx("swish", B(12) - .05, -28); fx("swish", B(16) - .2, -28, .8)
    for b, p in ((18, 0), (18.5, -.5), (19, .5)):
        fx("switch", B(b), -29, .9, None, False, p, .4); fx("power", B(b) + .02, -34, .8, 3000, False, p)
    fx("boom", B(19.5), -21, .7, 900, False, 0, .3)
    for k, b in enumerate((22.85, 23.35, 23.85, 24.35, 24.65, 24.9, 25.15, 25.4)):                                       # the letters land
        fx("thump", B(b), -27, 1.25 + .05 * k, None, False, (-.3, .3)[k % 2], .25)
    fx("impact", B(26), -20, .85, None, False, 0, .4); fx("impact", B(26), -29, .5, 5000, True)
    out = out[:N]; o = int(.5 * SR); out[-o:] *= np.linspace(1, 0, o)[:, None].astype(np.float32); pk = np.abs(out).max(1); hold = np.maximum.reduce([np.roll(pk, k) for k in range(-96, 97, 8)]); w = np.hanning(385); g = np.convolve(np.minimum(1, .78 / np.maximum(hold, 1e-9)), w / w.sum(), "same"); sf.write(path, np.clip(out * g[:, None], -.85, .85), SR, subtype="PCM_24")


def main():
    global foot, work
    foot, work, out = sys.argv[1:4]; os.makedirs(work + "/f", exist_ok=True); N = round(LEN * FPS); only = os.environ.get("ONLY")
    if "--encode" not in sys.argv:
        for n in (264, 266, 268, 270):
            if not os.path.isdir(f"{work}/src/{n}"):
                os.makedirs(f"{work}/src/{n}"); subprocess.run(["ffmpeg", "-v", "error", "-i", f"{foot}/IMG_0{n}.mov", "-map", "0:v:0", "-q:v", "1", "-qmin", "1", f"{work}/src/{n}/%04d.jpg"], check=True)
        ks = [k for q in only.split(",") for k in range(round(float(q.split("-")[0]) * FPS), round(float(q.split("-")[-1]) * FPS) + 1)] if only else range(N)
        with ProcessPoolExecutor(int(os.environ.get("JOBS", "4"))) as ex:
            list(ex.map(steady, [(foot, work, 268, 0, 5.3), (foot, work, 270, 1.5, 11.2)])); print(sum(ex.map(frames, [(foot, work, ks[k:k + 8]) for k in range(0, len(ks), 8)])), "frames", flush=True)
        if only:
            return
    sound(work + "/sound.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{work}/f/%04d.png", "-i", work + "/sound.wav", "-map", "0:v", "-map", "1:a", "-frames:v", str(N), "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-maxrate", "22M", "-bufsize", "30M", "-pix_fmt", "yuv420p",
                    "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out], check=True)


if __name__ == "__main__":
    main()
