"""Skin pattern for the snake, tile band for the tower, and the Snaker mark traced to a polygon."""
import json
import math
import os
import re
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from shapely.geometry import LineString, Point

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
    """The Snaker logo (the S of favicon.svg), read straight from the SVG: the stroked path plus the head dot.
    Units: the icon square is 1 x 1, centred on 0, z up."""
    svg = open(os.path.join(ROOT, "..", "snaker", "public", "favicon.svg")).read()
    size = float(re.search(r'viewBox="0 0 ([\d.]+)', svg)[1])
    width = float(re.search(r'stroke-width="([\d.]+)"', svg)[1])
    tok = re.findall(r"[Mcs]|-?\d*\.?\d+", re.search(r' d="([^"]+)"', svg)[1])
    cur, last, cmd, pts, i = np.zeros(2), np.zeros(2), "", [], 0
    while i < len(tok):
        if tok[i] in "Mcs":
            cmd, i = tok[i], i + 1
        n = {"M": 2, "c": 6, "s": 4}[cmd]
        v = np.array(tok[i:i + n], float).reshape(-1, 2)
        i += n
        if cmd == "M":
            cur = last = v[0]
            continue
        c1 = cur + v[0] if cmd == "c" else 2 * cur - last
        c2, end = cur + v[-2], cur + v[-1]
        t = np.linspace(0, 1, 40)[:, None]
        pts += list((1 - t) ** 3 * cur + 3 * (1 - t) ** 2 * t * c1 + 3 * (1 - t) * t ** 2 * c2 + t ** 3 * end)
        cur, last = end, c2
    cx, cy, r = (float(re.search(rf'<circle[^>]* {k}="([\d.]+)"', svg)[1]) for k in ("cx", "cy", "r"))
    s = LineString(pts).buffer(width / 2, quad_segs=24).union(Point(cx, cy).buffer(r, quad_segs=24)).simplify(.01)
    out = [[[round(x / size - .5, 5), round(.5 - y / size, 5)] for x, y in ring.coords[:-1]] for ring in (s.exterior, *s.interiors)]
    json.dump(out, open(os.path.join(OUT, "snaker_mark.json"), "w"))
    print("snaker mark:", [len(o) for o in out])


if __name__ == "__main__":
    if "mark" not in sys.argv:
        skin(); tiles()
    snaker_mark()
