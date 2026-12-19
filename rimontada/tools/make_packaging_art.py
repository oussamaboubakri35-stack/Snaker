#!/usr/bin/env python3
"""Flat print artwork for the packaging mockups (pizza box, cup, takeaway bag).

Writes rimontada/packaging/art/*.svg + .png, plus a gold-foil mask per print
(white where the print is gold) that the Blender scene uses to make the gold
look hot-stamped instead of flat ink.

Usage: python3 make_packaging_art.py
"""
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brandlib import (BRONZE, COAL, CREAM, FIRE, GOLD, INK, ROOT, render_svgs,  # noqa: E402
                      svg_doc, text_metrics, text_path)
from make_logo import (ARABIC, CROWN, DEFS, DISPLAY, SKEW, SUPPORT, emblem_svg,  # noqa: E402
                       fire, hood_group, rising_stroke)
from make_signage import MENU, nest  # noqa: E402

OUT = os.path.join(ROOT, "packaging", "art")
os.makedirs(OUT, exist_ok=True)

# Cup geometry (metres) shared with render_packaging.py: the wrap is laid out so
# that one texture pixel is the same size on the cup surface everywhere.
CUP_R_BOTTOM, CUP_R_TOP, CUP_H = 0.034, 0.045, 0.112


def crown_pattern(pid, step, scale, color):
    """Tiled crowns (from the logo) as a quiet background texture."""
    c = f'<path d="{CROWN}" fill="{color}" transform="translate({-424 * scale:.1f} ' \
        f'{-118 * scale:.1f}) scale({scale})"/>'
    return (f'<pattern id="{pid}" width="{step}" height="{step}" patternUnits="userSpaceOnUse" '
            f'patternTransform="rotate(-12)">'
            f'<g transform="translate({step * .15:.0f} {step * .2:.0f})">{c}</g>'
            f'<g transform="translate({step * .65:.0f} {step * .7:.0f})">{c}</g></pattern>')


def cap_text(text, font, cap, x, y, color, anchor="middle", skew=0.0, tracking=0.0):
    size = cap / text_metrics(text, font, 1)["cap"]
    d, w = text_path(text, font, size, x, y, anchor=anchor, skew=skew, tracking=tracking)
    return f'<path d="{d}" fill="{color}"/>', w


def pizza_lid():
    w = h = 1600
    defs = DEFS + crown_pattern("crowns", 150, 0.42, "#1D1713")
    p = [f'<rect width="{w}" height="{h}" fill="{INK}"/>',
         f'<rect width="{w}" height="{h}" fill="url(#crowns)"/>',
         f'<rect x="52" y="52" width="{w - 104}" height="{h - 104}" fill="none" '
         f'stroke="{GOLD}" stroke-width="8"/>',
         f'<rect x="72" y="72" width="{w - 144}" height="{h - 144}" fill="none" '
         f'stroke="{GOLD}" stroke-width="2.5"/>']
    t, _ = cap_text("PIZZA  ·  TABOUNA  ·  MAKLOUB", SUPPORT, 40, 800, 200, CREAM, tracking=10)
    p.append(t)
    p.append(f'<circle cx="800" cy="790" r="520" fill="{COAL}" opacity="0.65"/>')
    p.append(nest(emblem_svg(), 330, 320, 940, 940))
    a, _ = text_path("جيعان؟ اعمل ريمونتادا", ARABIC, 86, 800, 1430, anchor="middle")
    p.append(f'<path d="{a}" fill="{GOLD}"/>')
    p.append(rising_stroke(560, 1478, 1040, 1466, 4, 12, FIRE))
    return svg_doc(w, h, "".join(p), defs=defs), w, h


def box_side():
    """Band printed on each side of the pizza box (33 x 4.5 cm -> 1600 x 220 px)."""
    w, h = 1600, 220
    p = [f'<rect width="{w}" height="{h}" fill="{INK}"/>',
         f'<rect y="14" width="{w}" height="3" fill="{BRONZE}"/>',
         f'<rect y="{h - 17}" width="{w}" height="3" fill="{BRONZE}"/>']
    t, tw = cap_text("RIMONTADA", DISPLAY, 74, 420, 122, GOLD, skew=SKEW, tracking=8)
    p.append(t)
    p.append(rising_stroke(420 - tw / 2, 156, 420 + tw / 2 + 6, 144, 3, 9, FIRE))
    s, _ = cap_text("FAST FOOD · CHEZ FEIZ", SUPPORT, 18, 420, 188, CREAM, tracking=6)
    p.append(s)
    p.append(f'<path d="M800 96 L812 110 L800 124 L788 110 Z" fill="{FIRE}"/>')
    a, _ = text_path("ريمونتادا · فايز", ARABIC, 96, 1180, 150, anchor="middle")
    p.append(f'<path d="{a}" fill="{GOLD}"/>')
    return svg_doc(w, h, "".join(p), defs=DEFS), w, h


def cup_wrap():
    """Cup sleeve. u = arc length at the rim, so the front stays undistorted."""
    import math
    slant = math.hypot(CUP_H, CUP_R_TOP - CUP_R_BOTTOM)
    w = 2560
    h = round(w * slant / (2 * math.pi * CUP_R_TOP))
    p = [f'<rect width="{w}" height="{h}" fill="{INK}"/>',
         f'<g transform="translate(0 {h - 70 - 420}) scale(2.56 0.42)">'
         f'<g opacity="0.95">{fire(1000)}</g></g>',
         f'<rect y="{h - 70}" width="{w}" height="70" fill="{GOLD}"/>',
         f'<rect y="0" width="{w}" height="34" fill="{GOLD}"/>',
         f'<rect y="46" width="{w}" height="5" fill="{GOLD}"/>']
    # front: emblem
    p.append(nest(emblem_svg(), w / 2 - 290, 110, 580, 580))
    # sides: vertical wordmark + arabic
    for cx in (w * 0.25, w * 0.75):
        t, _ = cap_text("RIMONTADA", DISPLAY, 70, 0, 0, GOLD, skew=SKEW, tracking=6)
        p.append(f'<g transform="translate({cx:.0f} {h * 0.42:.0f}) rotate(-90)">'
                 f'<g transform="translate(0 26)">{t}</g></g>')
        a, _ = text_path("فايز", ARABIC, 120, cx + 150, h * 0.5, anchor="middle")
        p.append(f'<path d="{a}" fill="{CREAM}"/>')
    return svg_doc(w, h, "".join(p), defs=DEFS), w, h


def bag_print():
    """Two-colour print (ink + fire red) on kraft; transparent background."""
    w, h = 1000, 1300
    p = [nest(emblem_svg(mono=INK), 130, 120, 740, 740)]
    t, tw = cap_text("RIMONTADA", DISPLAY, 112, 500, 1010, INK, skew=SKEW, tracking=10)
    p.append(t)
    p.append(rising_stroke(500 - tw / 2, 1058, 500 + tw / 2 + 8, 1040, 4, 14, FIRE))
    s, _ = cap_text("FAST FOOD  ·  CHEZ FEIZ", SUPPORT, 34, 500, 1128, INK, tracking=12)
    p.append(s)
    a, _ = text_path("جيعان؟ اعمل ريمونتادا", ARABIC, 62, 500, 1230, anchor="middle")
    p.append(f'<path d="{a}" fill="{INK}"/>')
    return svg_doc(w, h, "".join(p)), w, h


def bag_side():
    w, h = 600, 1300
    p = []
    for i, (lat, ar) in enumerate(MENU):
        y = 210 + i * 170
        t, _ = cap_text(lat, DISPLAY, 50, 300, y, INK, skew=SKEW, tracking=6)
        a, _ = text_path(ar, ARABIC, 44, 300, y + 62, anchor="middle")
        p.append(t + f'<path d="{a}" fill="{INK}"/>')
    sc = 0.16
    p.append(f'<g transform="translate({300 - 500 * sc:.0f} 1105) scale({sc})">'
             f'{hood_group(gold=INK, shade=INK, face="#FFFFFF", eyes=FIRE, mask=INK, glow=False, crown="#FFFFFF")}</g>')
    return svg_doc(w, h, "".join(p), defs=DEFS), w, h


def foil_mask(png, out):
    """White where the artwork is gold/yellow (hue ~ 35-50 deg, saturated, bright)."""
    im = cv2.imread(png, cv2.IMREAD_UNCHANGED)
    bgr = im[..., :3]
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV).astype(np.float32)
    hue, sat, val = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    m = ((hue > 14) & (hue < 30) & (sat > 110) & (val > 150)).astype(np.float32)
    if im.shape[2] == 4:
        m *= im[..., 3].astype(np.float32) / 255
    m = cv2.GaussianBlur(m, (0, 0), 0.8)
    cv2.imwrite(out, (m * 255).astype(np.uint8))


def main():
    jobs = []
    for name, fn in (("pizza_lid", pizza_lid), ("box_side", box_side), ("cup_wrap", cup_wrap),
                     ("bag_print", bag_print), ("bag_side", bag_side)):
        svg, w, h = fn()
        path = os.path.join(OUT, name + ".svg")
        with open(path, "w") as fh:
            fh.write(svg)
        jobs.append({"svg": path, "png": path[:-4] + ".png", "w": w, "h": h, "scale": 1})
    render_svgs(jobs)
    for name in ("pizza_lid", "box_side", "cup_wrap"):
        foil_mask(os.path.join(OUT, name + ".png"), os.path.join(OUT, name + "_foil.png"))
    print("wrote packaging art to", OUT)


if __name__ == "__main__":
    main()
