"""Skin pattern for the snake, tile band for the tower, and the Snaker mark traced to a polygon."""
import json
import math
import os

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "textures")
os.makedirs(OUT, exist_ok=True)


def skin():
    W, H, k = 4096, 768, 1
    g, dark, belly = (38, 176, 92), (9, 92, 58), (240, 236, 200)
    im = Image.new("RGB", (W, H), g)
    d = ImageDraw.Draw(im)
    n, y = 21, H / 2
    step = W / n
    for i in range(n + 1):
        x = (i + .5) * step
        w, h = step * .37, H * .165
        d.polygon([(x - w, y), (x, y - h), (x + w, y), (x, y + h)], fill=dark)
        d.polygon([(x - w * .42, y), (x, y - h * .42), (x + w * .42, y), (x, y + h * .42)], fill=(250, 214, 92))
        for s in (-1, 1):                              # small side triangles
            cx, cy = x + step / 2, y + s * H * .205
            d.polygon([(cx - w * .5, cy), (cx + w * .5, cy), (cx, cy - s * H * .06)], fill=dark)
    b = int(H * .135)                                  # belly wraps the v=0/1 seam
    d.rectangle((0, 0, W, b), fill=belly)
    d.rectangle((0, H - b, W, H), fill=belly)
    for x in range(0, W, int(step / 4)):
        for y0, y1 in ((0, b), (H - b, H)):
            d.line((x, y0, x, y1), fill=(214, 206, 160), width=5)
    im.filter(ImageFilter.GaussianBlur(2.2)).save(os.path.join(OUT, "skin.png"))


def tiles():
    """Blue and white tile band, drawn from scratch in the style of Nabeul ceramics."""
    s = 256
    t = Image.new("RGB", (s * 4, s * 4), (243, 235, 221))
    d = ImageDraw.Draw(t)
    S = s * 4
    blue, clay, light = (15, 76, 138), (196, 98, 45), (92, 160, 206)
    c = S / 2
    d.rectangle((0, 0, S - 1, S - 1), outline=blue, width=26)
    for cx, cy in ((0, 0), (S, 0), (0, S), (S, S)):
        d.ellipse((cx - S * .30, cy - S * .30, cx + S * .30, cy + S * .30), fill=blue)
        d.ellipse((cx - S * .17, cy - S * .17, cx + S * .17, cy + S * .17), fill=light)
    pts = []
    for i in range(16):
        r = S * (.40 if i % 2 == 0 else .215)
        a = math.pi * i / 8
        pts.append((c + r * math.cos(a), c + r * math.sin(a)))
    d.polygon(pts, fill=blue)
    d.ellipse((c - S * .15, c - S * .15, c + S * .15, c + S * .15), fill=(243, 235, 221))
    d.ellipse((c - S * .085, c - S * .085, c + S * .085, c + S * .085), fill=clay)
    t.resize((s, s), Image.LANCZOS).save(os.path.join(OUT, "tile.png"))


def snaker_mark():
    src = os.path.join(ROOT, "..", "snaker", "public", "images", "snaker-mark.png")
    a = np.array(Image.open(src).convert("RGBA"))
    ink = (255 - a[..., :3].mean(-1)) * (a[..., 3] / 255.0)
    big = cv2.resize(ink.astype(np.float32), None, fx=10, fy=10, interpolation=cv2.INTER_CUBIC)
    big = cv2.GaussianBlur(big, (0, 0), 7)
    m = (big > big.max() * .5).astype(np.uint8)
    cs, hier = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    h, w = m.shape
    out = []
    for c in cs:
        if cv2.contourArea(c) < 900:
            continue
        p = c[:, 0, :].astype(float)
        n = max(40, len(p) // 22)
        k = np.linspace(0, len(p), n, endpoint=False).astype(int)
        ker = np.ones(15) / 15
        sm = np.stack([np.convolve(np.r_[p[-7:, i], p[:, i], p[:7, i]], ker, "valid") for i in range(2)], 1)
        out.append(((sm[k] - (w / 2, h / 2)) / h * (1, -1)).round(4).tolist())
    json.dump(out, open(os.path.join(OUT, "snaker_mark.json"), "w"))
    print("snaker mark:", len(out), "contours")


skin(); tiles(); snaker_mark()
