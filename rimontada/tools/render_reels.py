#!/usr/bin/env python3
"""Two vertical reels (1080 x 1920, 30 fps) for Rimontada, with original sound.

1. rimontada_brand_reel.mp4: "brand system" format. The hood icon is locked
   at the centre of the frame while 18 brand applications hard-cut around it
   on a decelerating tick track (1 s flash preview, then holds that grow from
   4 to 19 frames). The last shot equals the first, so the reel loops.
2. rimontada_menu_reel.mp4: 15 s promo on a 120 BPM beat. New storefront,
   tagline, the six menu items, the packaging, end card.

Usage: python3 render_reels.py [brand|menu]   (both when omitted)
Needs: node + playwright (SVG layers), ffmpeg, the outputs of make_photo_mockups.py
and render_packaging.py.
"""
import math
import os
import subprocess
import sys
import wave

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brandlib import (BRONZE, COAL, CREAM, EMBER, FIRE, GOLD, INK, ROOT,  # noqa: E402
                      render_svgs, svg_doc, text_path)
from make_logo import (ARABIC, DEFS, DISPLAY, SKEW, SUPPORT, arc_text, emblem_svg,  # noqa: E402
                       fire, hood_group, rising_stroke, star)
from make_packaging_art import cap_text, crown_pattern  # noqa: E402
from make_signage import MENU, nest  # noqa: E402

W, H, FPS = 1080, 1920, 30
CX, CY = W // 2, H // 2
BUILD = os.path.join(ROOT, "build")
LAYERS = os.path.join(BUILD, "layers")
OUT = os.path.join(ROOT, "reels")
ICON_PX = 300                     # locked icon size on screen
KRAFT = "#C29567"

PAPER_FILTER = ('<filter id="paper" x="0" y="0" width="100%" height="100%">'
                '<feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="3" seed="7"/>'
                '<feColorMatrix type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  '
                '0.5 0 0 0 -0.18"/></filter>')


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# --------------------------------------------------------------------------
# Icon variants (the one thing that never moves)
# --------------------------------------------------------------------------
ICONS = {
    "gold": dict(),
    "ink": dict(gold=INK, shade=COAL, face=GOLD, eyes=FIRE, mask=INK, glow=False, crown=GOLD),
    "cream": dict(gold=CREAM, shade="#E4D4BB", face=INK, eyes=FIRE, mask=CREAM, glow=False,
                  crown=INK),
}


def icon_doc(variant):
    return svg_doc(1000, 1000, hood_group(**ICONS[variant]), defs=DEFS), 1000, 1000


# --------------------------------------------------------------------------
# Brand reel plates: full-frame backgrounds that leave the centre to the icon
# --------------------------------------------------------------------------
def doc(body, bg=None, defs=""):
    return svg_doc(W, H, body, bg=bg, defs=DEFS + defs), W, H


def medallion(r, fill=INK, ring=GOLD):
    return (f'<circle cx="{CX}" cy="{CY}" r="{r}" fill="{fill}"/>'
            f'<circle cx="{CX}" cy="{CY}" r="{r - 14}" fill="none" stroke="{ring}" '
            f'stroke-width="4"/>')


def plate_band():
    p = [f'<rect width="{W}" height="{H}" fill="{INK}"/>',
         f'<rect y="{CY - 190}" width="{W}" height="380" fill="{COAL}"/>',
         f'<rect y="{CY - 176}" width="{W}" height="4" fill="{GOLD}"/>',
         f'<rect y="{CY + 172}" width="{W}" height="4" fill="{GOLD}"/>']
    a, _ = cap_text("FAST FOOD", SUPPORT, 34, 170, CY + 17, CREAM, tracking=10)
    b, _ = cap_text("CHEZ FEIZ", SUPPORT, 34, 910, CY + 17, CREAM, tracking=10)
    p += [a, b]
    for x in (352, 728):
        p.append(f'<path d="M{x} {CY - 12} L{x + 12} {CY} L{x} {CY + 12} L{x - 12} {CY} Z" '
                 f'fill="{FIRE}"/>')
    return doc("".join(p))


def plate_lid():
    defs = crown_pattern("crowns", 120, 0.34, "#211A15")
    s = 980
    x0, y0 = CX - s / 2, CY - s / 2
    p = [f'<rect width="{W}" height="{H}" fill="{COAL}"/>',
         f'<rect x="{x0}" y="{y0}" width="{s}" height="{s}" fill="{INK}"/>',
         f'<rect x="{x0}" y="{y0}" width="{s}" height="{s}" fill="url(#crowns)"/>',
         f'<rect x="{x0 + 30}" y="{y0 + 30}" width="{s - 60}" height="{s - 60}" fill="none" '
         f'stroke="{GOLD}" stroke-width="6"/>',
         f'<rect x="{x0 + 46}" y="{y0 + 46}" width="{s - 92}" height="{s - 92}" fill="none" '
         f'stroke="{GOLD}" stroke-width="2"/>']
    t, _ = cap_text("PIZZA  ·  TABOUNA  ·  MAKLOUB", SUPPORT, 30, CX, y0 + 150, CREAM,
                    tracking=8)
    p.append(t)
    a, _ = text_path("جيعان؟ اعمل ريمونتادا", ARABIC, 70, CX, y0 + s - 120, anchor="middle")
    p.append(f'<path d="{a}" fill="{GOLD}"/>')
    return doc("".join(p), defs=defs)


def plate_fire():
    p = [f'<rect width="{W}" height="{H}" fill="{INK}"/>',
         f'<radialGradient id="g" cx="50%" cy="62%" r="60%"><stop offset="0" '
         f'stop-color="{EMBER}" stop-opacity="0.8"/><stop offset="1" stop-color="{EMBER}" '
         f'stop-opacity="0"/></radialGradient><rect width="{W}" height="{H}" fill="url(#g)"/>',
         f'<g transform="translate(-30 {H - 2160}) scale(1.14 2.16)">'
         f'{fire(1000, layers=((EMBER, 1.0, 1.0), (FIRE, .70, .74), (GOLD, .40, .46)))}</g>',
         medallion(230)]
    return doc("".join(p))


def plate_ring():
    p = [f'<rect width="{W}" height="{H}" fill="{GOLD}"/>',
         f'<circle cx="{CX}" cy="{CY}" r="372" fill="{INK}"/>',
         f'<circle cx="{CX}" cy="{CY}" r="360" fill="none" stroke="{GOLD}" stroke-width="8"/>',
         f'<circle cx="{CX}" cy="{CY}" r="262" fill="none" stroke="{GOLD}" stroke-width="3"/>']
    top = arc_text("FAST FOOD", SUPPORT, 46, CX, CY, 284, "top", tracking=14)
    bot = arc_text("CHEZ FEIZ", SUPPORT, 46, CX, CY, 318, "bottom", tracking=14)
    p.append(f'<path d="{top}" fill="{GOLD}"/><path d="{bot}" fill="{GOLD}"/>')
    p += [star(CX - 312, CY, 12, GOLD), star(CX + 312, CY, 12, GOLD)]
    return doc("".join(p))


def plate_receipt():
    x0, x1, y0, y1 = 220, 860, 180, 1760
    zig = " ".join(f"L{x} {y1 + (18 if i % 2 else 0)}"
                   for i, x in enumerate(range(x1, x0 - 1, -40)))
    p = [f'<rect width="{W}" height="{H}" fill="{FIRE}"/>',
         f'<path d="M{x0 + 14} {y0 + 24} L{x1 + 14} {y0 + 24} L{x1 + 14} {y1 + 24} L{x0 + 14} '
         f'{y1 + 24} Z" fill="#000" opacity="0.18"/>',
         f'<path d="M{x0} {y0} L{x1} {y0} L{x1} {y1} {zig} Z" fill="#FBF7EF"/>']
    t, tw = cap_text("RIMONTADA", DISPLAY, 70, CX, 340, INK, skew=SKEW, tracking=6)
    p.append(t)
    p.append(rising_stroke(CX - tw / 2, 384, CX + tw / 2 + 6, 372, 3, 9, FIRE))
    s, _ = cap_text("FAST FOOD · CHEZ FEIZ", SUPPORT, 24, CX, 450, INK, tracking=8)
    p.append(s)
    p.append(f'<line x1="{x0 + 50}" y1="560" x2="{x1 - 50}" y2="560" stroke="{INK}" '
             f'stroke-width="3" stroke-dasharray="10 9"/>')
    p.append(f'<line x1="{x0 + 50}" y1="{CY + 230}" x2="{x1 - 50}" y2="{CY + 230}" '
             f'stroke="{INK}" stroke-width="3" stroke-dasharray="10 9"/>')
    y = CY + 330
    for q, item in (("1", "PIZZA"), ("1", "MAKLOUB"), ("2", "TACOS")):
        a, _ = cap_text(q + "x", SUPPORT, 34, x0 + 60, y, INK, anchor="start")
        b, _ = cap_text(item, SUPPORT, 34, x0 + 140, y, INK, anchor="start", tracking=6)
        p += [a, b]
        y += 82
    m, _ = text_path("شكرا", ARABIC, 60, CX + 20, y1 - 70, anchor="start")
    e, _ = cap_text("MERCI  ·", SUPPORT, 34, CX, y1 - 82, INK, anchor="end", tracking=8)
    p += [f'<path d="{m}" fill="{INK}"/>', e]
    return doc("".join(p))


def plate_cup():
    x0, x1, y0, y1 = 200, 880, 260, 1660
    p = [f'<rect width="{W}" height="{H}" fill="{CREAM}"/>',
         f'<path d="M{x0} {y0} L{x1} {y0} L{x1 - 60} {y1} L{x0 + 60} {y1} Z" fill="{INK}"/>',
         f'<path d="M{x0} {y0} L{x1} {y0} L{x1 - 2} {y0 + 40} L{x0 + 2} {y0 + 40} Z" '
         f'fill="{GOLD}"/>',
         f'<clipPath id="cup"><path d="M{x0} {y0} L{x1} {y0} L{x1 - 60} {y1} L{x0 + 60} {y1} Z"/>'
         f'</clipPath><g clip-path="url(#cup)"><g transform="translate(40 {y1 - 70 - 380}) '
         f'scale(1.0 0.38)">{fire(1000)}</g>'
         f'<rect x="0" y="{y1 - 70}" width="{W}" height="70" fill="{GOLD}"/></g>']
    t, _ = cap_text("RIMONTADA", DISPLAY, 60, CX, CY + 300, GOLD, skew=SKEW, tracking=8)
    a, _ = text_path("فايز", ARABIC, 96, CX, CY - 230, anchor="middle")
    p += [t, f'<path d="{a}" fill="{CREAM}"/>']
    return doc("".join(p))


def plate_giant():
    d, _ = text_path("RIMONTADA", DISPLAY, 560, 0, 0, anchor="middle", skew=SKEW)
    p = [f'<rect width="{W}" height="{H}" fill="{INK}"/>',
         f'<g transform="translate({CX + 190} {CY}) rotate(-90)">'
         f'<path d="{d}" fill="none" stroke="{GOLD}" stroke-width="4"/></g>',
         medallion(220, INK, FIRE)]
    return doc("".join(p))


def plate_menu():
    p = [f'<rect width="{W}" height="{H}" fill="{INK}"/>']
    rows = [(MENU[0], 250), (MENU[1], 440), (MENU[2], 630),
            (MENU[3], 1300), (MENU[4], 1490), (MENU[5], 1680)]
    for (lat, ar), y in rows:
        t, _ = cap_text(lat, DISPLAY, 88, CX, y, GOLD, skew=SKEW, tracking=6)
        a, _ = text_path(ar, ARABIC, 52, CX, y + 76, anchor="middle")
        p += [t, f'<path d="{a}" fill="{CREAM}" opacity="0.9"/>']
    for y in (CY - 168, CY + 168):
        p.append(f'<path d="M{CX - 24} {y} L{CX} {y - 10} L{CX + 24} {y} L{CX} {y + 10} Z" '
                 f'fill="{FIRE}"/>')
    return doc("".join(p))


def plate_kraft():
    p = [f'<rect width="{W}" height="{H}" fill="{KRAFT}"/>',
         f'<rect width="{W}" height="{H}" filter="url(#paper)"/>']
    t, tw = cap_text("RIMONTADA", DISPLAY, 96, CX, CY + 330, INK, skew=SKEW, tracking=8)
    p.append(t)
    p.append(rising_stroke(CX - tw / 2, CY + 376, CX + tw / 2 + 8, CY + 360, 4, 12, FIRE))
    s, _ = cap_text("FAST FOOD  ·  CHEZ FEIZ", SUPPORT, 30, CX, CY + 450, INK, tracking=10)
    a, _ = text_path("ريمونتادا · فايز", ARABIC, 92, CX, CY - 270, anchor="middle")
    p += [s, f'<path d="{a}" fill="{INK}"/>']
    return doc("".join(p), defs=PAPER_FILTER)


PALETTE = [("INK", INK), ("COAL", COAL), ("GOLD", GOLD), ("FIRE", FIRE), ("CREAM", CREAM)]


def plate_palette():
    p = []
    sw = W / len(PALETTE)
    for i, (name, col) in enumerate(PALETTE):
        p.append(f'<rect x="{i * sw:.1f}" width="{sw + 1:.1f}" height="{H}" fill="{col}"/>')
        light = col in (GOLD, CREAM)
        txt = INK if light else CREAM
        a, _ = cap_text(name, SUPPORT, 30, 0, 0, txt, tracking=8)
        b, _ = cap_text(col, SUPPORT, 24, 0, 0, txt, tracking=4)
        x = i * sw + sw / 2
        p.append(f'<g transform="translate({x + 14:.1f} 1640) rotate(-90)">{a}</g>')
        p.append(f'<g transform="translate({x + 14:.1f} 300) rotate(-90)">{b}</g>')
    p.append(medallion(220))
    return doc("".join(p))


def plate_arabic():
    a, _ = text_path("ريمونتادا", ARABIC, 230, CX, CY - 300, anchor="middle")
    b, _ = text_path("فايز", ARABIC, 230, CX, CY + 520, anchor="middle")
    p = [f'<rect width="{W}" height="{H}" fill="{GOLD}"/>',
         f'<path d="{a}" fill="{INK}"/><path d="{b}" fill="{INK}"/>']
    return doc("".join(p))


def plate_words():
    p = [f'<rect width="{W}" height="{H}" fill="{FIRE}"/>']
    ys = [250, 480, 710, 1400, 1630, 1860]
    for (lat, _), y in zip(MENU, ys):
        t, _ = cap_text(lat, DISPLAY, 176, CX, y, INK, skew=SKEW, tracking=4)
        p.append(t)
    return doc("".join(p))


def plate_tagline():
    a, _ = text_path("جيعان؟", ARABIC, 240, CX, CY - 290, anchor="middle")
    b, _ = text_path("اعمل ريمونتادا", ARABIC, 150, CX, CY + 420, anchor="middle")
    p = [f'<rect width="{W}" height="{H}" fill="{EMBER}"/>',
         f'<path d="{a}" fill="{CREAM}"/><path d="{b}" fill="{GOLD}"/>']
    return doc("".join(p))


def plate_stamp():
    """The emblem ring as a rubber stamp on paper."""
    ring = [f'<circle cx="{CX}" cy="{CY}" r="372" fill="none" stroke="{INK}" stroke-width="10"/>',
            f'<circle cx="{CX}" cy="{CY}" r="262" fill="none" stroke="{INK}" stroke-width="3"/>']
    top = arc_text("FAST FOOD", SUPPORT, 46, CX, CY, 284, "top", tracking=14)
    bot = arc_text("CHEZ FEIZ", SUPPORT, 46, CX, CY, 318, "bottom", tracking=14)
    ring.append(f'<path d="{top}" fill="{INK}"/><path d="{bot}" fill="{INK}"/>')
    ring += [star(CX - 312, CY, 12, INK), star(CX + 312, CY, 12, INK)]
    a, _ = text_path("ريمونتادا", ARABIC, 120, CX, CY + 640, anchor="middle")
    p = [f'<rect width="{W}" height="{H}" fill="{CREAM}"/>',
         f'<rect width="{W}" height="{H}" filter="url(#paper)" opacity="0.6"/>',
         f'<g transform="rotate(-8 {CX} {CY})" opacity="0.9">{"".join(ring)}</g>',
         f'<path d="{a}" fill="{EMBER}" opacity="0.9"/>']
    return doc("".join(p), defs=PAPER_FILTER)


def plate_end():
    p = [f'<rect width="{W}" height="{H}" fill="{INK}"/>',
         f'<radialGradient id="g" cx="50%" cy="50%" r="45%"><stop offset="0" '
         f'stop-color="{EMBER}" stop-opacity="0.35"/><stop offset="1" stop-color="{EMBER}" '
         f'stop-opacity="0"/></radialGradient><rect width="{W}" height="{H}" fill="url(#g)"/>']
    t, tw = cap_text("RIMONTADA", DISPLAY, 120, CX, CY + 330, GOLD, skew=SKEW, tracking=10)
    p.append(t)
    p.append(rising_stroke(CX - tw / 2, CY + 384, CX + tw / 2 + 8, CY + 364, 5, 16, FIRE))
    s, _ = cap_text("FAST FOOD  ·  CHEZ FEIZ", SUPPORT, 34, CX, CY + 470, CREAM, tracking=12)
    a, _ = text_path("ريمونتادا · فايز", ARABIC, 84, CX, CY + 600, anchor="middle")
    p += [s, f'<path d="{a}" fill="{GOLD}"/>']
    return doc("".join(p))


# plate name -> (svg builder or None for photo plates, icon variant)
BRAND_PLATES = {
    "band": (plate_band, "gold"), "lid": (plate_lid, "gold"), "fire": (plate_fire, "gold"),
    "ring": (plate_ring, "gold"), "receipt": (plate_receipt, "ink"), "cup": (plate_cup, "gold"),
    "giant": (plate_giant, "gold"), "menu": (plate_menu, "gold"), "kraft": (plate_kraft, "ink"),
    "palette": (plate_palette, "gold"), "arabic": (plate_arabic, "ink"),
    "words": (plate_words, "cream"), "store": (None, "gold"), "grid": (None, "gold"),
    "tagline": (plate_tagline, "gold"), "stamp": (plate_stamp, "ink"), "end": (plate_end, "gold"),
}
# 18 main shots (S18 = S1 so the reel loops), same rhythm as the reference
MAIN_ORDER = ["band", "lid", "fire", "ring", "receipt", "cup", "giant", "menu", "kraft",
              "palette", "arabic", "words", "store", "grid", "tagline", "stamp", "end", "band"]
MAIN_BOUNDS = [30, 34, 38, 43, 48, 53, 59, 66, 73, 81, 90, 99, 110, 121, 134, 147, 162, 178, 197]
INTRO = [("band", 0, 1), ("lid", 1, 3), ("fire", 3, 5), ("receipt", 5, 7), ("cup", 7, 9),
         ("menu", 9, 11), ("kraft", 11, 13), ("palette", 13, 15), ("arabic", 15, 17),
         ("words", 17, 20), ("store", 20, 23), ("grid", 23, 26), ("end", 26, 30)]


# --------------------------------------------------------------------------
# Compositing helpers
# --------------------------------------------------------------------------
def load_rgba(path):
    im = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    if im.shape[2] == 3:
        im = np.dstack([im, np.full(im.shape[:2], 255, np.uint8)])
    return im


def over(dst, rgba, x, y, alpha=1.0):
    """Alpha-composite rgba (BGRA uint8) onto dst (BGR float32) at integer x, y."""
    h, w = rgba.shape[:2]
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(dst.shape[1], x + w), min(dst.shape[0], y + h)
    if x1 <= x0 or y1 <= y0:
        return dst
    src = rgba[y0 - y:y1 - y, x0 - x:x1 - x].astype(np.float32)
    a = src[..., 3:4] / 255 * alpha
    dst[y0:y1, x0:x1] = dst[y0:y1, x0:x1] * (1 - a) + src[..., :3] * a
    return dst


def zoom(img, s, cx=None, cy=None, dx=0.0, dy=0.0):
    """Scale an image about (cx, cy) and shift it, keeping the frame size."""
    h, w = img.shape[:2]
    cx = w / 2 if cx is None else cx
    cy = h / 2 if cy is None else cy
    m = np.float32([[s, 0, cx - s * cx + dx], [0, s, cy - s * cy + dy]])
    return cv2.warpAffine(img, m, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def ease_out(t):
    t = min(max(t, 0.0), 1.0)
    return 1 - (1 - t) ** 3


def render_layers(docs):
    """docs: name -> (svg, w, h). Renders every SVG to LAYERS/name.png."""
    os.makedirs(LAYERS, exist_ok=True)
    jobs = []
    for name, (svg, w, h) in docs.items():
        path = os.path.join(LAYERS, name + ".svg")
        with open(path, "w") as fh:
            fh.write(svg)
        jobs.append({"svg": path, "png": path[:-4] + ".png", "w": w, "h": h, "scale": 1})
    render_svgs(jobs)
    return {name: load_rgba(os.path.join(LAYERS, name + ".png")) for name in docs}


def photo_cover(path, w, h, focus=(0.5, 0.5), zoom_in=1.0):
    """Crop a photo to fill w x h around a focus point (fractions)."""
    im = cv2.imread(path)
    ih, iw = im.shape[:2]
    s = max(w / iw, h / ih) * zoom_in
    rw, rh = w / s, h / s
    x0 = min(max(focus[0] * iw - rw / 2, 0), iw - rw)
    y0 = min(max(focus[1] * ih - rh / 2, 0), ih - rh)
    crop = im[int(y0):int(y0 + rh), int(x0):int(x0 + rw)]
    return cv2.resize(crop, (w, h), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)


# --------------------------------------------------------------------------
# Brand reel
# --------------------------------------------------------------------------
def build_brand_plates():
    docs = {name: fn() for name, (fn, _) in BRAND_PLATES.items() if fn}
    for v in ICONS:
        docs["icon_" + v] = icon_doc(v)
    lay = render_layers(docs)
    plates = {k: lay[k][..., :3].astype(np.float32) for k in docs if not k.startswith("icon_")}

    # storefront photo plate: the new sign, darkened so the icon reads
    store = photo_cover(os.path.join(ROOT, "mockups", "storefront_after.jpg"), W, H,
                        focus=(0.52, 0.42), zoom_in=1.05).astype(np.float32)
    store = store * 0.45
    medal = np.zeros((H, W, 4), np.uint8)
    cv2.circle(medal, (CX, CY), 220, (*hexrgb(INK)[::-1], 255), -1, cv2.LINE_AA)
    cv2.circle(medal, (CX, CY), 206, (*hexrgb(GOLD)[::-1], 255), 4, cv2.LINE_AA)
    plates["store"] = over(store, medal, 0, 0)

    icons = {}
    for v in ICONS:
        icons[v] = cv2.resize(lay["icon_" + v], (ICON_PX, ICON_PX), interpolation=cv2.INTER_AREA)

    # grid plate: the other shots as tiles, the icon's tile in the middle
    grid = np.full((H, W, 3), hexrgb(INK)[::-1], np.float32)
    tile, gap = 330, 18
    cols, rows = 3, 5
    gx0 = (W - cols * tile - (cols - 1) * gap) // 2
    gy0 = (H - rows * tile - (rows - 1) * gap) // 2
    names = ["fire", "kraft", "receipt", "palette", "lid", "words", "menu", "cup",
             "stamp", "tagline", "ring", "arabic", "giant", "band"]
    k = 0
    for r in range(rows):
        for c in range(cols):
            x, y = gx0 + c * (tile + gap), gy0 + r * (tile + gap)
            if (r, c) == (2, 1):
                grid[y:y + tile, x:x + tile] = hexrgb(COAL)[::-1]
                continue
            src = brand_frame(plates, icons, names[k % len(names)], 0).astype(np.float32)
            k += 1
            crop = src[CY - 540:CY + 540, :]  # square-ish centre of the plate
            grid[y:y + tile, x:x + tile] = cv2.resize(crop, (tile, tile),
                                                      interpolation=cv2.INTER_AREA)
    plates["grid"] = grid
    return plates, icons


def brand_frame(plates, icons, name, u):
    plate = plates[name]
    if u > 0:  # slow push on the background only; the icon stays put
        plate = zoom(plate, 1.0 + 0.035 * u)
    frame = plate.copy()
    over(frame, icons[BRAND_PLATES[name][1]], CX - ICON_PX // 2, CY - ICON_PX // 2)
    return np.clip(frame, 0, 255).astype(np.uint8)


def render_brand():
    plates, icons = build_brand_plates()
    fdir = os.path.join(BUILD, "brand_frames")
    os.makedirs(fdir, exist_ok=True)
    timeline = INTRO + [(MAIN_ORDER[i], MAIN_BOUNDS[i], MAIN_BOUNDS[i + 1]) for i in range(18)]
    for name, a, b in timeline:
        for f in range(a, b):
            u = 0.0 if a < 30 else (f - a) / max(1, b - a - 1)
            cv2.imwrite(os.path.join(fdir, f"{f:04d}.png"), brand_frame(plates, icons, name, u))
    cuts = sorted({a for _, a, _ in timeline})
    wav = os.path.join(BUILD, "brand.wav")
    tick_audio(wav, cuts, MAIN_BOUNDS[-1], final_frame=MAIN_BOUNDS[-2])
    return encode(fdir, wav, "rimontada_brand_reel.mp4")


# --------------------------------------------------------------------------
# Menu reel (15 s at 120 BPM: one beat = 15 frames)
# --------------------------------------------------------------------------
BEAT = 15


def menu_docs():
    docs = {}
    for i, (lat, ar) in enumerate(MENU):
        col = GOLD if i % 2 == 0 else INK
        t, tw = cap_text(lat, DISPLAY, 230, CX, 0, col, skew=SKEW, tracking=6)
        if tw > 960:  # long names shrink to fit the frame
            t, tw = cap_text(lat, DISPLAY, 230 * 960 / tw, CX, 0, col, skew=SKEW, tracking=6)
        a, _ = text_path(ar, ARABIC, 150, CX, 0, anchor="middle")
        acol = CREAM if i % 2 == 0 else INK
        docs[f"item{i}"] = (svg_doc(W, 700, f'<g transform="translate(0 300)">{t}</g>'
                                    f'<g transform="translate(0 560)"><path d="{a}" '
                                    f'fill="{acol}"/></g>', defs=DEFS), W, 700)
        docs[f"num{i}"] = (svg_doc(W, 140, cap_text(f"0{i + 1} / 06", SUPPORT, 40, CX, 90,
                                                    CREAM if i % 2 == 0 else INK,
                                                    tracking=14)[0]), W, 140)
    docs["fire"] = (svg_doc(W, 900, f'<g transform="translate(-20 -100) scale(1.12 1.0)">'
                                    f'{fire(1000)}</g>'), W, 900)
    docs["fire_dark"] = (svg_doc(W, 900, f'<g transform="translate(-20 -100) scale(1.12 1.0)">'
                                         f'{fire(1000, layers=((INK, 1, 1), (EMBER, .62, .7)))}'
                                         f'</g>'), W, 900)
    q1, _ = text_path("جيعان؟", ARABIC, 300, CX, 330, anchor="middle")
    q2, _ = text_path("اعمل ريمونتادا", ARABIC, 170, CX, 300, anchor="middle")
    docs["q1"] = (svg_doc(W, 460, f'<path d="{q1}" fill="{CREAM}"/>'), W, 460)
    docs["q2"] = (svg_doc(W, 420, f'<path d="{q2}" fill="{GOLD}"/>'), W, 420)
    t, tw = cap_text("RIMONTADA", DISPLAY, 150, CX, 200, GOLD, skew=SKEW, tracking=10)
    docs["title"] = (svg_doc(W, 300, t + rising_stroke(CX - tw / 2, 250, CX + tw / 2 + 8, 228,
                                                       5, 18, FIRE)), W, 300)
    s, _ = cap_text("FAST FOOD  ·  CHEZ FEIZ", SUPPORT, 40, CX, 70, CREAM, tracking=14)
    docs["sub"] = (svg_doc(W, 110, s), W, 110)
    n, _ = cap_text("NEW LOOK", SUPPORT, 44, CX, 70, INK, tracking=18)
    docs["tag_new"] = (svg_doc(W, 110, f'<rect x="{CX - 190}" y="10" width="380" height="84" '
                                       f'fill="{GOLD}"/>' + n), W, 110)
    pk, _ = cap_text("TAKEAWAY", SUPPORT, 44, CX, 70, INK, tracking=18)
    docs["tag_pack"] = (svg_doc(W, 110, f'<rect x="{CX - 210}" y="10" width="420" height="84" '
                                        f'fill="{GOLD}"/>' + pk), W, 110)
    docs["emblem"] = (emblem_svg(), 1000, 1000)
    tg, _ = text_path("جيعان؟ اعمل ريمونتادا", ARABIC, 96, CX, 120, anchor="middle")
    docs["tagline"] = (svg_doc(W, 180, f'<path d="{tg}" fill="{CREAM}"/>'), W, 180)
    return docs


def flicker(fire_rgba, t, amp=10.0):
    """Animate a flame layer: heat-shimmer warp plus a breathing vertical scale."""
    h, w = fire_rgba.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    k = (1 - yy / h) ** 1.5  # tips move more than the base
    dx = amp * k * (np.sin(xx / 47 + t * 9.0) + 0.6 * np.sin(yy / 31 - t * 13.0))
    dy = amp * 0.8 * k * np.sin(xx / 61 - t * 7.0)
    breathe = 1.0 + 0.05 * math.sin(t * 6.3)
    my = (h - (h - yy) / breathe) + dy
    return cv2.remap(fire_rgba, xx + dx, my, cv2.INTER_LINEAR,
                     borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))


def pop(layer, f, f0, dur=5, s0=1.25):
    """Scale factor and alpha for a layer that slams in at frame f0."""
    t = (f - f0) / dur
    if t < 0:
        return None
    e = ease_out(t)
    return s0 + (1 - s0) * e, min(1.0, t * 2.5)


def place(frame, layer, cx, cy, scale=1.0, alpha=1.0):
    if scale != 1.0:
        layer = cv2.resize(layer, None, fx=scale, fy=scale, interpolation=cv2.INTER_LINEAR)
    h, w = layer.shape[:2]
    return over(frame, layer, int(round(cx - w / 2)), int(round(cy - h / 2)), alpha)


def fit_on_blur(path):
    """Landscape render on a vertical frame: blurred fill behind, image fitted to width."""
    im = cv2.imread(path)
    bg = photo_cover(path, W, H)
    bg = cv2.GaussianBlur(bg, (0, 0), 40).astype(np.float32) * 0.45
    h = int(im.shape[0] * W / im.shape[1])
    fg = cv2.resize(im, (W, h), interpolation=cv2.INTER_AREA).astype(np.float32)
    y = (H - h) // 2
    bg[y:y + h] = fg
    return bg


def render_menu():
    lay = render_layers(menu_docs())
    ink = np.array(hexrgb(INK)[::-1], np.float32)
    ember = np.array(hexrgb(EMBER)[::-1], np.float32)
    gold = np.array(hexrgb(GOLD)[::-1], np.float32)
    store = cv2.imread(os.path.join(ROOT, "mockups", "storefront_after.jpg"))
    hero = os.path.join(ROOT, "packaging", "packaging_hero.png")
    bagshot = os.path.join(ROOT, "packaging", "packaging_bag.png")
    hero_im = fit_on_blur(hero)
    bag_im = fit_on_blur(bagshot)
    fdir = os.path.join(BUILD, "menu_frames")
    os.makedirs(fdir, exist_ok=True)

    total = 30 * BEAT  # 15 s
    for f in range(total):
        t = f / FPS
        beat = f // BEAT
        if beat < 4:  # 0-2 s: the new storefront, pan across the fascia
            u = f / (4 * BEAT - 1)
            ih, iw = store.shape[:2]
            ch = 1180
            cw = ch * W / H
            x0 = 330 + (1180 - 330) * (0.5 - 0.5 * math.cos(math.pi * u)) - cw / 2 + 300
            x0 = min(max(x0, 0), iw - cw)
            crop = store[260:260 + ch, int(x0):int(x0 + cw)]
            frame = cv2.resize(crop, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32)
            grad = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
            frame = frame * (1 - 0.75 * np.clip((grad - 0.62) / 0.38, 0, 1))
            p = pop(None, f, 6)
            if p:
                place(frame, lay["tag_new"], CX, 1450, p[0], p[1])
            p = pop(None, f, 14)
            if p:
                place(frame, lay["title"], CX, 1600, p[0], p[1])
            p = pop(None, f, 22)
            if p:
                place(frame, lay["sub"], CX, 1760, 1.0, p[1])
        elif beat < 8:  # 2-4 s: tagline
            frame = np.empty((H, W, 3), np.float32)
            frame[:] = ink
            fl = flicker(lay["fire_dark"], t, 8)
            over(frame, fl, 0, H - fl.shape[0])
            p = pop(None, f, 4 * BEAT, 6, 1.4)
            if p:
                place(frame, lay["q1"], CX, 760, p[0], p[1])
            p = pop(None, f, 6 * BEAT, 6, 1.4)
            if p:
                place(frame, lay["q2"], CX, 1140, p[0], p[1])
        elif beat < 20:  # 4-10 s: six menu items, two beats each
            i = (beat - 8) // 2
            f0 = (8 + 2 * i) * BEAT
            dark = i % 2 == 0
            frame = np.empty((H, W, 3), np.float32)
            frame[:] = ink if dark else gold
            fl = flicker(lay["fire"] if dark else lay["fire_dark"], t, 12)
            over(frame, fl, 0, H - fl.shape[0] + 40)
            p = pop(None, f, f0, 5, 1.3)
            if p:
                place(frame, lay[f"item{i}"], CX, 820, p[0], p[1])
            place(frame, lay[f"num{i}"], CX, 300, 1.0, 1.0)
        elif beat < 26:  # 10-13 s: packaging renders
            first = beat < 23
            im = hero_im if first else bag_im
            f0 = 20 * BEAT if first else 23 * BEAT
            u = (f - f0) / (3 * BEAT)
            frame = zoom(im, 1.0 + 0.06 * u)
            p = pop(None, f, f0 + 4)
            if p and first:
                place(frame, lay["tag_pack"], CX, 220, p[0], p[1])
        else:  # 13-15 s: end card
            f0 = 26 * BEAT
            frame = np.empty((H, W, 3), np.float32)
            frame[:] = ink
            g = np.zeros((H, W), np.float32)
            cv2.circle(g, (CX, 820), 520, 1.0, -1)
            g = cv2.GaussianBlur(g, (0, 0), 160)[..., None]
            frame = frame * (1 - 0.5 * g) + ember * 0.5 * g
            p = pop(None, f, f0, 7, 0.6)
            if p:
                em = cv2.resize(lay["emblem"], (720, 720), interpolation=cv2.INTER_AREA)
                place(frame, em, CX, 820, p[0], p[1])
            p = pop(None, f, f0 + 10, 6, 1.0)
            if p:
                place(frame, lay["tagline"], CX, 1340, 1.0, p[1])
            p = pop(None, f, f0 + 16, 6, 1.0)
            if p:
                place(frame, lay["sub"], CX, 1470, 1.0, p[1])
        # a one-frame white flash on every section change sells the cut
        if f in (4 * BEAT, 8 * BEAT, 20 * BEAT, 26 * BEAT):
            frame = frame * 0.4 + 255 * 0.6
        cv2.imwrite(os.path.join(fdir, f"{f:04d}.png"),
                    np.clip(frame, 0, 255).astype(np.uint8))
    wav = os.path.join(BUILD, "menu.wav")
    beat_audio(wav, total)
    return encode(fdir, wav, "rimontada_menu_reel.mp4")


# --------------------------------------------------------------------------
# Sound (all synthesised here: no third-party music)
# --------------------------------------------------------------------------
SR = 48000


def write_wav(path, out, drive=1.3, headroom=0.80):
    """Soft-clip limiter (tanh) then a peak ceiling ~ -1.9 dBFS (AAC overshoots)."""
    # gentle low-pass: single-sample clicks make the AAC encoder overshoot
    out = np.stack([np.convolve(out[:, c], [0.25, 0.5, 0.25], mode="same") for c in (0, 1)], 1)
    out = np.tanh(drive * out / (np.abs(out).max() + 1e-9)) / np.tanh(drive)
    out *= headroom
    with wave.open(path, "wb") as wv:
        wv.setnchannels(2)
        wv.setsampwidth(2)
        wv.setframerate(SR)
        wv.writeframes((out * 32767).astype(np.int16).tobytes())


class Mix:
    def __init__(self, seconds):
        self.n = int(seconds * SR)
        self.buf = np.zeros((self.n, 2))

    def add(self, sig, t, pan=0.0, gain=1.0):
        i = int(t * SR)
        if i >= self.n or i < 0:
            return
        s = sig[: self.n - i] * gain
        self.buf[i:i + len(s), 0] += s * (1 - pan)
        self.buf[i:i + len(s), 1] += s * (1 + pan)


def env_t(dur):
    return np.arange(int(dur * SR)) / SR


def kick():
    t = env_t(0.45)
    f = 48 + 110 * np.exp(-t / 0.035)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.16)


def clap(rng):
    t = env_t(0.25)
    n = rng.standard_normal(len(t))
    n = n - np.convolve(n, np.ones(6) / 6, mode="same")  # crude high-pass
    e = np.exp(-t / 0.06)
    for d in (0.0, 0.011, 0.022):  # the three-slap clap envelope
        e += 0.6 * np.exp(-np.clip(t - d, 0, None) / 0.008) * (t >= d)
    return n * e * 0.5


def hat(rng, open_=False):
    t = env_t(0.18 if open_ else 0.05)
    n = rng.standard_normal(len(t))
    n = n - np.convolve(n, np.ones(3) / 3, mode="same")
    return n * np.exp(-t / (0.06 if open_ else 0.012)) * 0.35


def bass(freq, dur):
    t = env_t(dur)
    saw = 2 * ((freq * t) % 1.0) - 1
    sub = np.sin(2 * np.pi * freq * t)
    sig = 0.35 * saw + 0.8 * sub
    sig = np.convolve(sig, np.ones(24) / 24, mode="same")  # soften the saw
    a = np.minimum(1, t / 0.005) * np.exp(-t / (dur * 0.9))
    return sig * a


def impact(rng):
    t = env_t(1.2)
    f = 40 + 60 * np.exp(-t / 0.06)
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.4)
    burst = rng.standard_normal(len(t)) * np.exp(-t / 0.08)
    burst = np.convolve(burst, np.ones(10) / 10, mode="same")
    return boom + 0.35 * burst


def riser(rng, dur):
    n = int(dur * SR)
    noise = rng.standard_normal(n)
    cut = np.linspace(0.01, 0.3, n) ** 1.5
    y = np.zeros(n)
    acc = 0.0
    for i in range(n):
        acc += cut[i] * (noise[i] - acc)
        y[i] = acc
    return y * np.linspace(0, 1, n) ** 2 / (np.abs(y).max() + 1e-9)


def tick_audio(path, cut_frames, total_frames, final_frame):
    """Decelerating ticks on every cut, a riser, and a hit on the last shot."""
    rng = np.random.default_rng(23)
    mx = Mix(total_frames / FPS + 0.05)
    ln = 0.16
    tt = env_t(ln)
    for f in cut_frames:
        t = f / FPS
        amp = (0.16 + 0.30 * t) if t < 1.0 else 0.62
        hi = 2600 - 900 * min(1.0, t / 6.0)
        click = np.diff(rng.standard_normal(len(tt)) * np.exp(-tt / 0.0022), prepend=0)
        tone = np.sin(2 * np.pi * hi * tt) * np.exp(-tt / 0.016)
        body = np.sin(2 * np.pi * (170 - 40 * min(1, t / 6)) * tt) * np.exp(-tt / 0.045)
        mx.add(0.30 * click + 0.40 * tone + 0.65 * body, t, rng.uniform(-0.22, 0.22), amp)
    tf = final_frame / FPS
    r = riser(rng, tf) * 0.16
    mx.buf[:len(r), 0] += r
    mx.buf[:len(r), 1] += r
    mx.add(impact(rng), tf)
    fade = int(0.05 * SR)
    mx.buf[-fade:] *= np.linspace(1, 0, fade)[:, None]
    write_wav(path, mx.buf, drive=2.2)


def beat_audio(path, total_frames):
    """120 BPM: intro bed, riser into the drop at 4 s, groove, impact on the end card."""
    rng = np.random.default_rng(5)
    dur = total_frames / FPS
    mx = Mix(dur + 0.05)
    spb = 0.5
    # A minor: A, F, C, G (one bar each, looping)
    roots = [55.0, 43.65, 65.41, 49.0]
    for b in range(int(dur / spb)):
        t = b * spb
        bar = b // 4
        if 2.0 <= t < 4.0:  # build: kicks every beat, getting louder
            mx.add(kick(), t, 0, 0.35 + 0.25 * (t - 2.0))
        elif 4.0 <= t < 13.0:  # groove
            mx.add(kick(), t, 0, 0.95)
            if b % 2 == 1:
                mx.add(clap(rng), t, 0.05, 0.55)
            mx.add(bass(roots[bar % 4], spb * 0.9), t, 0, 0.45)
        elif t < 2.0:  # storefront: soft bass pulse only
            mx.add(bass(roots[0], spb * 0.9), t, 0, 0.25)
        for k in (0.0, 0.25):
            if 4.0 <= t + k < 13.0:
                mx.add(hat(rng, open_=(k == 0.25 and b % 4 == 3)), t + k,
                       rng.uniform(-0.3, 0.3), 0.5)
    r = riser(rng, 2.0) * 0.22
    i0 = int(2.0 * SR)
    mx.buf[i0:i0 + len(r), 0] += r
    mx.buf[i0:i0 + len(r), 1] += r
    for t in (2.0, 4.0, 10.0):  # section hits
        mx.add(impact(rng) * 0.5, t)
    mx.add(impact(rng), 13.0)
    fade = int(0.6 * SR)
    mx.buf[-fade:] *= np.linspace(1, 0, fade)[:, None]
    write_wav(path, mx.buf, drive=2.4, headroom=0.62)


def encode(frames_dir, wav, name):
    os.makedirs(OUT, exist_ok=True)
    mp4 = os.path.join(OUT, name)
    subprocess.run([
        "ffmpeg", "-v", "error", "-y", "-framerate", str(FPS),
        "-i", os.path.join(frames_dir, "%04d.png"), "-i", wav,
        "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p",
        "-profile:v", "high", "-r", str(FPS), "-c:a", "aac", "-b:a", "192k",
        "-shortest", "-movflags", "+faststart", mp4], check=True)
    print("wrote", mp4)
    return mp4


def main():
    which = sys.argv[1:] or ["brand", "menu"]
    if "audio" in which:  # re-mix sound only and re-mux with the existing frames
        b = [MAIN_BOUNDS[i] for i in range(19)]
        cuts = sorted({a for _, a, _ in INTRO} | set(b[:-1]))
        tick_audio(os.path.join(BUILD, "brand.wav"), cuts, b[-1], final_frame=b[-2])
        encode(os.path.join(BUILD, "brand_frames"), os.path.join(BUILD, "brand.wav"),
               "rimontada_brand_reel.mp4")
        beat_audio(os.path.join(BUILD, "menu.wav"), 30 * BEAT)
        encode(os.path.join(BUILD, "menu_frames"), os.path.join(BUILD, "menu.wav"),
               "rimontada_menu_reel.mp4")
        return
    if "brand" in which:
        render_brand()
    if "menu" in which:
        render_menu()


if __name__ == "__main__":
    main()
