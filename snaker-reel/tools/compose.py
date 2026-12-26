"""Upscale the rendered frames, add captions, depth blur and grade, and mux the sound.
Usage: python3 compose.py FRAMES_DIR SOUND.wav OUT.mp4 [VOICE_TIMING.json]"""
import json
import math
import multiprocessing as mp
import os
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from timeline import CAP, DEFLATE, DURATION, FPS, GROW, LANG, LETTERS, NFRAMES, SIGN, VOICE, clamp, ease, spring

cv2.setNumThreads(1)                                         # before any cv2 call: its thread pool does not survive a fork
W, H = 1080, 1920
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = os.path.join(ROOT, "assets", "fonts", "SchibstedGroteskwght800.ttf")
frames, sound, out = sys.argv[1:4]
timing = json.load(open(sys.argv[4])) if len(sys.argv) > 4 else {}
WHITE, RED, YEL = (255, 252, 244), (255, 84, 66), (255, 211, 63)

# block: (first voice line, last voice line, hide time, top y, [(text, size, colour)], options)
BLOCKS = {"en": [
    (0, 0, 2.80, 236, [("Snaker! I don't want", 66, WHITE), ("my brand looking", 98, WHITE), ("cheap", 128, RED)], {"ghost": True}),
    (1, 1, 3.92, 330, [("So, please:", 112, WHITE)], {}),
    (2, 2, 5.98, 290, [("Pick", 70, WHITE), ("one font.", 128, WHITE)], {}),
    (3, 3, 8.34, 290, [("Two colors.", 124, WHITE), ("Not seven.", 76, WHITE)], {}),
    (4, 4, 10.54, 300, [("Test your logo", 118, WHITE), ("small.", 56, WHITE)], {}),
    (5, 5, 12.98, 290, [("Never write", 70, WHITE), ("\u201cDM for price.\u201d", 112, WHITE)], {}),
    (6, 6, 15.20, 290, [("Put captions", 122, WHITE), ("on every reel.", 76, WHITE)], {}),
    (7, 7, 17.54, 262, [("And keep the", 62, WHITE), ("same look,", 126, WHITE), ("everywhere.", 76, WHITE)], {}),
    (8, 8, 19.10, 290, [("And most", 70, WHITE), ("importantly,", 122, WHITE)], {}),
    (9, 9, 21.20, 214, [("make the logo", 72, WHITE), ("BIGGER.", 118, YEL)], {"grow": 1}),
    (10, 10, 22.84, 290, [("Kidding.", 124, WHITE), ("Please don\u2019t.", 76, WHITE)], {}),
    (12, 12, 26.34, 500, [("Design and video,", 64, WHITE), ("without the cheap look.", 64, WHITE)], {}),
    (13, 13, 99, 560, [("Comment", 150, WHITE)], {}),
    (14, 14, 99, 1330, [("and I\u2019ll send you", 62, WHITE), ("the full checklist", 100, WHITE), ("6 of 20 shown here", 50, YEL)], {}),
], "tn": [
    (0, 0, 2.80, 236, [("Snaker! Ma n7ebbech", 66, WHITE), ("el brand mte3i yodhher", 82, WHITE), ("r5is", 132, RED)], {"ghost": True}),
    (1, 1, 3.96, 330, [("Y3aychek:", 112, WHITE)], {}),
    (2, 2, 6.02, 290, [("A5tar", 70, WHITE), ("5att wa7ed.", 128, WHITE)], {}),
    (3, 3, 8.40, 290, [("Zouz alwen.", 124, WHITE), ("Mouch sab3a.", 76, WHITE)], {}),
    (4, 4, 10.60, 300, [("Jarreb el logo", 118, WHITE), ("s8ir.", 56, WHITE)], {}),
    (5, 5, 13.04, 290, [("3omrek ma tekteb", 70, WHITE), ("\u201cEs-soum fel DM.\u201d", 100, WHITE)], {}),
    (6, 6, 15.28, 290, [("7ott captions", 118, WHITE), ("fi kol reel.", 76, WHITE)], {}),
    (7, 7, 17.62, 262, [("W 5alli", 62, WHITE), ("nafs el look,", 124, WHITE), ("fi kol blasa.", 76, WHITE)], {}),
    (8, 8, 19.10, 290, [("W ahamm", 70, WHITE), ("7aja,", 122, WHITE)], {}),
    (9, 9, 21.20, 214, [("kabber", 72, WHITE), ("EL LOGO!", 118, YEL)], {"grow": 1}),
    (10, 10, 23.10, 290, [("Nfadlek.", 124, WHITE), ("Barbi la.", 76, WHITE)], {}),
    (12, 12, 26.34, 500, [("Tasmim w video,", 64, WHITE), ("men 8ir el look er-r5is.", 64, WHITE)], {}),
    (13, 13, 99, 560, [("Ekteb", 150, WHITE)], {}),
    (14, 14, 99, 1330, [("fi commentaire, w nab3athlek", 58, WHITE), ("el lista kemla", 100, WHITE), ("6 men 20 houni", 50, YEL)], {}),
]}[LANG]


def sprite(word, size, colour):
    f = ImageFont.truetype(FONT, size)
    l, t, r, b = f.getbbox(word)
    pad = 46
    im = Image.new("L", (int(f.getlength(word)) + 2 * pad, int(size * 1.25) + 2 * pad), 0)
    ImageDraw.Draw(im).text((pad, pad), word, font=f, fill=255)
    a = np.asarray(im, np.float32) / 255
    sh = cv2.GaussianBlur(a, (0, 0), 14) * .62 + cv2.GaussianBlur(a, (0, 0), 4) * .30     # soft shadow
    return a, np.clip(sh, 0, .85), np.array(colour, np.float32), pad


def layout():
    items = []
    for first, last, hide, top, lines, opt in BLOCKS:
        words = [(w, s, c, li) for li, (txt, s, c) in enumerate(lines) for w in txt.split(" ")]
        spoken = [w for w in words if not (first == 14 and w[3] == 2)]
        a = VOICE[first][0]
        b = timing.get(str(last), {}).get("end", a + .062 * sum(len(w[0]) + 1 for w in spoken))
        a = timing.get(str(first), {}).get("start", a)
        tot = sum(len(w[0]) + 1 for w in spoken)
        said = timing.get(str(first), {}).get("words", [])        # real time of each spoken word, when known
        slot, seen = [], 0                                        # "el" and "w" are part of the next word when spoken
        for w in spoken:
            slot.append(seen)
            seen += w[0].lower() not in ("el", "w")
        if said and seen > len(said):
            sys.exit(f"captions of line {first} have more words than the voice: {[w[0] for w in spoken]}")
        k = 0
        n, y, li0, rows = 0, top, None, {}
        for txt, s, c in lines:
            rows[len(rows)] = y
            y += int(s * 1.10)
        for li, (txt, s, c) in enumerate(lines):
            f = ImageFont.truetype(FONT, s)
            sp = f.getlength(" ") * .92
            wid = sum(f.getlength(w) for w in txt.split(" ")) + sp * (len(txt.split(" ")) - 1)
            assert wid < W * .90, (txt, wid)
            x = (W - wid) / 2
            for w in txt.split(" "):
                if first == 14 and li == 2:
                    t = 29.15
                else:
                    t = said[slot[k]] - .04 if said else a + (b - a) * n / tot * .96 - .04
                    k += 1
                    n += len(w) + 1
                items.append(dict(spr=sprite(w, s, c), x=x, y=rows[li], t=t, hide=hide, opt=opt, size=s, word=w,
                                  ghost=opt.get("ghost"), red=c == RED, yellow=c == YEL))
                x += f.getlength(w) + sp
    return items


def blend(img, spr, x, y, alpha, blur=0.0, scale=1.0):
    a, sh, col, pad = spr
    if scale != 1.0:
        a2 = cv2.resize(a, None, fx=scale, fy=scale, interpolation=cv2.INTER_LINEAR)
        s2 = cv2.resize(sh, None, fx=scale, fy=scale, interpolation=cv2.INTER_LINEAR)
        cx, cy = x - pad + a.shape[1] / 2, y - pad + a.shape[0] / 2
        a, sh, x0, y0 = a2, s2, int(cx - a2.shape[1] / 2), int(cy - a2.shape[0] / 2)
    else:
        x0, y0 = int(round(x - pad)), int(round(y - pad))
    if blur > .3:
        a, sh = cv2.GaussianBlur(a, (0, 0), blur), cv2.GaussianBlur(sh, (0, 0), blur)
    h, w = a.shape
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if X1 <= X0 or Y1 <= Y0:
        return
    a, sh = a[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0, None] * alpha, sh[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0, None] * alpha
    r = img[Y0:Y1, X0:X1]
    r *= 1 - sh * .80
    r *= 1 - a
    r += a * col


yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
xx = np.linspace(-1, 1, W, dtype=np.float32)[None, :, None]
VIG = 1 - .16 * np.clip((xx ** 2 + (2 * yy - 1) ** 2) - .55, 0, 1.4)
TOP = int(H * .42)
mask = np.clip((.385 - yy[:TOP]) / .16, 0, 1)
mask = mask * mask * (3 - 2 * mask)
rng = np.random.default_rng(3)
grain = [cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), .8)[..., None] * 2.6 for _ in range(5)]


def grade(x):
    x = np.clip(x / 255.0, 0, 1)
    x = x + .10 * (x - .5) * (1 - np.abs(2 * x - 1)) * 2       # gentle contrast
    l = x.mean(-1, keepdims=True)
    return np.clip(l + (x - l) * 1.10, 0, 1) * 255


ITEMS = layout()


def frame(i):
    t = i / FPS
    j = next(j for j in range(i, -1, -1) if os.path.exists(os.path.join(frames, f"f_{j:04d}.jpg")))    # hold the last frame if one is missing
    src = cv2.cvtColor(cv2.imread(os.path.join(frames, f"f_{j:04d}.jpg")), cv2.COLOR_BGR2RGB)
    img = cv2.resize(src, (W, H), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
    soft = cv2.GaussianBlur(img, (0, 0), 1.6)
    img += .45 * (img - soft)                                # bring back edge contrast lost in the upscale
    k = 1 - ease((t - 17.9) / .4)                            # tower shots: upper floor falls out of focus
    if k > 0:
        top = img[:TOP]
        b = cv2.resize(cv2.GaussianBlur(cv2.resize(top, (W // 4, TOP // 4), interpolation=cv2.INTER_AREA), (0, 0), 3.2), (W, TOP))
        m = mask * k
        img[:TOP] = (top * (1 - m) + b * m) * (1 - .42 * m)
    else:
        img[:TOP] *= 1 - .16 * mask
    img = grade(img * VIG)
    for it in ITEMS:
        t0, hide = it["t"], it["hide"]
        if t > hide + .16:
            continue
        u = ease((t - t0) / .20, "out")
        fade = 1 - clamp((t - hide) / .14)
        if it["ghost"]:                                       # hook: readable from the very first frame
            a = 1.0 if it["red"] else .46 + .54 * u
            blend(img, it["spr"], it["x"], it["y"], a * fade)
            continue
        if t < t0:
            continue
        sc = 1.0
        if it["opt"].get("grow") and it["yellow"]:
            sc = 1 + .16 * spring(t, GROW[1], 3, 8) + .26 * spring(t, GROW[2], 3, 7)
        wide = it["spr"][0].shape[1] / 2 - it["spr"][3]
        x = it["x"] + (it["x"] + wide - W / 2) * (sc - 1)         # a growing line spreads from its centre
        blend(img, it["spr"], x, it["y"] + 16 * (1 - u) + (22 * (sc - 1) * 2), u * fade, 9 * (1 - u) + 5 * (1 - fade), sc)
    img = img + grain[i % 5]
    return np.clip(img, 0, 255).astype(np.uint8).tobytes()


def main():
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", sound, "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-profile:v", "high",
           "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-vf", "scale=out_color_matrix=bt709",
           "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-t", f"{DURATION}", out]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with mp.get_context("fork").Pool(int(os.environ.get("JOBS", os.cpu_count()))) as pool:
        for data in pool.imap(frame, range(NFRAMES), 4):
            ff.stdin.write(data)
    ff.stdin.close()
    sys.exit(ff.wait())


if __name__ == "__main__":
    main()
