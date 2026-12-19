#!/usr/bin/env python3
"""Shop signage in the new identity: fascia, bilingual menu panel, wall poster.

Usage: python3 make_signage.py   (writes rimontada/signage/*.svg + .png)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brandlib import (BRONZE, CREAM, EMBER, FIRE, GOLD, INK, ROOT, render_svgs,  # noqa: E402
                      svg_doc, text_metrics, text_path)
from make_logo import (ARABIC, DEFS, DISPLAY, SKEW, SUPPORT, emblem_svg, fire,  # noqa: E402
                       hood_group, rising_stroke)

OUT = os.path.join(ROOT, "signage")
os.makedirs(OUT, exist_ok=True)

MENU = [("PIZZA", "بيتزا"), ("TABOUNA", "طابونة"), ("CORNÉ", "كورني"),
        ("MAKLOUB", "مقلوب"), ("TACOS", "تاكوس"), ("LIBANAIS", "لبناني")]


def nest(svg, x, y, w, h):
    """Place a full <svg> document inside another one."""
    head, rest = svg.split(">", 1)
    vb = head[head.index('viewBox="'):].split('"')[1]
    return f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="{vb}">{rest}'


def board_bg(w, h, glow_y=None):
    g = glow_y if glow_y is not None else h / 2
    return (f'<defs><linearGradient id="board" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="#17110D"/><stop offset="1" stop-color="#0B0807"/>'
            f'</linearGradient><radialGradient id="warm" cx="50%" cy="{g / h * 100:.0f}%" r="60%">'
            f'<stop offset="0" stop-color="{EMBER}" stop-opacity="0.22"/>'
            f'<stop offset="1" stop-color="{EMBER}" stop-opacity="0"/></radialGradient></defs>'
            f'<rect width="{w}" height="{h}" fill="url(#board)"/>'
            f'<rect width="{w}" height="{h}" fill="url(#warm)"/>')


def fascia():
    w, h = 3180, 400
    p = [board_bg(w, h)]
    p.append(f'<rect x="14" y="14" width="{w - 28}" height="{h - 28}" fill="none" '
             f'stroke="{BRONZE}" stroke-width="4"/>')
    p.append(nest(emblem_svg(), 70, 22, 356, 356))
    cap = 196
    size = cap / text_metrics("RIMONTADA", DISPLAY, 1)["cap"]
    d, width = text_path("RIMONTADA", DISPLAY, size, 1505, 52 + cap, anchor="middle",
                         skew=SKEW, tracking=14)
    x0 = 1505 - width / 2
    p.append(f'<path d="{d}" fill="{GOLD}"/>')
    p.append(rising_stroke(x0 - 6, 52 + cap + 46, x0 + width + 10, 52 + cap + 12, 7, 26, FIRE))
    t, _ = text_path("FAST FOOD  ·  CHEZ FEIZ", SUPPORT, 50, 1505, 368, anchor="middle",
                     tracking=16)
    p.append(f'<path d="{t}" fill="{CREAM}"/>')
    a, _ = text_path("ريمونتادا", ARABIC, 150, 2830, 225, anchor="middle")
    b, _ = text_path("فايز", ARABIC, 96, 2830, 345, anchor="middle")
    p.append(f'<path d="{a}" fill="{GOLD}"/><path d="{b}" fill="{CREAM}"/>')
    p.append(f'<rect x="2475" y="70" width="4" height="260" fill="{BRONZE}"/>')
    p.append(f'<rect x="530" y="70" width="4" height="260" fill="{BRONZE}"/>')
    return svg_doc(w, h, "".join(p), defs=DEFS), w, h


def menu_panel():
    w, h = 800, 2040
    p = [board_bg(w, h, glow_y=520)]
    p.append(f'<rect x="18" y="18" width="{w - 36}" height="{h - 36}" fill="none" '
             f'stroke="{BRONZE}" stroke-width="5"/>')
    sc = 0.36
    p.append(f'<g transform="translate({400 - 500 * sc:.0f} 70) scale({sc})">{hood_group()}</g>')
    t, _ = text_path("MENU", SUPPORT, 64, 400, 470, anchor="middle", tracking=22)
    p.append(f'<path d="{t}" fill="{CREAM}"/>')
    p.append(rising_stroke(250, 512, 550, 500, 4, 12, FIRE))
    y = 650
    for i, (lat, ar) in enumerate(MENU):
        big = i == 0
        cap = 110 if big else 78
        size = cap / text_metrics(lat, DISPLAY, 1)["cap"]
        d, _ = text_path(lat, DISPLAY, size, 400, y, anchor="middle", skew=SKEW, tracking=6)
        p.append(f'<path d="{d}" fill="{GOLD}"/>')
        a, _ = text_path(ar, ARABIC, 64 if big else 54, 400, y + (92 if big else 78),
                         anchor="middle")
        p.append(f'<path d="{a}" fill="{CREAM}" opacity="0.92"/>')
        sep = y + (150 if big else 128)
        y += 262 if big else 232
        if i < len(MENU) - 1:
            p.append(f'<path d="M376 {sep} L400 {sep - 10} L424 {sep} L400 {sep + 10} Z" '
                     f'fill="{FIRE}"/>')
    return svg_doc(w, h, "".join(p), defs=DEFS), w, h


def wall_poster():
    w, h = 1000, 1000
    p = [board_bg(w, h, glow_y=420)]
    p.append(f'<g opacity="0.85" transform="translate(0 -60) scale(1 1.06)">{fire(1000)}</g>')
    p.append(nest(emblem_svg(), 90, 50, 820, 820))
    t, _ = text_path("جيعان؟ اعمل ريمونتادا", ARABIC, 64, 500, 962, anchor="middle")
    p.append(f'<path d="{t}" fill="{CREAM}"/>')
    return svg_doc(w, h, "".join(p), defs=DEFS), w, h


def main():
    jobs = []
    for name, fn in (("fascia", fascia), ("menu_panel", menu_panel), ("wall_poster", wall_poster)):
        svg, w, h = fn()
        path = os.path.join(OUT, name + ".svg")
        with open(path, "w") as fh:
            fh.write(svg)
        jobs.append({"svg": path, "png": path[:-4] + ".png", "w": w, "h": h, "scale": 1})
    render_svgs(jobs)
    print("wrote signage to", OUT)


if __name__ == "__main__":
    main()
