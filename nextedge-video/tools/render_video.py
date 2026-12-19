#!/usr/bin/env python3
"""Render the NEXT EDGE "brand system" reel: 1080x1920, 30 fps, ~6.6 s.

Format (reverse-engineered from a reference brand-identity reel):
  * The badge is locked at the exact centre of the screen in every shot,
    always at the same size. Only the context around it changes.
  * 18 shots cut hard on a decelerating tick track: a 1-second flash preview
    (1-4 frames per shot), then the same shots slow down from 4 to 19 frames.
  * Light and dark shots alternate; the last shot equals the first, so the
    reel loops seamlessly.

Usage: python3 render_video.py <out_dir>
Needs: numpy, opencv-python-headless, pillow, ffmpeg (with libx264).
"""
import json
import math
import os
import subprocess
import sys
import wave
from functools import lru_cache

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
FONT_DIR = os.environ.get("NE_FONT_DIR", "/usr/share/fonts/opentype/inter")

W, H, FPS = 1080, 1920, 30
CX, CY = W // 2, H // 2

# Brand palette (monochrome, taken from the logo itself).
INK = (14, 14, 14)
NIGHT = (17, 17, 17)
BONE = (242, 242, 238)
PAPER = (236, 236, 232)
CONCRETE = (140, 140, 136)
GREY = (125, 125, 121)
WHITE = (252, 252, 250)

# --------------------------------------------------------------------------
# Logo (vector)
# --------------------------------------------------------------------------
VEC = json.load(open(os.path.join(ASSETS, "logo_vector.json")))
LW, LH = VEC["width"], VEC["height"]
POLYS = [(p["depth"], np.array(p["pts"], np.float64)) for p in VEC["polygons"]]

BADGE_W = 168
BADGE_S = BADGE_W / LW
BADGE_H = int(math.ceil(LH * BADGE_S))
BADGE_X, BADGE_Y = CX - BADGE_W // 2, int(round(CY - LH * BADGE_S / 2))

# Letter boxes in vector coordinates (logo cropped to its outer frame).
LETTER_BOX = {"N": (86, 87, 355, 509), "E": (381, 87, 607, 509),
              "X": (87, 547, 355, 969), "T": (381, 547, 621, 969)}


def letter_polys(name):
    x0, y0, x1, y1 = LETTER_BOX[name]
    out = []
    for d, pts in POLYS:
        cx, cy = pts.mean(0)
        if d >= 2 and x0 - 4 <= cx <= x1 + 4 and y0 - 4 <= cy <= y1 + 4:
            out.append((d - 2, pts))
    return out


def letter_center(name):
    x0, y0, x1, y1 = LETTER_BOX[name]
    return np.array([(x0 + x1) / 2, (y0 + y1) / 2])


def fill_polys(size, polys, xf, ss=4):
    """Rasterise nested polygons (even depth fills, odd depth cuts a hole)."""
    w, h = size
    m = Image.new("L", (w * ss, h * ss), 0)
    d = ImageDraw.Draw(m)
    for depth, pts in sorted(polys, key=lambda t: t[0]):
        q = xf(pts) * ss
        d.polygon([tuple(p) for p in q], fill=255 if depth % 2 == 0 else 0)
    return m.reduce(ss)


@lru_cache(None)
def badge(variant):
    """The centre anchor. Variants: white, ink, solid (label), ghost."""
    margin = round(BADGE_W * 0.06) if variant == "solid" else 0
    size = (BADGE_W + 2 * margin, BADGE_H + 2 * margin)
    mask = fill_polys(size, POLYS, lambda p: p * BADGE_S + margin)
    art = {"white": BONE, "ink": INK, "solid": BONE, "ghost": (132, 132, 128)}[variant]
    base = Image.new("RGBA", size, INK + (255,) if variant == "solid" else (0, 0, 0, 0))
    layer = Image.new("RGBA", size, art + (255,))
    layer.putalpha(mask)
    base.alpha_composite(layer)
    return base, (BADGE_X - margin, BADGE_Y - margin)


def put_badge(img, variant):
    b, xy = badge(variant)
    img.paste(b, xy, b)


def put_badge_np(arr, variant):
    b, (x, y) = badge(variant)
    a = np.asarray(b).astype(np.float32)
    h, w = a.shape[:2]
    al = a[..., 3:4] / 255.0
    roi = arr[y:y + h, x:x + w].astype(np.float32)
    arr[y:y + h, x:x + w] = (roi * (1 - al) + a[..., :3] * al + 0.5).astype(np.uint8)
    return arr


# --------------------------------------------------------------------------
# Drawing helpers
# --------------------------------------------------------------------------
@lru_cache(None)
def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name + ".otf"), size)


def text(d, xy, s, f, fill, anchor="lm", tracking=0.0):
    if not tracking:
        d.text(xy, s, font=f, fill=fill, anchor=anchor)
        return
    total = sum(f.getlength(ch) for ch in s) + tracking * (len(s) - 1)
    x, y = xy
    if anchor[0] == "m":
        x -= total / 2
    elif anchor[0] == "r":
        x -= total
    for ch in s:
        d.text((x, y), ch, font=f, fill=fill, anchor="l" + anchor[1])
        x += f.getlength(ch) + tracking


def aa_mask(size, draw_fn, ss=4):
    m = Image.new("L", (size[0] * ss, size[1] * ss), 0)
    draw_fn(ImageDraw.Draw(m), ss)
    return m.reduce(ss)


def rrect(img, box, r, fill, outline=None, width=0):
    x0, y0, x1, y1 = box
    bx0, by0 = int(math.floor(x0)) - 2, int(math.floor(y0)) - 2
    bx1, by1 = int(math.ceil(x1)) + 2, int(math.ceil(y1)) + 2
    size = (bx1 - bx0, by1 - by0)

    def shape(inset):
        return aa_mask(size, lambda d, s: d.rounded_rectangle(
            [((x0 - bx0) + inset) * s, ((y0 - by0) + inset) * s,
             ((x1 - bx0) - inset) * s, ((y1 - by0) - inset) * s],
            radius=max(r - inset, 0) * s, fill=255))

    outer = shape(0)
    if outline is not None and width:
        img.paste(outline, (bx0, by0), outer)
        inner = shape(width)
        img.paste(fill, (bx0, by0), inner)
    else:
        img.paste(fill, (bx0, by0), outer)


def shadow(img, box, r, offset=(0, 18), blur=28, opacity=0.25):
    m = Image.new("L", img.size, 0)
    x0, y0, x1, y1 = box
    ImageDraw.Draw(m).rounded_rectangle(
        [x0 + offset[0], y0 + offset[1], x1 + offset[0], y1 + offset[1]],
        radius=r, fill=int(255 * opacity))
    m = m.filter(ImageFilter.GaussianBlur(blur))
    img.paste((0, 0, 0), (0, 0), m)


def circle(img, c, r, fill):
    x, y = c
    box = (int(x - r) - 2, int(y - r) - 2)
    size = (int(2 * r) + 5, int(2 * r) + 5)
    m = aa_mask(size, lambda d, s: d.ellipse(
        [(x - r - box[0]) * s, (y - r - box[1]) * s,
         (x + r - box[0]) * s, (y + r - box[1]) * s], fill=255))
    img.paste(fill, box, m)


def vgradient(c0, c1, y0=0, y1=H):
    t = np.clip((np.arange(H) - y0) / float(y1 - y0), 0, 1)[:, None, None]
    col = np.array(c0, np.float32) * (1 - t) + np.array(c1, np.float32) * t
    return np.broadcast_to(col, (H, W, 3)).astype(np.float32).copy()


def radial(cx, cy, r):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    return np.exp(-(((xx - cx) ** 2 + (yy - cy) ** 2) / (r * r)))[..., None]


def to_img(arr):
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def to_np(img):
    return np.asarray(img.convert("RGB")).copy()


# Line icons drawn in a unit box -------------------------------------------
ICONS = {
    "tee": [[(.30, .12), (.42, .12), (.50, .22), (.58, .12), (.70, .12), (.95, .32),
             (.84, .47), (.75, .41), (.75, .92), (.25, .92), (.25, .41), (.16, .47),
             (.05, .32), (.30, .12)]],
    "hoodie": [[(.32, .20), (.68, .20), (.92, .48), (.90, .86), (.79, .86), (.79, .95),
                (.21, .95), (.21, .86), (.10, .86), (.08, .48), (.32, .20)],
               [(.32, .20), (.36, .06), (.64, .06), (.68, .20)],
               [(.36, .66), (.64, .66)]],
    "cap": [[(.08, .70), (.14, .44), (.30, .28), (.48, .24), (.64, .30), (.74, .46),
             (.76, .70), (.08, .70)], [(.62, .70), (.97, .76), (.62, .80)]],
    "sneaker": [[(.04, .78), (.04, .46), (.28, .46), (.44, .30), (.58, .34), (.70, .54),
                 (.94, .60), (.96, .78), (.04, .78)], [(.04, .70), (.96, .70)]],
    "tag": [[(.30, .06), (.70, .06), (.86, .26), (.86, .95), (.14, .95), (.14, .26),
             (.30, .06)]],
    "hanger": [[(.50, .36), (.95, .80), (.05, .80), (.50, .36)],
               [(.50, .36), (.50, .26), (.58, .20), (.58, .10), (.50, .05), (.42, .10)]],
}


def icon(img, name, c, size, color, width):
    x0, y0 = c[0] - size / 2, c[1] - size / 2
    pad = width * 2
    box = (int(x0 - pad), int(y0 - pad))
    dim = (int(size + 2 * pad) + 2, int(size + 2 * pad) + 2)

    def draw(d, s):
        for line in ICONS[name]:
            pts = [((x0 - box[0] + px * size) * s, (y0 - box[1] + py * size) * s)
                   for px, py in line]
            d.line(pts, fill=255, width=int(width * s), joint="curve")
        if name == "tag":
            r = size * 0.06
            cx, cy = (x0 - box[0] + .5 * size) * s, (y0 - box[1] + .24 * size) * s
            d.ellipse([cx - r * s, cy - r * s, cx + r * s, cy + r * s],
                      outline=255, width=int(width * s))

    img.paste(color, box, aa_mask(dim, draw))


# --------------------------------------------------------------------------
# Motion helper
# --------------------------------------------------------------------------
def drift(plate, u, dx=0.0, dy=0.0, z0=1.0, z1=1.0):
    z = z0 + (z1 - z0) * u
    tx, ty = dx * u, dy * u
    if z == 1.0 and tx == 0 and ty == 0:
        return plate.copy()
    m = np.float32([[z, 0, (1 - z) * CX + tx], [0, z, (1 - z) * CY + ty]])
    return cv2.warpAffine(plate, m, (W, H), flags=cv2.INTER_CUBIC,
                          borderMode=cv2.BORDER_REPLICATE)


# --------------------------------------------------------------------------
# Shots. Each plate is drawn once; frame(u) adds the micro-motion (u: 0..1).
# --------------------------------------------------------------------------
@lru_cache(None)
def plate_toolbar():
    img = Image.new("RGB", (W, H), NIGHT)
    d = ImageDraw.Draw(img)
    text(d, (CX, BADGE_Y - 62), "DROP  /  WEAR  /  REPEAT", font("Inter-Medium", 25),
         (210, 210, 206), anchor="mm", tracking=1.5)
    names = {-3: "tag", -2: "cap", -1: "hanger", 1: "tee", 2: "hoodie", 3: "sneaker"}
    for k, n in names.items():
        icon(img, n, (CX + 172 * k, CY), 66, GREY, 3.6)
    return to_np(img)


def shot_toolbar(u):
    return put_badge_np(plate_toolbar(), "white")


@lru_cache(None)
def plate_window():
    img = Image.new("RGB", (W, H), (19, 19, 18))
    box = (BADGE_X - 40, 560, 1160, 1500)
    shadow(img, box, 30, offset=(0, 30), blur=40, opacity=0.5)
    rrect(img, box, 30, (26, 26, 25), outline=(46, 46, 44), width=2)
    d = ImageDraw.Draw(img)
    for i, col in enumerate([(237, 94, 80), (242, 186, 60), (96, 190, 90)]):
        circle(img, (box[0] + 34 + 24 * i, 602), 7, col)
    d.line([(box[0] + 2, 640), (W, 640)], fill=(40, 40, 38), width=2)
    text(d, (BADGE_X - 4, BADGE_Y + BADGE_H + 72), "NEXT EDGE",
         font("InterDisplay-Bold", 84), (244, 244, 240), anchor="ls")
    text(d, (BADGE_X, BADGE_Y + BADGE_H + 128), "Streetwear  ·  Sousse, Tunisia",
         font("Inter-Medium", 30), (150, 150, 146), anchor="ls")
    cur = np.array([(0, 0), (0, 38), (10, 29), (17, 45), (24, 42), (17, 27), (30, 27)],
                   np.float32) * 1.15 + (842, 742)
    m = aa_mask((W, H), lambda dd, s: dd.polygon([tuple(p * s) for p in cur], fill=255), ss=2)
    img.paste((10, 10, 10), (0, 0), m.filter(ImageFilter.MaxFilter(5)))
    img.paste((236, 236, 232), (0, 0), m)
    return to_np(img)


def shot_window(u):
    return put_badge_np(drift(plate_window(), u, dx=-12), "white")


@lru_cache(None)
def plate_extrude():
    ss = 2
    bg = vgradient((9, 10, 9), (16, 16, 15))
    img = Image.new("RGB", (W * ss, H * ss), (12, 12, 11))
    d = ImageDraw.Draw(img)
    polys = letter_polys("N")
    c = letter_center("N")
    k, a = 3.25, math.radians(-14)
    rot = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])

    def xf(p):
        return ((p - c) @ rot.T) * k + (CX + 10, CY)

    outer = [pts for dep, pts in polys if dep == 0]
    layers, step = 30, np.array([-3.4, 7.6])
    for i in range(layers, 0, -1):
        for pts in outer:
            q = (xf(pts) + step * i) * ss
            d.polygon([tuple(p) for p in q], fill=(17, 17, 16), outline=(112, 112, 108), width=2)
    face = fill_polys((W * ss, H * ss), polys, lambda p: xf(p) * ss, ss=1)
    img.paste((48, 48, 46), (0, 0), face)
    for pts in outer:
        q = xf(pts) * ss
        d.line([tuple(p) for p in np.vstack([q, q[:1]])], fill=(178, 178, 174), width=3)
    arr = np.asarray(img.resize((W, H), Image.LANCZOS)).astype(np.float32)
    facemask = np.asarray(face.resize((W, H), Image.LANCZOS)).astype(np.float32)[..., None] / 255
    arr = arr * (1 - 0.62 * radial(CX, CY, 300) * facemask)
    bgmask = (arr.sum(2, keepdims=True) < 40).astype(np.float32)
    arr = arr * (1 - bgmask) + bg * bgmask
    arr *= 1 - 0.45 * (1 - radial(CX, CY, 1100))
    return np.clip(arr, 0, 255).astype(np.uint8)


def shot_extrude(u):
    return put_badge_np(drift(plate_extrude(), u, z0=1.0, z1=1.03), "white")


@lru_cache(None)
def plate_label():
    img = Image.new("RGB", (W, H), (244, 244, 241))
    b, (x, y) = badge("solid")
    shadow(img, (x, y, x + b.width, y + b.height), 4, offset=(0, 22), blur=26, opacity=0.32)
    put_badge(img, "solid")
    d = ImageDraw.Draw(img)
    text(d, (x - 52, CY), "NEXT EDGE", font("Inter-SemiBold", 30), (24, 24, 24), anchor="rm",
         tracking=1)
    text(d, (x + b.width + 52, CY - 20), "Woven label", font("Inter-Medium", 26), (70, 70, 68))
    text(d, (x + b.width + 52, CY + 20), "Neck tag", font("Inter-Medium", 26), (120, 120, 116))
    return to_np(img)


def shot_label(u):
    return plate_label().copy()


@lru_cache(None)
def plate_tags():
    BW_, BH_ = 1800, 2700
    ox, oy = (BW_ - W) // 2, (BH_ - H) // 2
    img = Image.new("RGB", (BW_, BH_), (12, 12, 12))
    tw, th, px, py = 236, 372, 266, 410
    glyphs = ["S", "M", "L", "XL", "TN", "01", "//", "NE", "XT", "02", "→", "+", "XXL", "★"]
    rng = np.random.default_rng(3)
    d = ImageDraw.Draw(img)
    for row in range(-3, 4):
        for col in range(-3, 4):
            cx, cy = ox + CX + col * px, oy + CY + row * py
            box = (cx - tw / 2, cy - th / 2, cx + tw / 2, cy + th / 2)
            centre = row == 0 and col == 0
            side = (150, 150, 146) if centre else (8, 8, 8)
            rrect(img, (box[0], box[1] + 14, box[2], box[3] + 14), 26, side)
            top = (230, 230, 226) if centre else (38, 38, 37)
            rrect(img, box, 26, top, outline=(250, 250, 248) if centre else (58, 58, 56), width=2)
            circle(img, (cx, box[1] + 22), 9, (150, 150, 146) if centre else (12, 12, 12))
            if not centre:
                g = glyphs[rng.integers(len(glyphs))]
                text(d, (cx, cy + 6), g, font("Inter-SemiBold", 66), (104, 104, 100), anchor="mm")
    b, _ = badge("ink")
    img.paste(b, (ox + BADGE_X, oy + BADGE_Y), b)
    arr = np.asarray(img)
    src = np.float32([[ox, oy], [ox + W, oy], [ox + W, oy + H], [ox, oy + H]])
    a = math.radians(-9)
    corners = np.float32([[-CX, -CY], [CX, -CY], [CX, CY], [-CX, CY]])
    corners[:2, 0] *= 0.93  # perspective: far (top) edge narrower
    rot = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]], np.float32)
    dst = corners @ rot.T * 1.04 + (CX, CY)
    hm = cv2.getPerspectiveTransform(src, dst.astype(np.float32))
    c = cv2.perspectiveTransform(np.float32([[[ox + CX, oy + CY]]]), hm)[0, 0]
    dst += (CX, CY) - c
    hm = cv2.getPerspectiveTransform(src, dst.astype(np.float32))
    out = cv2.warpPerspective(arr, hm, (W, H), flags=cv2.INTER_LANCZOS4,
                              borderMode=cv2.BORDER_CONSTANT, borderValue=(12, 12, 12))
    return out


def shot_tags(u):
    return drift(plate_tags(), u, z0=1.0, z1=1.012)


@lru_cache(None)
def plate_pill():
    img = Image.new("RGB", (W, H), (236, 236, 232))
    box = (BADGE_X - 50, CY - 180, 1200, CY + 180)
    rrect(img, box, 44, (222, 222, 217))
    d = ImageDraw.Draw(img)
    circle(img, (box[0] + 24, box[1] - 42), 7, (220, 50, 40))
    text(d, (box[0] + 42, box[1] - 42), "DROP 01  —  LIVE", font("Inter-SemiBold", 22),
         (70, 70, 68), tracking=1)
    lx = BADGE_X + BADGE_W + 44
    d.line([(lx, CY - 90), (lx, CY + 90)], fill=(188, 188, 184), width=2)
    text(d, (lx + 34, CY - 26), "NEXT EDGE", font("InterDisplay-Bold", 52), INK)
    text(d, (lx + 36, CY + 38), "Streetwear · Sousse", font("Inter-Medium", 28), (112, 112, 108))
    return to_np(img)


def shot_pill(u):
    return put_badge_np(plate_pill(), "ink")


@lru_cache(None)
def plate_giant():
    bg = Image.new("RGB", (W, H), (16, 16, 15))
    polys = letter_polys("X")
    c = letter_center("X")
    m = fill_polys((W, H), polys, lambda p: (p - c) * 6.2 + (CX, CY), ss=2)
    bg.paste((36, 36, 34), (0, 0), m)
    return to_np(bg)


def shot_giant(u):
    return put_badge_np(drift(plate_giant(), u, z0=1.0, z1=1.02), "white")


@lru_cache(None)
def plate_menu():
    arr = np.full((H, W, 3), (243, 243, 240), np.float32)
    arr *= 1 - 0.05 * radial(760, 1180, 520)
    img = to_img(arr)
    box = (BADGE_X - 46, CY - 205, BADGE_X + BADGE_W + 46, CY + 205)
    shadow(img, box, 130, offset=(0, 26), blur=34, opacity=0.14)
    rrect(img, box, 130, WHITE)
    for sx in (box[0] - 38, box[2] + 38):
        for dy in (-20, 0, 20):
            circle(img, (sx, CY + dy), 4.5, (60, 60, 58))
    d = ImageDraw.Draw(img)
    f = font("Inter-Medium", 26)
    items = [("plus", "Add to cart"), ("ruler", "Size guide"), ("arrow", "Share drop")]
    for i, (ic, label) in enumerate(items):
        y = box[1] - 300 + i * 92
        wdt = 22 + 22 + 14 + f.getlength(label) + 26
        cb = (box[0], y - 32, box[0] + wdt, y + 32)
        shadow(img, cb, 32, offset=(0, 6), blur=10, opacity=0.08)
        rrect(img, cb, 32, WHITE)
        ix, col = box[0] + 33, (50, 50, 48)
        if ic == "plus":
            d.line([(ix - 9, y), (ix + 9, y)], fill=col, width=3)
            d.line([(ix, y - 9), (ix, y + 9)], fill=col, width=3)
        elif ic == "ruler":
            d.rectangle([ix - 11, y - 6, ix + 11, y + 6], outline=col, width=2)
            for t in (-5, 0, 5):
                d.line([(ix + t, y - 6), (ix + t, y - 1)], fill=col, width=2)
        else:
            d.line([(ix - 8, y + 8), (ix + 8, y - 8)], fill=col, width=3)
            d.line([(ix - 1, y - 8), (ix + 8, y - 8), (ix + 8, y + 1)], fill=col, width=3)
        text(d, (box[0] + 58, y + 1), label, f, (40, 40, 38))
    return to_np(img)


def shot_menu(u):
    return put_badge_np(plate_menu(), "ink")


@lru_cache(None)
def plate_segment():
    arr = vgradient((13, 13, 13), (150, 150, 146), y0=1000, y1=H)
    img = to_img(arr)
    tw, th = 244, 384
    cont = (-120, CY - th / 2 - 26, BADGE_X + BADGE_W / 2 + tw / 2 + 26, CY + th / 2 + 26)
    rrect(img, cont, 56, (36, 36, 35), outline=(56, 56, 54), width=2)
    xs = [CX - 2 * (tw + 20), CX - (tw + 20), CX]
    fills = [(236, 236, 232), (188, 188, 184), INK]
    for x, fc in zip(xs, fills):
        rrect(img, (x - tw / 2, CY - th / 2, x + tw / 2, CY + th / 2), 38, fc)
    d = ImageDraw.Draw(img)
    text(d, (xs[1], CY + 4), "Aa", font("InterDisplay-Bold", 124), INK, anchor="mm")
    icon(img, "hanger", (xs[0] + 40, CY), 110, INK, 6)
    return to_np(img)


def shot_segment(u):
    return put_badge_np(plate_segment(), "white")


@lru_cache(None)
def plate_palette():
    img = Image.new("RGB", (W, H), (240, 240, 236))
    rrect(img, (-80, -80, 178, 204), 44, CONCRETE)
    rrect(img, (900, 1716, 1160, 2000), 44, INK)
    d = ImageDraw.Draw(img)
    text(d, (212, 140), "Concrete", font("Inter-SemiBold", 25), (24, 24, 24))
    text(d, (212, 176), "#8C8C88", font("Inter-Medium", 22), (110, 110, 106))
    text(d, (866, 1772), "Ink", font("Inter-SemiBold", 25), (24, 24, 24), anchor="rm")
    text(d, (866, 1808), "#0E0E0E", font("Inter-Medium", 22), (110, 110, 106), anchor="rm")
    b, (x, y) = badge("solid")
    shadow(img, (x, y, x + b.width, y + b.height), 4, offset=(0, 22), blur=26, opacity=0.32)
    put_badge(img, "solid")
    return to_np(img)


def shot_palette(u):
    return plate_palette().copy()


@lru_cache(None)
def plate_sidebar():
    img = Image.new("RGB", (W, H), (14, 15, 14))
    d = ImageDraw.Draw(img)
    items = [("Lookbook", 0, .22), ("Archive", 0, .32), ("Hoodies", 1, .46), ("Tees", 1, .6),
             ("Cargos", 1, .76), ("Drop 01", 0, 1.0), ("Sizes", 1, .76), ("Labels", 1, .6),
             ("Fabric", 1, .46), ("Feedback", 0, .32), ("Sousse store", 0, .22)]
    f = font("Inter-Medium", 26)
    for i, (label, indent, a) in enumerate(items):
        y = CY + (i - 5) * 76
        x = 64 + indent * 34
        if label == "Drop 01":
            rrect(img, (34, y - 31, 396, y + 31), 12, (36, 36, 34))
            d.rectangle([34, y - 24, 38, y + 24], fill=BONE)
        col = tuple(int(14 + (232 - 14) * a) for _ in range(3))
        if indent:
            d.rectangle([x, y - 9, x + 18, y + 9], outline=col, width=2)
        else:
            d.polygon([(x, y - 9), (x + 8, y - 9), (x + 11, y - 5), (x + 20, y - 5),
                       (x + 20, y + 10), (x, y + 10)], outline=col)
        text(d, (x + 34, y + 1), label, f, col)
    return to_np(img)


def shot_sidebar(u):
    return put_badge_np(plate_sidebar(), "white")


@lru_cache(None)
def plate_words():
    img = Image.new("RGB", (W, H), (214, 214, 210))
    f = font("InterDisplay-Black", 148)
    words = [("HOODIES", 372, 7), ("TEES", 520, 0), ("CARGOS", 668, 7), ("CAPS", 1262, 7)]
    for wd, y, blur in words:
        m = Image.new("L", (W, H), 0)
        ImageDraw.Draw(m).text((150, y), wd, font=f, fill=255, anchor="lm")
        if blur:
            m = m.filter(ImageFilter.GaussianBlur(blur))
            img.paste((44, 44, 42), (0, 0), m.point(lambda v: int(v * 0.78)))
        else:
            img.paste(INK, (0, 0), m)
    return to_np(img)


def shot_words(u):
    return put_badge_np(drift(plate_words(), u, dy=-12, z0=1.008, z1=1.008), "ink")


@lru_cache(None)
def tag_flat():
    tw, th = 560, 820
    img = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    rrect(img, (0, 0, tw, th), 26, (18, 18, 18))
    d = ImageDraw.Draw(img)
    circle(img, (tw / 2, 64), 22, (58, 58, 56))
    circle(img, (tw / 2, 64), 17, (6, 6, 6))
    text(d, (44, 130), "DROP 01", font("Inter-SemiBold", 24), (214, 214, 210), tracking=1.5)
    text(d, (tw - 44, th - 50), "SOUSSE — TN", font("Inter-Medium", 22), (150, 150, 146),
         anchor="rm", tracking=1.5)
    for i, wd in enumerate([6, 3, 3, 6, 2, 4, 2]):
        x = 44 + sum([6, 3, 3, 6, 2, 4, 2][:i]) + 7 * i
        d.rectangle([x, th - 104, x + wd, th - 40], fill=(150, 150, 146))
    b, _ = badge("white")
    img.paste(b, (int(tw / 2 - BADGE_W / 2), int(th / 2 - BADGE_H / 2)), b)
    return np.asarray(img)


def shot_mockup(u):
    tag = tag_flat()
    th, tw = tag.shape[:2]
    a = math.radians(-15 + 1.2 * u)
    src = np.float32([[0, 0], [tw, 0], [tw, th], [0, th]])
    corners = np.float32([[-tw / 2, -th / 2], [tw / 2, -th / 2], [tw / 2, th / 2], [-tw / 2, th / 2]])
    corners[:2, 0] *= 0.92
    corners[:, 1] *= 0.94
    rot = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]], np.float32)
    dst = corners @ rot.T + (CX, CY)
    hm = cv2.getPerspectiveTransform(src, dst.astype(np.float32))
    c = cv2.perspectiveTransform(np.float32([[[tw / 2, th / 2]]]), hm)[0, 0]
    dst = dst + ((CX, CY) - c)
    hm = cv2.getPerspectiveTransform(src, dst.astype(np.float32))

    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    bg = (np.array((122, 124, 120), np.float32) * (1 - (xx / W * .45 + yy / H * .55))[..., None]
          + np.array((222, 223, 218), np.float32) * (xx / W * .45 + yy / H * .55)[..., None])
    bg *= 1 + 0.08 * radial(900, 200, 700)
    sil = cv2.warpPerspective(tag[..., 3], hm, (W, H), flags=cv2.INTER_LINEAR).astype(np.float32) / 255

    def shifted(m, dx, dy):
        return cv2.warpAffine(m, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H))

    sh = cv2.GaussianBlur(shifted(sil, 46, 80), (0, 0), 46)[..., None]
    out = bg * (1 - 0.55 * sh)
    for i in range(14, 0, -1):
        m = shifted(sil, 1.3 * i, 3.4 * i)[..., None]
        edge = (64, 64, 62) if i % 2 else (30, 30, 29)
        out = out * (1 - m) + np.array(edge, np.float32) * m
    face = cv2.warpPerspective(tag, hm, (W, H), flags=cv2.INTER_LANCZOS4).astype(np.float32)
    al = face[..., 3:4] / 255
    out = out * (1 - al) + face[..., :3] * al
    return np.clip(out, 0, 255).astype(np.uint8)


@lru_cache(None)
def plates_grid():
    base = np.full((H, W, 3), (13, 14, 13), np.uint8)
    lines = base.copy()
    col = (44, 46, 43)
    x0, x1 = BADGE_X, BADGE_X + BADGE_W
    y0, y1 = BADGE_Y, BADGE_Y + int(round(LH * BADGE_S))
    vdiv = BADGE_X + int(round((747 - 52) * BADGE_S))
    hdiv = BADGE_Y + int(round((1309 - 52) * BADGE_S))
    for x in (x0, vdiv, x1):
        cv2.line(lines, (x, 0), (x, H), col, 1, cv2.LINE_AA)
    for y in (y0, hdiv, y1):
        cv2.line(lines, (0, y), (W, y), col, 1, cv2.LINE_AA)
    # diagonal guides at the angle of the N's diagonal stroke
    best, ang = 0, math.radians(64)
    for dep, pts in letter_polys("N"):
        if dep:
            continue
        q = np.vstack([pts, pts[:1]])
        for p0, p1 in zip(q[:-1], q[1:]):
            dx, dy = p1 - p0
            L = math.hypot(dx, dy)
            t = abs(math.degrees(math.atan2(dy, dx))) % 180
            if L > best and 25 < t < 155 and abs(t - 90) > 5:
                best, ang = L, math.atan2(dy, dx)
    ux, uy = math.cos(ang), math.sin(ang)
    for px, py in ((x0, y0), (x1, y1), (x0, y1 - 180), (x1, y0 + 180)):
        p0 = (int(px - ux * 3000), int(py - uy * 3000))
        p1 = (int(px + ux * 3000), int(py + uy * 3000))
        cv2.line(lines, p0, p1, (34, 36, 33), 1, cv2.LINE_AA)
    cv2.circle(lines, (CX, CY), 236, (34, 36, 33), 1, cv2.LINE_AA)
    for x, y in ((x0, y0), (x1, y0), (x0, y1), (x1, y1), (vdiv, y0), (x0, hdiv),
                 (x1, hdiv), (vdiv, hdiv)):
        cv2.rectangle(lines, (x - 5, y - 5), (x + 5, y + 5), (13, 14, 13), -1)
        cv2.rectangle(lines, (x - 5, y - 5), (x + 5, y + 5), (150, 150, 146), 1, cv2.LINE_AA)
    return base, lines


def shot_grid(u):
    base, lines = plates_grid()
    a = 0.35 + 0.65 * min(1.0, u * 1.6)
    out = (base.astype(np.float32) * (1 - a) + lines.astype(np.float32) * a).astype(np.uint8)
    out = put_badge_np(out, "ghost")
    # redraw handles above the badge
    _, ln = plates_grid()
    hmask = (np.abs(ln.astype(int) - 150).sum(2) < 30)
    out[hmask] = (out[hmask].astype(np.float32) * (1 - a) + 150 * a).astype(np.uint8)
    return out


@lru_cache(None)
def plate_wordmark():
    img = to_img(np.broadcast_to(np.linspace(232, 243, W, dtype=np.float32)[None, :, None],
                                 (H, W, 3)).copy())
    for i, colr in enumerate([(237, 94, 80), (242, 186, 60), (96, 190, 90)]):
        circle(img, (196 + 38 * i, CY), 11, colr)
    rrect(img, (BADGE_X - 56, CY - 186, 1260, CY + 186), 186, WHITE)
    d = ImageDraw.Draw(img)
    text(d, (BADGE_X + BADGE_W + 34, CY + 4), "NEXT EDGE", font("InterDisplay-Black", 68), INK)
    return to_np(img)


def shot_wordmark(u):
    return put_badge_np(plate_wordmark(), "ink")


# --------------------------------------------------------------------------
# Timeline (0-based frames, [start, end) ) — mirrors the reference rhythm.
# --------------------------------------------------------------------------
SHOTS = {
    "S1": shot_toolbar, "S2": shot_window, "S3": shot_extrude, "S4": shot_label,
    "S5": shot_tags, "S6": shot_pill, "S7": shot_giant, "S8": shot_menu,
    "S9": shot_segment, "S10": shot_palette, "S11": shot_sidebar, "S12": shot_words,
    "S13": shot_mockup, "S14": shot_grid, "S15": shot_extrude, "S16": shot_window,
    "S17": shot_wordmark, "S18": shot_toolbar,
}
INTRO = [("S1", 0, 1), ("S2", 1, 3), ("S3", 3, 5), ("S5", 5, 7), ("S6", 7, 9), ("S8", 9, 11),
         ("S9", 11, 13), ("S10", 13, 15), ("S11", 15, 17), ("S12", 17, 20), ("S13", 20, 23),
         ("S14", 23, 26), ("S17", 26, 30)]
MAIN_BOUNDS = [30, 34, 38, 43, 48, 53, 59, 66, 73, 81, 90, 99, 110, 121, 134, 147, 162, 178, 197]
MAIN = [(f"S{i + 1}", MAIN_BOUNDS[i], MAIN_BOUNDS[i + 1]) for i in range(18)]
TIMELINE = INTRO + MAIN
TOTAL = MAIN_BOUNDS[-1]


# --------------------------------------------------------------------------
# Sound: an original decelerating tick track + riser + final hit.
# --------------------------------------------------------------------------
def synth_audio(path, cut_frames, total_frames, final_frame):
    sr = 48000
    dur = total_frames / FPS + 0.05
    n = int(dur * sr)
    out = np.zeros((n, 2), np.float64)
    rng = np.random.default_rng(11)

    def add(sig, t, pan=0.0):
        i = int(t * sr)
        if i >= n:
            return
        s = sig[: n - i]
        out[i:i + len(s), 0] += s * (1 - pan)
        out[i:i + len(s), 1] += s * (1 + pan)

    ln = int(0.16 * sr)
    tt = np.arange(ln) / sr
    for f in cut_frames:
        t = f / FPS
        intro = t < 1.0
        amp = (0.16 + 0.30 * t) if intro else 0.62
        hi = 2900 - 1100 * min(1.0, t / 6.0)
        click = np.diff(rng.standard_normal(ln) * np.exp(-tt / 0.0022), prepend=0)
        tone = np.sin(2 * np.pi * hi * tt) * np.exp(-tt / 0.016)
        body = np.sin(2 * np.pi * (190 - 40 * min(1, t / 6)) * tt) * np.exp(-tt / 0.04)
        add(amp * (0.30 * click + 0.40 * tone + 0.65 * body), t, rng.uniform(-0.22, 0.22))

    # riser: low-passed noise whose cutoff and level climb until the final hit
    tf = final_frame / FPS
    m = int(tf * sr)
    noise = rng.standard_normal(m)
    cut = np.linspace(0.010, 0.25, m) ** 1.6
    y = np.zeros(m)
    acc = 0.0
    for i in range(m):
        acc += cut[i] * (noise[i] - acc)
        y[i] = acc
    y *= np.linspace(0.0, 1.0, m) ** 2.5 * 0.16 / (np.abs(y).max() + 1e-9)
    out[:m, 0] += y
    out[:m, 1] += y

    # final hit: sub boom + noise burst + short echo
    lb = int(0.9 * sr)
    tb = np.arange(lb) / sr
    freq = 46 + 40 * np.exp(-tb / 0.05)
    boom = np.sin(2 * np.pi * np.cumsum(freq) / sr) * np.exp(-tb / 0.32)
    burst = rng.standard_normal(lb) * np.exp(-tb / 0.05)
    burst = np.convolve(burst, np.ones(12) / 12, mode="same")
    hit = 1.0 * boom + 0.35 * burst
    add(hit, tf)
    for k, g in ((1, 0.28), (2, 0.12), (3, 0.05)):
        add(0.4 * g * burst[: int(0.2 * sr)], tf + 0.11 * k, (-1) ** k * 0.4)

    fade = int(0.05 * sr)
    out[-fade:] *= np.linspace(1, 0, fade)[:, None]
    out = np.tanh(1.3 * out / np.abs(out).max()) / np.tanh(1.3)  # gentle limiter
    out *= 0.70  # headroom for AAC
    pcm = (out * 32767).astype(np.int16)
    with wave.open(path, "wb") as wv:
        wv.setnchannels(2)
        wv.setsampwidth(2)
        wv.setframerate(sr)
        wv.writeframes(pcm.tobytes())


# --------------------------------------------------------------------------
def main():
    out_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "build")
    frames_dir = os.path.join(out_dir, "frames")
    os.makedirs(frames_dir, exist_ok=True)

    for name, a, b in TIMELINE:
        for f in range(a, b):
            u = 0.0 if a < 30 else (f - a) / max(1, (b - a - 1))
            frame = SHOTS[name](u)
            cv2.imwrite(os.path.join(frames_dir, f"{f:03d}.png"), frame[..., ::-1])
        print(f"{name:>4} frames {a:3d}-{b - 1:3d}", flush=True)

    cuts = sorted({a for _, a, _ in TIMELINE})
    wav = os.path.join(out_dir, "sound.wav")
    synth_audio(wav, cuts, TOTAL, final_frame=MAIN_BOUNDS[-2])

    mp4 = os.path.join(out_dir, "nextedge_brand_reel.mp4")
    subprocess.run([
        "ffmpeg", "-v", "error", "-y", "-framerate", str(FPS),
        "-i", os.path.join(frames_dir, "%03d.png"), "-i", wav,
        "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p",
        "-profile:v", "high", "-r", str(FPS), "-c:a", "aac", "-b:a", "192k",
        "-shortest", "-movflags", "+faststart", mp4], check=True)
    print("wrote", mp4)


if __name__ == "__main__":
    main()
