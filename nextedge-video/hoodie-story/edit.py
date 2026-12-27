#!/usr/bin/env python3
"""NEXT EDGE, "7atta ena": she buys a hoodie, he sees it, he goes in and comes out with the same one. Cut on the beat of the client's music.

usage: edit.py FOOTAGE_DIR WORK_DIR out.mp4 [--encode]        FOOTAGE_DIR: IMG_0264/0266/0268/0270.mov, music.mp3
WORK_DIR holds the hoodie masks of mask.py (h266.npz, h270.npz) and the frames. The footage and the music are the client's: never commit them.
--encode: only put the frames and the sound together again. ONLY=8-9.3 in front: only the frames of these seconds.
"""
import json
import os
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS, LEN = 1080, 1920, 30, 17.66
FONTS = "/usr/share/fonts/opentype/inter/"
INK, BONE = (14, 14, 14), (242, 242, 238)
BEAT, DROP = 60 / 129.2, 9.31
B = lambda n: DROP + n * BEAT                                           # n beats after the drop (before it when negative)

# time in the reel: (clip, {reel time: time in the clip}, {reel time: camera (centre x, centre y, zoom)}, look)
SHOTS = [
    (0.0, B(-17), 264, {0: .30, B(-17): 1.72}, {0: (.5, .5, 1.02), B(-17): (.5, .5, 1.14)}, ""),
    (B(-17), B(-15), 264, {B(-17): 1.78, B(-15): 2.74}, {B(-17): (.52, .47, 1.75), B(-15.6): (.47, .46, 1.7), B(-15): (.37, .45, 1.7)}, ""),
    (B(-15), B(-12), 266, {B(-15): 4.42, B(-12): 6.12}, {B(-15): (.5, .5, 1.1), B(-12): (.46, .46, 1.22)}, ""),
    (B(-12), B(-10), 266, {B(-12): 6.62, B(-10): 7.55}, {B(-12): (.46, .40, 1.5), B(-10): (.47, .39, 1.6)}, ""),
    (B(-10), B(-8), 266, {B(-10): 7.6, B(-8): 8.5}, {B(-10): (.52, .37, 1.85), B(-8): (.53, .37, 1.98)}, "hoodie"),
    (B(-8), B(-6), 266, {B(-8): 9.2, B(-6): 10.3}, {B(-8): (.46, .42, 1.3), B(-7): (.42, .40, 1.35), B(-6): (.46, .38, 1.55)}, ""),
    (B(-6), B(-4), 266, {B(-6): 10.32, B(-4): 11.3}, {B(-6): (.52, .42, 1.3), B(-4): (.62, .42, 1.3)}, ""),
    (B(-4), B(-2), 268, {B(-4): .35, B(-2): 1.3}, {B(-4): (.48, .5, 1.02), B(-2): (.5, .47, 1.12)}, ""),
    (B(-2), DROP, 268, {B(-2): 1.35, B(-1): 3.0, DROP: 4.95}, {B(-2): (.5, .47, 1.12), DROP: (.675, .50, 1.55)}, ""),
    (DROP, B(12), 270, {DROP: 2.05, B(3): 3.25, B(4): 5.0, B(7): 6.25, B(9): 7.05, B(12): 7.9},
     {DROP: (.675, .50, 1.55), B(3): (.67, .50, 1.42), B(4.5): (.5, .5, 1.045), B(6): (.5, .5, 1.06), B(7): (.56, .52, 1.2), B(9): (.60, .54, 1.4), B(12): (.60, .54, 1.5)}, ""),
    (B(12), B(15.83), "split", {}, {}, ""),
    (B(15.83), LEN + .1, "end", {}, {}, ""),
]
GLOW = [(B(7), B(9), 270, "h270"), (B(-10), B(-8), 266, "h266")]        # the hoodie keeps its colour, everything else goes grey
# (from, to, words, centre y, the word in a box)
WORDS = [(-.2, B(-15.1), "CHRET|HOODIE JDID.", 1400), (B(-11.9), B(-8), "MNIN|JEBTOU?!", 1400), (B(-7.8), B(-4.1), "MEN|NEXT EDGE.", 1400),
         (B(.9), B(4.5), "7ATTA|ENA.", 1400), (B(12), B(15.83), "NAFS|EL HOODIE.", 1400)]

GRADE = {264: (1.03, 1.0, 1.0), 266: (.96, 1.0, 1.02), 268: (.97, 1.0, 1.02), 270: (1.055, 1.115, 1.11)}          # blue, green, red: 270 made equal to 268, so only the man changes at the drop
smooth = lambda x: x * x * (3 - 2 * x)


def along(keys, t, soft=True):
    ks = sorted(keys); t = min(max(t, ks[0]), ks[-1])
    for a, b in zip(ks, ks[1:]):
        if t <= b:
            u = (t - a) / (b - a); u = smooth(u) if soft else u
            return np.array(keys[a], float) * (1 - u) + np.array(keys[b], float) * u
    return np.array(keys[ks[-1]], float)


class Clip:
    """frames of one file, read forward, a few kept in memory"""

    def __init__(self, foot, n):
        self.v, self.i, self.keep = cv2.VideoCapture(f"{foot}/IMG_0{n}.mov"), -1, {}

    def __getitem__(self, i):
        while self.i < i:
            ok, f = self.v.read()
            if not ok:
                break
            self.i += 1; self.keep[self.i] = f; self.keep.pop(self.i - 14, None)
        return self.keep[min(max(i, min(self.keep)), max(self.keep))]


def steady(foot, work, n, t0, t1):
    """how to move each frame of clip n so the shop front stays still, the same for 268 and 270: the shop then does not jump when he comes back out"""
    out = f"{work}/steady_{n}.json"
    if os.path.exists(out):
        return
    small = lambda f: cv2.cvtColor(cv2.resize(f, (540, 960), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    orb = cv2.ORB_create(4000, fastThreshold=8); v = cv2.VideoCapture(f"{foot}/IMG_0270.mov"); v.set(cv2.CAP_PROP_POS_FRAMES, 20); ref = small(v.read()[1])
    area = np.zeros((960, 540), np.uint8); area[190:720, :] = 255; ka, da = orb.detectAndCompute(ref, area); M = {}
    v = cv2.VideoCapture(f"{foot}/IMG_0{n}.mov"); i = 0
    while i <= t1 * FPS + 2:
        ok, f = v.read()
        if not ok:
            break
        if i >= t0 * FPS - 2:
            area = np.zeros((960, 540), np.uint8); area[190:800, :] = 255; k, d = orb.detectAndCompute(small(f), area)
            m = sorted(cv2.BFMatcher(cv2.NORM_HAMMING, True).match(d, da), key=lambda x: x.distance)[:700]
            A, ok = cv2.estimateAffinePartial2D(np.float32([k[x.queryIdx].pt for x in m]), np.float32([ka[x.trainIdx].pt for x in m]), ransacReprojThreshold=2.0)
            M[i] = np.array([[A[0, 0], A[0, 1], A[0, 2] / 540], [A[1, 0], A[1, 1], A[1, 2] / 960], [int(ok.sum()), 0, 0]]).tolist()
        i += 1
    ks = sorted(M); X = np.array([[M[k][r][c] for r in (0, 1) for c in (0, 1, 2)] for k in ks])
    G = np.exp(-.5 * (np.arange(-6, 7) / 2.) ** 2); G /= G.sum(); X = np.stack([np.convolve(np.pad(X[:, j], 6, "edge"), G, "valid") for j in range(6)], 1)
    json.dump({str(k): x.tolist() for k, x in zip(ks, X)}, open(out, "w")); print("steady", n, "matches", min(M[k][2][0] for k in ks), "to", max(M[k][2][0] for k in ks))


def matrix(cam, size, n, i, st, box=(W, H), hold=1.):
    """from the pixels of the clip to the pixels of the reel"""
    w, h = size; cx, cy, z = cam; S = np.eye(3)
    if n in st:
        a, b, tx, c, d, ty = st[n][str(min(max(i, min(map(int, st[n]))), max(map(int, st[n]))))]; S = np.eye(3) * (1 - hold) + hold * np.array([[a, b, tx * w], [c, d, ty * h], [0, 0, 1]])
    s = box[1] / h * z; hx, hy = box[0] / 2 / s / w, box[1] / 2 / s / h; cx, cy = min(max(cx, hx), 1 - hx), min(max(cy, hy), 1 - hy)
    return np.array([[s, 0, box[0] / 2 - cx * w * s], [0, s, box[1] / 2 - cy * h * s], [0, 0, 1]]) @ S


def take(clip, n, src, speed, cam, st, box=(W, H), hold=1.):
    """the picture of clip n at time src: blended over the shutter when fast, with frames made in between when slow"""
    f = src * FPS; warp = lambda i: cv2.warpAffine(clip[i], matrix(cam, clip[i].shape[1::-1], n, i, st, box, hold)[:2], box, flags=cv2.INTER_AREA if cam[2] < 1.05 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    if .93 < speed <= 1.6:
        return warp(round(f)).astype(np.float32)
    X, Y = np.meshgrid(np.arange(box[0], dtype=np.float32), np.arange(box[1], dtype=np.float32)); done = {}
    q = lambda x: cv2.cvtColor(cv2.resize(x, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY); D = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); g = lambda x: cv2.resize(x, box) * 2
    mv = lambda im, F, k: cv2.remap(im, X + F[..., 0] * k, Y + F[..., 1] * k, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)

    def between(p):
        i, u = int(p), p - int(p)
        if i not in done:
            a, b = warp(i), warp(i + 1); done[i] = a, b, g(D.calc(q(a), q(b), None)), g(D.calc(q(b), q(a), None))
        a, b, fa, fb = done[i]
        return (a if u < .5 else b).astype(np.float32) if u < .04 or u > .96 else mv(a, fa, -u) * (1 - u) + mv(b, fb, -(1 - u)) * u
    return between(f) if speed <= .93 else np.mean([between(max(0, p)) for p in np.linspace(f - speed * .22, f + speed * .22, 13).tolist()], 0)                # fast: a real blur, 13 steps through the open shutter


def grade(x, n, sharp=.35):
    x = x * np.float32(GRADE.get(n, (1, 1, 1))) / 255.; l = x @ np.float32([.11, .59, .30])
    x = l[..., None] + (x - l[..., None]) * 1.10; x = np.clip(x, 0, 1); x = x * (1 - .16) + .16 * (x * x * (3 - 2 * x)) + .012 * (1 - x) ** 6            # a little contrast, blacks not crushed
    if sharp:
        x = x + sharp * (x - cv2.GaussianBlur(x, (0, 0), 1.6))
    return x


Y, X = np.mgrid[0:H, 0:W].astype(np.float32); VIG = (1 - .20 * np.clip(np.hypot((X / W - .5) * 1.15, (Y / H - .5)) / .72, 0, 1) ** 3)[..., None]


def who(x, t):
    """small tags on the two halves"""
    f = ImageFont.truetype(FONTS + "InterDisplay-Black.otf", 58); L = Image.new("RGBA", (W, 130), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for k, (w, cx) in enumerate((("HIYA", W // 4), ("HOUWA", W * 3 // 4))):
        if t > BEAT * k * .5:
            b = d.textbbox((cx, 65), w, font=f, anchor="mm"); d.rectangle((b[0] - 22, b[1] - 18, b[2] + 22, b[3] + 18), fill=BONE + (255,)); d.text((cx, 65), w, font=f, fill=INK + (255,), anchor="mm")
    paste(x, np.asarray(L).astype(np.float32), 330)


def label(words, t, end):
    """two lines on the beat: bone letters, then a black tag like the woven label"""
    a, b = words.split("|"); im = Image.new("RGBA", (W, 520), (0, 0, 0, 0)); y = 130
    for k, (s, size, tag) in enumerate(((a, 118, 0), (b, 132, 1))):
        u = (t - k * BEAT * .5) / .20
        if u <= 0:
            continue
        u = min(u, 1); z = 1 + .22 * (1 - u) ** 2 - .05 * np.sin(np.pi * u); f = ImageFont.truetype(FONTS + "InterDisplay-Black.otf", size); L = Image.new("RGBA", (W, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        w = d.textlength(s, font=f); x0, x1, y0, y1 = d.textbbox((W / 2, 130), s, font=f, anchor="mm")[0], d.textbbox((W / 2, 130), s, font=f, anchor="mm")[2], *d.textbbox((W / 2, 130), s, font=f, anchor="mm")[1::2]
        if tag:
            d.rectangle((x0 - 34, y0 - 26, x1 + 34, y1 + 26), fill=INK + (255,)); d.rectangle((x0 - 26, y0 - 18, x1 + 26, y1 + 18), outline=BONE + (255,), width=4)
        else:
            sh = Image.new("RGBA", L.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text((W / 2, 134), s, font=f, fill=(0, 0, 0, 210), anchor="mm"); sh = sh.filter(ImageFilter.GaussianBlur(14)); L.alpha_composite(sh); L.alpha_composite(sh)
        d = ImageDraw.Draw(L); d.text((W / 2, 130), s, font=f, fill=BONE + (255,), anchor="mm")
        L = L.resize((round(W * z), round(260 * z)), Image.LANCZOS); A = np.asarray(L).copy(); A[..., 3] = (A[..., 3] * min(1, u * 2)).astype(np.uint8); L = Image.fromarray(A)
        im.alpha_composite(L, (max(0, (W - L.width) // 2), max(0, y - L.height // 2)), (max(0, (L.width - W) // 2), 0)) if L.width >= W else im.alpha_composite(L, ((W - L.width) // 2, max(0, y - L.height // 2)))
        y += 178
    o = min(1, max(0, (end - t) / .08)); A = np.asarray(im).astype(np.float32); A[..., 3] *= o
    return A


def paste(x, A, top):
    al = A[..., 3:] / 255.; r = x[top:top + A.shape[0]]; x[top:top + A.shape[0]] = r * (1 - al) + A[..., 2::-1] / 255. * al


def frames(args):
    foot, work, k0, k1 = args; cl = {}; st = {n: json.load(open(f"{work}/steady_{n}.json")) for n in (268, 270)}; hood = {h: dict(np.load(f"{work}/{h}.npz")) for *_, h in GLOW}
    logo = Image.open(f"{HERE}/../assets/logo_original.jpg").convert("RGB")
    for k in range(k0, k1):
        t = k / FPS; shot = next(s for s in SHOTS if s[0] - 1e-6 <= t < s[1] - 1e-6); t0, t1, n, tm, cam, _ = shot
        if n == "split":
            x = np.zeros((H, W, 3), np.float32); u = (t - t0) / (t1 - t0); box = (W // 2 - 5, H)
            for j, (c, a, b, ca) in enumerate(((264, .95, 2.68, {.95: (.525, .50, 1.75), 1.75: (.53, .53, 1.62), 2.2: (.485, .545, 1.52), 2.68: (.33, .545, 1.45)}), (270, 7.92, 9.33, {7.92: (.60, .66, 1.24), 8.7: (.60, .66, 1.2), 9.33: (.47, .66, 1.18)}))):
                s = a + (b - a) * u; f = cl.setdefault((c, "s"), Clip(foot, c)); p = grade(take(f, c, s, (b - a) / (t1 - t0), along(ca, s), st, box), c)
                off = round((1 - min(1, (t - t0) / .16)) ** 3 * 260) * (-1 if j == 0 else 1); p = np.roll(p, off, 0)
                if off: p[slice(0, off) if off > 0 else slice(off, None)] = .05
                x[:, (W // 2 + 5) * j:(W // 2 + 5) * j + box[0]] = p
            x[:, W // 2 - 5:W // 2 + 5] = np.float32(BONE[::-1]) / 255.
            who(x, t - t0)
        elif n == "end":
            s = 10.2 + (t - t0) * .5; f = cl.setdefault((270, "e"), Clip(foot, 270)); x = grade(take(f, 270, 10.3, 1, (.5, .47, 1.14), st), 270, 0); x = cv2.GaussianBlur(x, (0, 0), 16) * .30
            u = min(1, (t - t0) / .22); z = (1 + .35 * (1 - u) ** 3) * (1 + .03 * np.exp(-max(0, t - 17.52) * 14) * (t >= 17.52)); w = round(560 * z); L = np.asarray(logo.resize((w, round(w * logo.height / logo.width)), Image.LANCZOS)).astype(np.float32)[..., ::-1] / 255.
            y0, x0 = (H - L.shape[0]) // 2 - 40, (W - w) // 2; x[y0:y0 + L.shape[0], x0:x0 + w] = x[y0:y0 + L.shape[0], x0:x0 + w] * (1 - u) + L * u
        else:
            s, s2 = along(tm, t, False), along(tm, t + 1 / FPS, False); s0 = along(tm, t - 1 / FPS, False); sp = max(s2 - s, s - s0) * FPS; c = along(cam, t); a = t - t0
            c[2] *= 1 + .07 * np.exp(-a * 13) if n != 270 else 1                                     # a small push on every cut
            f = cl.setdefault(n, Clip(foot, n)); hold = float(smooth(np.clip((t - B(-4)) / (B(-1) - B(-4)), 0, 1))) if n == 268 else 1.; x = take(f, n, float(s), float(sp), c, st, (W, H), hold); x = grade(x, n, .55 if n == 270 else .35)
            for g0, g1, gn, h in GLOW:
                if gn == n and g0 - 1e-6 <= t < g1 - 1e-6:
                    i = round(float(s) * FPS); ks = sorted(map(int, hood[h])); i = min(max(i, ks[0]), ks[-1]); m = hood[h][str(i)]; cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); m = cv2.drawContours(np.zeros_like(m), cs, -1, 255, -1); mm = cv2.warpAffine(m, matrix(c, m.shape[1::-1], n, i, st)[:2], (W, H), flags=cv2.INTER_CUBIC)
                    m = cv2.GaussianBlur(mm.astype(np.float32) / 255., (0, 0), 3.2); m = np.clip((m - .5) * 2.2 + .5, 0, 1); o = min(1, (t - g0) / .10) * min(1, (g1 - t) / .10)
                    ring = np.clip((cv2.GaussianBlur(cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25))), (0, 0), 1.6) - cv2.GaussianBlur(cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))), (0, 0), 1.6)), 0, 1)
                    grey = np.repeat((x @ np.float32([.11, .59, .30]))[..., None], 3, 2) * .52; hot = np.clip(x * (1.0 if n == 266 else 1.22), 0, 1); y = grey * (1 - m[..., None]) + hot * m[..., None]; y = y * (1 - ring[..., None]) + np.float32(BONE[::-1]) / 255. * ring[..., None]; x = x * (1 - o) + y * o
        x = x * VIG
        for at, how in ((DROP, 1.0), (B(-10), .45), (B(7), .45), (B(12), .55), (B(15.83), .7)):                       # flashes on the strong beats
            if 0 <= t - at < .3:
                x = x + how * np.exp(-(t - at) * 15) * (1 - x * .5)
        for a, b, w, y in WORDS:
            if a <= t < b:
                paste(x, label(w, t - a, b - a), y - 260)
        cv2.imwrite(f"{work}/f/{k:04d}.png", (np.clip(x, 0, 1) * 255 + .5).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
    return k1 - k0


def main():
    foot, work, out = sys.argv[1:4]; os.makedirs(work + "/f", exist_ok=True); N = round(LEN * FPS)
    with ProcessPoolExecutor(4) as ex:
        if "--encode" not in sys.argv:
            list(ex.map(steady, [foot] * 2, [work] * 2, (268, 270), (0, 1.5), (5.3, 11)))
        only = os.environ.get("ONLY"); cuts = [round(s[0] * FPS + .499) for s in SHOTS] + [N]; jobs = []
        for a, b in zip(cuts, cuts[1:]):
            m = (a + b) // 2; jobs += [(foot, work, a, m), (foot, work, m, b)] if b - a > 60 else [(foot, work, a, b)]
        if only:
            a, b = map(float, only.split("-")); jobs = [j for j in jobs if j[3] > a * FPS and j[2] < b * FPS]
        if "--encode" in sys.argv:
            jobs = []
        jobs.sort(key=lambda j: j[2] - j[3]); print(sum(ex.map(frames, jobs)), "frames")
    if only:
        return
    fx = f"{HERE}/../../ras-el-3am/sound/sfx/"; S = [("swish", B(-15) - .12, .35), ("shutter", B(-10), .5), ("whoosh", B(-2), .55), ("impact", DROP, .55), ("shutter", B(7), .5), ("swish", B(12) - .1, .4)]      # quiet, under the music
    cmd = ["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{work}/f/%04d.png", "-i", f"{foot}/music.mp3"]; mix = "[1]aresample=48000,aformat=channel_layouts=stereo[m];"
    for i, (n, t, g) in enumerate(S):
        cmd += ["-i", f"{fx}{n}.flac"]; mix += f"[{i + 2}]aresample=48000,aformat=channel_layouts=stereo,volume={g * .35},adelay={round(t * 1000)}:all=1[s{i}];"
    mix += "[m]" + "".join(f"[s{i}]" for i in range(len(S))) + f"amix=inputs={len(S) + 1}:normalize=0:duration=first,alimiter=limit=0.8:level=0,afade=t=out:st={LEN - .06:.2f}:d=0.06[a]"
    subprocess.run(cmd + ["-filter_complex", mix, "-map", "0:v", "-map", "[a]", "-t", f"{N / FPS:.4f}", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-maxrate", "22M", "-bufsize", "30M", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out], check=True)


if __name__ == "__main__":
    main()
