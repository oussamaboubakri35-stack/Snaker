#!/usr/bin/env python3
"""One-page brand board: logo, icon variants, palette, type, signage and packaging.

Usage: python3 make_board.py   (writes rimontada/rimontada_brand_board.png)
Run after make_logo.py, make_signage.py, make_photo_mockups.py, render_packaging.py.
"""
import base64
import os
import sys

import cv2

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brandlib import (COAL, CREAM, EMBER, FIRE, GOLD, INK, ROOT, render_svg,  # noqa: E402
                      svg_doc, text_path)
from make_logo import ARABIC, DEFS, DISPLAY, SKEW, SUPPORT, hood_group  # noqa: E402
from make_packaging_art import cap_text  # noqa: E402

BW, BH = 2400, 3540
M = 60  # outer margin


def data_uri(path, w, h, jpeg=False):
    im = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    im = cv2.resize(im, (int(w), int(h)), interpolation=cv2.INTER_AREA)
    ok, buf = cv2.imencode(".jpg" if jpeg else ".png", im,
                           [cv2.IMWRITE_JPEG_QUALITY, 90] if jpeg else [])
    mime = "image/jpeg" if jpeg else "image/png"
    return f"data:{mime};base64,{base64.b64encode(buf).decode()}"


def img(path, x, y, w, h, jpeg=False):
    return (f'<image x="{x}" y="{y}" width="{w}" height="{h}" '
            f'href="{data_uri(path, w, h, jpeg)}"/>')


def fit(path, w=None, h=None):
    im = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    ih, iw = im.shape[:2]
    if w is not None:
        return w, w * ih / iw
    return h * iw / ih, h


def label(text, x, y, color=CREAM):
    t, _ = cap_text(text, SUPPORT, 26, x, y, color, anchor="start", tracking=10)
    return t


def p_(*parts):
    return os.path.join(ROOT, *parts)


def board():
    s = [f'<rect width="{BW}" height="{BH}" fill="{INK}"/>']
    # header
    t, _ = cap_text("RIMONTADA", DISPLAY, 70, M, 130, GOLD, anchor="start", skew=SKEW,
                    tracking=8)
    sub, _ = cap_text("BRAND SYSTEM  ·  FAST FOOD  ·  CHEZ FEIZ", SUPPORT, 28, M + 520, 128,
                      CREAM, anchor="start", tracking=10)
    a, _ = text_path("ريمونتادا · فايز", ARABIC, 70, BW - M, 140, anchor="end")
    s += [t, sub, f'<path d="{a}" fill="{GOLD}"/>',
          f'<rect x="{M}" y="180" width="{BW - 2 * M}" height="3" fill="{GOLD}"/>']

    # logo + lockup + icon variants
    y0 = 230
    s.append(f'<rect x="{M}" y="{y0}" width="900" height="900" fill="{COAL}"/>')
    s.append(img(p_("logo", "emblem.png"), M + 60, y0 + 60, 780, 780))
    s.append(label("EMBLEM", M + 30, y0 + 60))
    x1 = M + 960
    lw, lh = fit(p_("logo", "lockup_horizontal_on_black.png"), w=BW - M - x1)
    s.append(f'<rect x="{x1}" y="{y0}" width="{BW - M - x1}" height="{lh:.0f}" fill="#000"/>')
    s.append(img(p_("logo", "lockup_horizontal_on_black.png"), x1, y0, lw, lh))
    ty = y0 + lh + 40
    tile = (BW - M - x1 - 2 * 30) / 3
    variants = [(INK, dict()), (GOLD, dict(gold=INK, shade=COAL, face=GOLD, eyes=FIRE, mask=INK,
                                           glow=False, crown=GOLD)),
                (FIRE, dict(gold=CREAM, shade="#E4D4BB", face=INK, eyes=FIRE, mask=CREAM,
                            glow=False, crown=INK))]
    for i, (bg, kw) in enumerate(variants):
        x = x1 + i * (tile + 30)
        sc = tile * 0.7 / 1000
        s.append(f'<rect x="{x:.0f}" y="{ty:.0f}" width="{tile:.0f}" height="{tile:.0f}" '
                 f'fill="{bg}"/>')
        s.append(f'<g transform="translate({x + tile * 0.15:.1f} {ty + tile * 0.15:.1f}) '
                 f'scale({sc:.4f})">{hood_group(**kw)}</g>')
    s.append(label("ICON", x1 + 20, ty + 46, CREAM))

    # palette
    y1 = y0 + 960
    s.append(label("COLOURS", M, y1))
    chips = [("INK", INK), ("COAL", COAL), ("GOLD", GOLD), ("FIRE", FIRE), ("EMBER", EMBER),
             ("CREAM", CREAM)]
    cw = (BW - 2 * M - 5 * 20) / 6
    for i, (name, col) in enumerate(chips):
        x = M + i * (cw + 20)
        s.append(f'<rect x="{x:.0f}" y="{y1 + 30}" width="{cw:.0f}" height="230" fill="{col}" '
                 f'stroke="#3A302A" stroke-width="2"/>')
        txt = INK if col in (GOLD, CREAM) else CREAM
        a, _ = cap_text(name, SUPPORT, 30, x + 24, y1 + 200, txt, anchor="start", tracking=8)
        b, _ = cap_text(col, SUPPORT, 22, x + 24, y1 + 240, txt, anchor="start", tracking=4)
        s += [a, b]

    # type
    y2 = y1 + 330
    s.append(label("TYPE", M, y2))
    specimens = [("Anton", DISPLAY, "RIMONTADA", GOLD), ("Oswald", SUPPORT,
                                                          "FAST FOOD", CREAM)]
    x = M
    for name, font, sample, col in specimens:
        t, w = cap_text(sample, font, 84, x, y2 + 150, col, anchor="start",
                        skew=SKEW if font == DISPLAY else 0, tracking=8)
        n, _ = cap_text(name.upper(), SUPPORT, 22, x, y2 + 200, "#8C7F72", anchor="start",
                        tracking=8)
        s += [t, n]
        x += w + 120
    a, _ = text_path("ريمونتادا فايز", ARABIC, 116, BW - M, y2 + 138, anchor="end")
    n, _ = cap_text("LALEZAR", SUPPORT, 22, BW - M, y2 + 212, "#8C7F72", anchor="end",
                    tracking=8)
    s += [f'<path d="{a}" fill="{GOLD}"/>', n]

    # signage on the real shop
    y3 = y2 + 270
    s.append(label("SIGNAGE  ·  ON THE REAL STOREFRONT", M, y3))
    # three images side by side at one height that fills the width exactly
    ratios = [2016 / 1512, 1512 / 2016, 800 / 2040]
    hh = (BW - 2 * M - 40) / sum(ratios)
    sw, _ = fit(p_("mockups", "storefront_after.jpg"), h=hh)
    s.append(img(p_("mockups", "storefront_after.jpg"), M, y3 + 30, sw, hh, jpeg=True))
    iw, _ = fit(p_("mockups", "interior_after.jpg"), h=hh)
    s.append(img(p_("mockups", "interior_after.jpg"), M + sw + 20, y3 + 30, iw, hh, jpeg=True))
    mw = hh * 800 / 2040
    s.append(img(p_("signage", "menu_panel.png"), BW - M - mw, y3 + 30, mw, hh))

    # packaging
    y4 = y3 + 30 + hh + 60
    s.append(label("PACKAGING", M, y4))
    ph = 600
    files = [("packaging_hero.png", True), ("packaging_bag.png", True),
             ("packaging_lid.png", True)]
    widths = [fit(p_("packaging", f), h=ph)[0] for f, _ in files]
    gap = (BW - 2 * M - sum(widths)) / 2
    x = M
    for (f, jp), w in zip(files, widths):
        s.append(img(p_("packaging", f), x, y4 + 30, w, ph, jpeg=jp))
        x += w + gap

    foot, _ = cap_text("CONCEPT PROPOSAL  ·  NOT A TRADEMARK SEARCH", SUPPORT, 20, BW - M,
                       BH - 40, "#6E6359", anchor="end", tracking=8)
    s.append(foot)
    return svg_doc(BW, BH, "".join(s), defs=DEFS)


def main():
    svg = board()
    out_svg = p_("build", "board.svg")
    os.makedirs(os.path.dirname(out_svg), exist_ok=True)
    with open(out_svg, "w") as fh:
        fh.write(svg)
    png = p_("rimontada_brand_board.png")
    render_svg(out_svg, png, BW, BH)
    im = cv2.imread(png)
    cv2.imwrite(p_("rimontada_brand_board.jpg"), im, [cv2.IMWRITE_JPEG_QUALITY, 90])
    os.remove(png)
    print("wrote", p_("rimontada_brand_board.jpg"))


if __name__ == "__main__":
    main()
