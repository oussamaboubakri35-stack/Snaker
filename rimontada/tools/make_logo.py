#!/usr/bin/env python3
"""Build the Rimontada identity: icon, emblem, wordmark and lockups (SVG + PNG).

Concept: "the hooded champion". The fighter from the original sign, reduced to
a gold hood with fire eyes in the shadow; the mask's top edge is a crown
(champion), and a rising fire stroke under the wordmark is the comeback
("remontada"). All text is converted to outlines, so the SVGs need no fonts.

Usage: python3 make_logo.py
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brandlib import (BRONZE, COAL, CREAM, EMBER, FIRE, GOLD, GOLD_LIGHT, INK, ROOT,  # noqa: E402
                      _font, render_svgs, shape, svg_doc, text_metrics, text_path)
from fontTools.pens.svgPathPen import SVGPathPen  # noqa: E402
from fontTools.pens.transformPen import TransformPen  # noqa: E402

OUT = os.path.join(ROOT, "logo")
os.makedirs(OUT, exist_ok=True)

DISPLAY = "Anton.ttf"
SUPPORT = "Oswald-Bold.ttf"
ARABIC = "Lalezar.ttf"
SKEW = -9  # italic shear of the wordmark (forward motion)

# --------------------------------------------------------------------------
# The hood mark, drawn on a 1000 x 1000 grid
# --------------------------------------------------------------------------
# Hood with shoulders (a bust, not a tent); the right half is the shaded side.
HOOD = ("M500 50 C602 104 724 236 752 414 C770 534 768 630 790 712 "
        "C852 752 932 786 962 860 L978 946 L22 946 L38 860 "
        "C68 786 148 752 210 712 C232 630 230 534 248 414 C276 236 398 104 500 50 Z")
HOOD_SHADE = ("M500 50 C602 104 724 236 752 414 C770 534 768 630 790 712 "
              "C852 752 932 786 962 860 L978 946 L500 946 L500 752 "
              "C572 718 622 672 642 602 C656 542 652 480 634 420 "
              "C614 350 562 290 500 236 Z")
# Angular, shield-like face opening in deep shadow.
FACE = ("M500 236 C562 290 614 350 634 420 C652 480 656 542 642 602 "
        "C622 672 572 718 500 752 C428 718 378 672 358 602 "
        "C344 542 348 480 366 420 C386 350 438 290 500 236 Z")
# Fierce eyes: inner corners lower than outer ones.
EYE_L = "M374 444 L486 494 L476 526 L390 496 Z"
EYE_R = "M626 444 L514 494 L524 526 L610 496 Z"
# Face mask: cloth pulled up to a point at the bridge of the nose.
MASK = ("M364 572 L500 538 L636 572 C640 628 604 690 500 734 "
        "C396 690 360 628 364 572 Z")
MASK_SEAM = "M497 552 L503 552 L503 726 L497 726 Z"
# Crown cut into the hood's forehead: the champion.
CROWN = ("M424 206 L428 146 L462 174 L500 118 L538 174 L572 146 L576 206 Z "
         "M424 214 L576 214 L576 230 L424 230 Z")


def hood_group(gold=GOLD, shade=BRONZE, face=INK, eyes=FIRE, mask=None, glow=True,
               crown=None):
    mask = mask or gold
    crown = crown or face
    glow_el = ""
    if glow:
        glow_el = (f'<g filter="url(#eyeglow)"><path d="{EYE_L}" fill="{eyes}"/>'
                   f'<path d="{EYE_R}" fill="{eyes}"/></g>')
    return (f'<path d="{HOOD}" fill="{gold}"/>'
            f'<path d="{HOOD_SHADE}" fill="{shade}"/>'
            f'<path d="{CROWN}" fill="{crown}"/>'
            f'<path d="{FACE}" fill="{face}"/>'
            f'{glow_el}<path d="{EYE_L}" fill="{eyes}"/><path d="{EYE_R}" fill="{eyes}"/>'
            f'<path d="{MASK}" fill="{mask}"/>'
            f'<path d="{MASK_SEAM}" fill="{face}" opacity="0.55"/>')


DEFS = ('<filter id="eyeglow" x="-50%" y="-200%" width="200%" height="500%">'
        '<feGaussianBlur stdDeviation="14"/></filter>'
        f'<radialGradient id="emberglow" cx="50%" cy="46%" r="50%">'
        f'<stop offset="0" stop-color="{EMBER}" stop-opacity="0.85"/>'
        f'<stop offset="0.55" stop-color="{EMBER}" stop-opacity="0.25"/>'
        f'<stop offset="1" stop-color="{EMBER}" stop-opacity="0"/></radialGradient>'
        '<clipPath id="inner"><circle cx="500" cy="500" r="398"/></clipPath>')


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------
def arc_text(text, font, size, cx, cy, r, where="top", tracking=0.0):
    """Outline text along a circle. top: baseline at r, glyphs point outward.
    bottom: baseline at r, glyphs point inward, reading left to right."""
    _, tt, gs, upem = _font(font)
    placed, width = shape(text, font, size, tracking)
    s = size / upem
    pen = SVGPathPen(gs)
    hmtx = tt["hmtx"]
    for name, gx, _ in placed:
        adv = hmtx[name][0] * s
        mid = gx + adv / 2 - width / 2
        if where == "top":
            th = -math.pi / 2 + mid / r
            T = (-math.sin(th), math.cos(th))
            O = (math.cos(th), math.sin(th))
        else:
            th = math.pi / 2 - mid / r
            T = (math.sin(th), -math.cos(th))
            O = (-math.cos(th), -math.sin(th))
        px, py = cx + r * math.cos(th), cy + r * math.sin(th)
        ox, oy = px - T[0] * adv / 2, py - T[1] * adv / 2
        gs[name].draw(TransformPen(pen, (s * T[0], s * T[1], s * O[0], s * O[1], ox, oy)))
    return pen.getCommands()


def fit_size(text, font, width, tracking=0.0):
    _, w = shape(text, font, 100, tracking * 100 / 100)
    return 100 * width / w


def star(cx, cy, r, color):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append(f"{cx + rr * math.cos(a):.1f},{cy + rr * math.sin(a):.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="{color}"/>'


def flame(x, yb, w, h, lean):
    """One flame tongue: wide base at yb, curved sides, sharp tip leaning sideways."""
    tx, ty = x + lean, yb - h
    return (f"M{x - w / 2:.1f} {yb:.1f} "
            f"C{x - w * .66:.1f} {yb - h * .36:.1f} {x - w * .02 + lean * .45:.1f} {yb - h * .52:.1f} "
            f"{tx:.1f} {ty:.1f} "
            f"C{x + w * .30 + lean * .55:.1f} {yb - h * .60:.1f} {x + w * .66:.1f} {yb - h * .30:.1f} "
            f"{x + w / 2:.1f} {yb:.1f} Z")


# (x, base width, height, lean) for the fire rising behind the hood
FLAMES = [(140, 150, 290, -60), (212, 150, 450, -30), (288, 150, 540, -55),
          (360, 140, 410, 20), (432, 140, 580, -25), (500, 150, 640, 15),
          (570, 140, 560, 35), (642, 140, 420, -20), (714, 150, 545, 55),
          (790, 150, 440, 30), (862, 150, 300, 60)]


def fire(yb, layers=((FIRE, 1.0, 1.0), (GOLD, .62, .70), (GOLD_LIGHT, .34, .45))):
    out = []
    for col, kw, kh in layers:
        d = " ".join(flame(x, yb, w * kw, h * kh, lean * kh) for x, w, h, lean in FLAMES)
        out.append(f'<path d="{d}" fill="{col}"/>')
    return "".join(out)


def skew_box(x0, y0, x1, y1, skew):
    k = math.tan(math.radians(-skew))
    h = y1 - y0
    return (f"M{x0 + k * h:.1f} {y0} L{x1 + k * h:.1f} {y0} L{x1:.1f} {y1} L{x0:.1f} {y1} Z")


def rising_stroke(x0, y0, x1, y1, t0, t1, color):
    """A stroke that climbs from left to right and thickens: the comeback."""
    return (f'<path d="M{x0} {y0} L{x1} {y1 - t1} L{x1 + t1 * 0.9} {y1 - t1 / 2} '
            f'L{x1} {y1} L{x0} {y0 + t0} Z" fill="{color}"/>')


# --------------------------------------------------------------------------
# Assets
# --------------------------------------------------------------------------
def icon_svg(bg=None, **kw):
    return svg_doc(1000, 1000, hood_group(**kw), bg=bg, defs=DEFS)


def emblem_svg(mono=None):
    """Round emblem. mono: None (full colour) or a single colour for stamps."""
    g = mono or GOLD
    parts = []
    if not mono:
        parts.append(f'<circle cx="500" cy="500" r="492" fill="{INK}"/>')
        parts.append('<circle cx="500" cy="500" r="398" fill="#16100D"/>')
        parts.append('<g clip-path="url(#inner)">'
                     '<circle cx="500" cy="470" r="400" fill="url(#emberglow)"/>'
                     f'{fire(700)}</g>')
    parts.append(f'<circle cx="500" cy="500" r="483" fill="none" stroke="{g}" stroke-width="12"/>')
    parts.append(f'<circle cx="500" cy="500" r="401" fill="none" stroke="{g}" stroke-width="5"/>')
    top = arc_text("FAST FOOD", SUPPORT, 58, 500, 500, 420, "top", tracking=16)
    bot = arc_text("CHEZ FEIZ", SUPPORT, 58, 500, 500, 463, "bottom", tracking=16)
    parts.append(f'<path d="{top}" fill="{g}"/><path d="{bot}" fill="{g}"/>')
    for x in (58 + 3, 942 - 3):
        parts.append(star(x, 500, 16, g))
    # hood, scaled into the inner disk, base resting on the banner
    sc = 0.56
    tx, ty = 500 - 500 * sc, 646 - 942 * sc
    if mono:
        hood = hood_group(gold=mono, shade=mono, face="#FFFFFF", eyes=mono, mask=mono,
                          glow=False, crown="#FFFFFF")
    else:
        hood = hood_group()
    parts.append(f'<g transform="translate({tx:.1f} {ty:.1f}) scale({sc})">{hood}</g>')
    # banner with the wordmark
    parts.append(f'<path d="{skew_box(70, 626, 930, 770, SKEW)}" fill="{g}"/>')
    if not mono:
        parts.append(f'<path d="{skew_box(86, 638, 914, 758, SKEW)}" fill="none" '
                     f'stroke="{INK}" stroke-width="4"/>')
    cap = 100
    size = cap / text_metrics("RIMONTADA", DISPLAY, 1)["cap"]
    d, _ = text_path("RIMONTADA", DISPLAY, size, 506, 698 + cap / 2, anchor="middle",
                     skew=SKEW, tracking=10)
    parts.append(f'<path d="{d}" fill="{"#FFFFFF" if mono else INK}"/>')
    # Arabic name under the banner
    da, _ = text_path("فايز", ARABIC, 118, 500, 872, anchor="middle")
    parts.append(f'<path d="{da}" fill="{g}"/>')
    body = "".join(parts)
    return svg_doc(1000, 1000, body, defs=DEFS)


def wordmark_svg(color=GOLD, accent=FIRE, tagline=CREAM, w=1800, h=520, bg=None):
    size = fit_size("RIMONTADA", DISPLAY, 1640)
    m = text_metrics("RIMONTADA", DISPLAY, size)
    base = 60 + m["cap"]
    d, width = text_path("RIMONTADA", DISPLAY, size, 90, base, skew=SKEW)
    parts = [f'<path d="{d}" fill="{color}"/>']
    parts.append(rising_stroke(80, base + 70, 1690, base + 24, 10, 38, accent))
    t, _ = text_path("FAST FOOD  ·  CHEZ FEIZ", SUPPORT, 62, 92, base + 150, tracking=14)
    parts.append(f'<path d="{t}" fill="{tagline}"/>')
    ta, _ = text_path("ريمونتادا · فايز", ARABIC, 84, 1700, base + 156, anchor="end")
    parts.append(f'<path d="{ta}" fill="{color}"/>')
    return svg_doc(w, h, "".join(parts), bg=bg)


def lockup_svg(bg=None, w=2600, h=760):
    """Horizontal lockup: hood icon + wordmark block."""
    sc = 0.68
    icon = f'<g transform="translate(40 {380 - 500 * sc:.1f}) scale({sc})">{hood_group()}</g>'
    size = fit_size("RIMONTADA", DISPLAY, 1720)
    m = text_metrics("RIMONTADA", DISPLAY, size)
    x0 = 790
    base = 380 + m["cap"] / 2 - 70
    d, _ = text_path("RIMONTADA", DISPLAY, size, x0, base, skew=SKEW)
    parts = [icon, f'<path d="{d}" fill="{GOLD}"/>',
             rising_stroke(x0 - 10, base + 62, x0 + 1700, base + 20, 9, 34, FIRE)]
    t, _ = text_path("FAST FOOD  ·  CHEZ FEIZ", SUPPORT, 60, x0 + 4, base + 150, tracking=14)
    parts.append(f'<path d="{t}" fill="{CREAM}"/>')
    ta, _ = text_path("ريمونتادا · فايز", ARABIC, 80, x0 + 1712, base + 156, anchor="end")
    parts.append(f'<path d="{ta}" fill="{GOLD}"/>')
    return svg_doc(w, h, "".join(parts), bg=bg, defs=DEFS)


def arabic_lockup_svg(bg=None, w=1400, h=900):
    sc = 0.46
    icon = f'<g transform="translate({700 - 500 * sc:.1f} 30) scale({sc})">{hood_group()}</g>'
    d, _ = text_path("ريمونتادا", ARABIC, 230, 700, 690, anchor="middle")
    t, _ = text_path("فاست فود  ·  فايز", ARABIC, 92, 700, 840, anchor="middle")
    return svg_doc(w, h, icon + f'<path d="{d}" fill="{GOLD}"/><path d="{t}" fill="{CREAM}"/>',
                   bg=bg, defs=DEFS)


def main():
    files = {
        "icon_gold.svg": (icon_svg(), 1000, 1000),
        "icon_on_black.svg": (icon_svg(bg=INK), 1000, 1000),
        "icon_black.svg": (icon_svg(gold=INK, shade=INK, face=CREAM, eyes=FIRE, mask=INK,
                                    glow=False, crown=CREAM, bg=None), 1000, 1000),
        "emblem.svg": (emblem_svg(), 1000, 1000),
        "emblem_mono_black.svg": (emblem_svg(mono=INK), 1000, 1000),
        "wordmark_gold.svg": (wordmark_svg(), 1800, 520),
        "wordmark_on_black.svg": (wordmark_svg(bg=INK), 1800, 520),
        "wordmark_black.svg": (wordmark_svg(color=INK, accent=FIRE, tagline=INK), 1800, 520),
        "lockup_horizontal.svg": (lockup_svg(), 2600, 760),
        "lockup_horizontal_on_black.svg": (lockup_svg(bg=INK), 2600, 760),
        "lockup_arabic.svg": (arabic_lockup_svg(), 1400, 900),
        "lockup_arabic_on_black.svg": (arabic_lockup_svg(bg=INK), 1400, 900),
    }
    jobs = []
    for name, (svg, w, h) in files.items():
        p = os.path.join(OUT, name)
        with open(p, "w") as fh:
            fh.write(svg)
        scale = 2 if max(w, h) <= 1000 else 1
        jobs.append({"svg": p, "png": p[:-4] + ".png", "w": w, "h": h, "scale": scale})
    render_svgs(jobs)
    print("wrote", len(files), "logo files to", OUT)


if __name__ == "__main__":
    main()
