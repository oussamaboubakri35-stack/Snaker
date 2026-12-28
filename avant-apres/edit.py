#!/usr/bin/env python3
"""Step 5b: the film (1080 x 1920, 30 images a second). Phone photo -> the line passes -> the design, moving in 3D. Everything falls on the beat of the music.

usage: edit.py WORK_DIR sound.wav OUT.mp4 [T1,T2,...]     needs WORK_DIR/film/NAME_0000.png (after.py with FILM), WORK_DIR/parts (film.mjs), NAME_before.png and WORK_DIR/posts/post_NAME.png
With times at the end it only writes those images: OUT.mp4 becomes OUT_T.jpg
"""
import glob
import subprocess
import sys

import cv2
import numpy as np

FPS, BEAT, W, H = 30, .55, 1080, 1920
SHOTS = [("harissa", 0, 2, 6), ("manar", 6, 7, 10), ("boga", 10, 11, 14), ("warda", 14, 15, 18), ("oxo", 18, 19, 22)]      # name, start, passage of the line, end (in beats)
END = 28
if __name__ == "__main__":
    work, wav, out = sys.argv[1:4]
ease = lambda x: (lambda t: t * t * t * (t * (6 * t - 15) + 10))(np.clip(x, 0, 1))
out3 = lambda x: 1 - (1 - np.clip(x, 0, 1)) ** 3
cache = {}


def part(n):
    if n not in cache:
        a = cv2.imread(f"{work}/parts/{n}.png", -1).astype(np.float32); ys, xs = np.nonzero(a[..., 3]); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; cache[n] = (a[y0:y1, x0:x1], x0, y0)
    return cache[n]


def put(f, n, k=1., dy=0., s=1.):
    """a drawn part on the image: opacity, shift, size around its centre"""
    if k <= .004:
        return
    a, x0, y0 = part(n); h, w = a.shape[:2]; M = np.float32([[s, 0, x0 + w / 2 * (1 - s)], [0, s, y0 + h / 2 * (1 - s) + dy]]); Y0, Y1 = max(0, int(y0 + min(0, dy) - h * abs(s - 1) - 2)), min(H, int(y0 + h + max(0, dy) + h * abs(s - 1) + 3)); M[1, 2] -= Y0
    b = cv2.warpAffine(np.dstack([a[..., :3] * a[..., 3:] / 255, a[..., 3:]]), M, (W, Y1 - Y0), flags=cv2.INTER_LINEAR); q = b[..., 3:] / 255 * k; f[Y0:Y1] = f[Y0:Y1] * (1 - q) + b[..., :3] * k


def before(n, t, T):
    """the phone: the photo in its window, held in the hand, still when the picture is taken"""
    if "b" + n not in cache:
        cache["b" + n] = cv2.imread(f"{work}/{n}_before.png").astype(np.float32)
    im = cache["b" + n]; q = 1 - ease(t / (T - .16)); s = (1 + .05 * q) / 2; dx, dy, r = 9 * np.sin(5.1 * t + 1) * q, 7 * np.sin(6.3 * t) * q, .5 * np.sin(4.2 * t) * q
    M = cv2.getRotationMatrix2D((1080, 1350), r, s); M[:, 2] += [540 - 1080 + dx, 675 - 1350 + dy]; p = cv2.warpAffine(im, M, (1080, 1350), flags=cv2.INTER_AREA if s < .5 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); foc = 9 * (1 - np.clip(t / .16, 0, 1)); p = cv2.GaussianBlur(p, (0, 0), foc) if foc > .4 else p
    f = np.zeros((H, W, 3), np.float32); f[285:1635] = p; return f


def after(n, i):
    fs = cache.setdefault("f" + n, sorted(glob.glob(f"{work}/film/{n}_[0-9]*.png"))); im = cv2.resize(cv2.imread(fs[min(max(i, 0), len(fs) - 1)]), (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32); return np.clip(im + .45 * (im - cv2.GaussianBlur(im, (0, 0), 1.6)), 0, 255)


def shade(f):
    if "sh" not in cache:
        y = np.arange(H)[:, None, None] / H; cache["sh"] = np.float32(1 - .42 * np.clip((.17 - y) / .17, 0, 1) - .55 * np.clip((y - .74) / .26, 0, 1))
    return f * cache["sh"]


def shot(n, a, b, c, t):
    T = (b - a) * BEAT; w = (t - T) / .36; one = n == "harissa"; P = None
    if w < 1:
        P = before(n, t, T); put(P, "phone"); put(P, "avant", out3((t - .04) / .15), 0)
        if one:
            put(P, "hook1", 1, 0, 1 + .10 * (1 - out3(t / .22)))
        fl = np.clip(1 - abs(t - (T - .13)) / .07, 0, 1); P = P * (1 - fl * .75) + 255 * fl * .75
    if w <= 0:
        return P
    i = int(round((t - T) * FPS)); A = shade(after(n, i)); u = t - T; put(A, "sig", out3((u - .2) / .3))
    if one:
        put(A, "hook2", out3((u - .10) / .25), 0, 1 + .12 * (1 - out3((u - .10) / .3)))
    else:
        put(A, n, out3((u - .30) / .30), 46 * (1 - out3((u - .30) / .42)))
    put(A, "apres", out3((u - .22) / .2), 30 * (1 - out3((u - .22) / .3)))
    if w >= 1:
        return A
    x = ease(w) * (W + 60) - 30; m = np.clip(x - np.arange(W) + .5, 0, 1)[None, :, None].astype(np.float32); f = P * (1 - m) + A * m; g = np.exp(-(np.arange(W) - x) ** 2 / (2 * 46 ** 2))[None, :, None].astype(np.float32); f = f + g * np.float32([150, 255, 120]) * .42
    L = np.zeros((H, W), np.uint8); X = int(round(x * 16)); cv2.line(L, (X, 0), (X, H * 16), 255, 7, cv2.LINE_AA, 4); d = 46 * 16; cv2.fillPoly(L, [np.int32([(X - d, 960 * 16), (X, 960 * 16 - d), (X + d, 960 * 16), (X, 960 * 16 + d)])], 255, cv2.LINE_AA, 4); L = L[..., None] / 255.; return f * (1 - L) + 255 * L


def last(t):
    """a wall of our posts goes by, dark, behind the question"""
    if "wall" not in cache:
        I = [cv2.resize(cv2.imread(f"{work}/posts/post_{s[0]}.png"), (432, 540), interpolation=cv2.INTER_AREA) for s in SHOTS]; g = 22; rows = []
        for r in range(5):
            q = np.full((540 + g, 0, 3), 10, np.uint8)
            for k in range(6):
                q = np.hstack([q, np.vstack([I[(k + 2 * r) % 5], np.full((g, 432, 3), 10, np.uint8)]), np.full((540 + g, g, 3), 10, np.uint8)])
            rows.append(np.roll(q, 130 * r, 1))
        cache["wall"] = np.vstack(rows).astype(np.float32)
    B = cache["wall"]; h, w = B.shape[:2]; s = 1.0 + .10 * out3(t / 3); M = cv2.getRotationMatrix2D((w / 2, h / 2), 9, s); M[:, 2] += [W / 2 - w / 2 - 40 * t, H / 2 - h / 2 - 95 * t]; f = cv2.warpAffine(B, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=(10, 10, 10)); d = .95 - .73 * ease(t / .55); f = f * d + 10 * (1 - d)
    for n, a in (("logo", .30), ("end1", .42), ("end2", .75)):
        put(f, n, out3((t - a) / .28), 0 if n != "end1" else 40 * (1 - out3((t - a) / .4)), 1 + (.16 if n == "end2" else .05) * (1 - out3((t - a) / .3)))
    z = END * BEAT - SHOTS[-1][3] * BEAT - t; return f * np.clip(z / .25, 0, 1)


def frame(t):
    b = t / BEAT
    for n, a, c, e in SHOTS:
        if b < e - 1e-6:
            return shot(n, a, c, e, t - a * BEAT)
    return last(t - SHOTS[-1][3] * BEAT)


if __name__ == "__main__":
    if len(sys.argv) > 4:
        for t in map(float, sys.argv[4].split(",")):
            cv2.imwrite(f"{out[:-4]}_{t:05.2f}.jpg", np.clip(frame(t), 0, 255).astype(np.uint8))
        sys.exit()
    n = round(END * BEAT * FPS); p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav, "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-maxrate", "14M", "-bufsize", "20M", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(np.clip(frame(i / FPS) + .5, 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); sys.exit(p.wait())
