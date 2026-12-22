"""Four logo concepts, each exported as mark, lockups, app icon and a
presentation board (SVG + PNG). Text is converted to outlines.

    python3 tools/make_logos.py
"""
import math
import os

from brandlib import render_svgs, svg_doc, text_metrics, text_path

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = {
    "archivo": "ArchivoBlack.ttf", "kufi": "ReemKufi-Bold.ttf", "serif": "DMSerifDisplay.ttf",
    "inter": "Inter-Medium.ttf", "inter6": "Inter-SemiBold.ttf", "grotesk": "SpaceGrotesk-Bold.ttf",
    "unb": "Unbounded-ExtraBold.ttf", "amiri": "Amiri-Bold.ttf",
}


def T(text, font, size, x, y, fill, anchor="start", tracking=0.0, skew=0.0):
    d, w = text_path(text, F[font], size, x, y, anchor=anchor, tracking=tracking, skew=skew)
    return f'<path d="{d}" fill="{fill}"/>', w


def width(text, font, size, tracking=0.0):
    return text_metrics(text, F[font], size)["width"] + tracking * (len(text) - 1)


def cap(font, size):
    return text_metrics("H", F[font], size)["cap"]


# ---------------------------------------------------------------- marks
# Every mark is drawn on a 1000 x 1000 grid and returns SVG body markup.

def rimontada_mark(c):
    """A heavy R whose bowl hides a crown in negative space; the leg kicks out in red."""
    bowl = ("M260,200 H590 A190,190 0 0 1 590,580 H260 Z "
            "M400,460 V310 L455,375 L500,300 L545,375 L600,310 V460 Z")
    stem = '<rect x="260" y="200" width="140" height="600"/>'
    leg = '<path d="M455,560 H615 L790,800 H630 Z"/>'
    return (f'<g fill="{c["main"]}">{stem}<path d="{bowl}" fill-rule="evenodd"/></g>'
            f'<g fill="{c["accent"]}">{leg}</g>')


def medina_mark(c):
    """A horseshoe door arch (Tunisian medina) with a coffee bean cut into it."""
    def arch(x0, x1, cy, r, bottom):
        dx = (x1 - x0) / 2
        y = cy + math.sqrt(r * r - dx * dx)
        return f"M{x0},{bottom} V{y:.1f} A{r},{r} 0 1 1 {x1},{y:.1f} V{bottom} Z"
    frame = arch(270, 730, 430, 280, 840)
    door = arch(320, 680, 430, 230, 840)
    bean = ('<g transform="translate(500 560) rotate(-18)">'
            f'<ellipse rx="96" ry="148" fill="{c["bg"]}"/>'
            f'<path d="M-6,-138 C52,-62 -52,58 6,138" fill="none" stroke="{c["main"]}" '
            'stroke-width="24" stroke-linecap="round"/></g>')
    return (f'<path d="{frame}" fill="none" stroke="{c["main"]}" stroke-width="16"/>'
            f'<path d="{door}" fill="{c["main"]}"/>{bean}'
            f'<rect x="250" y="832" width="500" height="16" fill="{c["main"]}"/>')


def fade_mark(c):
    """A circle of bars that thin out toward the top: a skin fade, drawn."""
    cid = f'fade{abs(hash(c["main"])) % 9999}'
    bars = []
    rows, top, bottom = 11, 210, 790
    cell = (bottom - top) / rows
    for i in range(rows):
        k = i / (rows - 1)                       # 0 at the bottom, 1 at the top
        t = cell * (1 - k) ** 1.35
        if t < 3:
            t = 3
        y = bottom - i * cell - t
        bars.append(f'<rect x="200" y="{y:.1f}" width="600" height="{t:.1f}"/>')
    return (f'<defs><clipPath id="{cid}"><circle cx="500" cy="500" r="290"/></clipPath></defs>'
            f'<g clip-path="url(#{cid})" fill="{c["main"]}">{"".join(bars)}</g>'
            f'<circle cx="500" cy="500" r="318" fill="none" stroke="{c["accent"]}" stroke-width="14"/>')


def sahel_mark(c):
    """A forward-leaning S built from two arcs, cut by one speed line."""
    r, w = 150, 118
    a = 'M650,330 A150,150 0 1 0 500,500 A150,150 0 1 1 350,670'
    cuts = f'<path d="M335,860 L665,140" stroke="{c["bg"]}" stroke-width="22"/>'
    return (f'<g transform="translate(500 500) skewX(-12) translate(-500 -500)">'
            f'<path d="{a}" fill="none" stroke="{c["main"]}" stroke-width="{w}" stroke-linecap="butt"/>'
            f'{cuts}</g>')


# ---------------------------------------------------------------- brands

BRANDS = [
    dict(slug="rimontada", name="Rimontada", mark=rimontada_mark,
         dark=dict(main="#F4B728", accent="#FF4A1C", bg="#15110E"),
         light=dict(main="#15110E", accent="#E0401A", bg="#F6EFE3"),
         word=("RIMONTADA", "archivo", 0.0, 0.06), sub="FAST FOOD  ·  CHEZ FEIZ",
         arabic=("ريمونتادا", "kufi"), skew=0,
         palette=[("Gold", "#F4B728"), ("Fire", "#FF4A1C"), ("Coal", "#15110E"), ("Cream", "#F6EFE3")],
         fonts="Archivo Black, Inter, Reem Kufi",
         idea="R for Rimontada. A crown hides in the bowl, and the red leg is the comeback kick."),
    dict(slug="medina-roast", name="Medina Roast", mark=medina_mark,
         dark=dict(main="#F3EBDD", accent="#C4622D", bg="#0F4C8A"),
         light=dict(main="#0F4C8A", accent="#C4622D", bg="#F3EBDD"),
         word=("Medina Roast", "serif", 0.0, 0.0), sub="SPECIALTY COFFEE",
         arabic=("محمصة المدينة", "amiri"), skew=0,
         palette=[("Medina blue", "#0F4C8A"), ("Lime wash", "#F3EBDD"), ("Clay", "#C4622D"), ("Ink", "#10233A")],
         fonts="DM Serif Display, Inter, Amiri",
         idea="A horseshoe door from the old medina, with a coffee bean cut into it."),
    dict(slug="fade-district", name="Fade District", mark=fade_mark,
         dark=dict(main="#EDE8E0", accent="#B08D57", bg="#121212"),
         light=dict(main="#121212", accent="#B08D57", bg="#EDE8E0"),
         word=("FADE DISTRICT", "grotesk", 0.0, 0.12), sub="BARBER STUDIO",
         arabic=None, skew=0,
         palette=[("Black", "#121212"), ("Bone", "#EDE8E0"), ("Brass", "#B08D57"), ("Steel", "#6E7378")],
         fonts="Space Grotesk, Inter",
         idea="Bars that thin out toward the top: the skin fade, drawn as a mark."),
    dict(slug="sahel-athletic", name="Sahel Athletic", mark=sahel_mark,
         dark=dict(main="#C8F31D", accent="#C8F31D", bg="#0B0D0C"),
         light=dict(main="#0B0D0C", accent="#0B0D0C", bg="#F2F4EF"),
         word=("SAHEL", "unb", -10.0, 0.04), sub="ATHLETIC CLUB",
         arabic=("نادي الساحل", "kufi"), skew=-10,
         palette=[("Volt", "#C8F31D"), ("Night", "#0B0D0C"), ("Chalk", "#F2F4EF"), ("Graphite", "#3A3F3C")],
         fonts="Unbounded, Inter, Reem Kufi",
         idea="An S that leans forward, cut by one speed line. Built for kits and gym walls."),
]


def mark_group(b, colors, x, y, size):
    s = size / 1000
    return f'<g transform="translate({x} {y}) scale({s})">{b["mark"](colors)}</g>'


def lockup(b, colors, W, H, bg=True):
    """Mark on the left, name and tagline on the right, centered in W x H."""
    text, font, skew, trk = b["word"]
    msize = H * 0.62
    size = H * 0.30 if font != "serif" else H * 0.34
    tw = width(text, font, size, size * trk)
    sub_size = H * 0.075
    sw = width(b["sub"], "inter6", sub_size, sub_size * 0.32)
    gap = H * 0.12
    total = msize * 0.78 + gap + max(tw, sw)
    fit = min(1.0, W * 0.86 / total)          # shrink long names to fit the canvas
    if fit < 1.0:
        inner = lockup_body(b, colors, W, H, fit)
        return svg_doc(W, H, inner, bg=colors["bg"] if bg else None)
    x0 = (W - total) / 2
    parts = [mark_group(b, colors, x0 - msize * 0.11, (H - msize) / 2, msize)]
    tx = x0 + msize * 0.78 + gap
    c = cap(font, size)
    base = H / 2 + c / 2 - H * 0.06
    p, _ = T(text, font, size, tx, base, colors["main"], tracking=size * trk, skew=skew)
    parts.append(p)
    sub_col = colors["accent"] if b["slug"] != "sahel-athletic" else colors["main"]
    p, _ = T(b["sub"], "inter6", sub_size, tx + 4, base + H * 0.16, sub_col, tracking=sub_size * 0.32)
    parts.append(p)
    return svg_doc(W, H, "".join(parts), bg=colors["bg"] if bg else None)


def lockup_body(b, colors, W, H, k):
    """Draw the lockup on a wider canvas (same type sizes), then scale it by k to fit W x H."""
    svg = lockup(b, colors, W / k + 1, H, bg=False)
    inner = svg[svg.index("</defs>") + 7:-6]
    return f'<g transform="translate(0 {H * (1 - k) / 2:.1f}) scale({k:.4f})">{inner}</g>'


def stacked(b, colors, W, H):
    """Mark above the name, with the Arabic name under it when the brand has one."""
    text, font, skew, trk = b["word"]
    msize = H * 0.5
    parts = [mark_group(b, colors, (W - msize) / 2, H * 0.06, msize)]
    size = H * 0.11
    y = H * 0.06 + msize + H * 0.06 + cap(font, size)
    p, _ = T(text, font, size, W / 2, y, colors["main"], anchor="middle", tracking=size * trk, skew=skew)
    parts.append(p)
    y += H * 0.085
    p, _ = T(b["sub"], "inter6", H * 0.032, W / 2, y, colors["accent"] if b["slug"] != "sahel-athletic" else colors["main"],
             anchor="middle", tracking=H * 0.012)
    parts.append(p)
    if b["arabic"]:
        p, _ = T(b["arabic"][0], b["arabic"][1], H * 0.06, W / 2, y + H * 0.1, colors["main"], anchor="middle")
        parts.append(p)
    return svg_doc(W, H, "".join(parts), bg=colors["bg"])


def icon(b, colors, S):
    r = S * 0.22
    body = (f'<rect width="{S}" height="{S}" rx="{r}" fill="{colors["bg"]}"/>'
            + mark_group(b, colors, S * 0.1, S * 0.1, S * 0.8))
    return svg_doc(S, S, body)


def board(b):
    """1600 x 1000 presentation board."""
    W, H = 1600, 1000
    d, l = b["dark"], b["light"]
    parts = [f'<rect width="{W}" height="{H}" fill="#F7F7F5"/>',
             f'<rect width="800" height="{H}" fill="{d["bg"]}"/>',
             mark_group(b, d, 150, 170, 500)]
    lab, _ = T("LOGO CONCEPT  ·  2026", "inter6", 15, 60, 70, d["main"], tracking=4)
    parts.append(f'<g opacity="0.7">{lab}</g>')
    p, _ = T(b["name"].upper(), "inter6", 15, 740, 70, d["main"], anchor="end", tracking=4)
    parts.append(f'<g opacity="0.7">{p}</g>')
    # lockup on light
    lk = lockup(b, l, 800, 300, bg=False)
    inner = lk[lk.index("</defs>") + 7:-6]
    parts.append(f'<rect x="800" y="0" width="800" height="440" fill="{l["bg"]}"/>')
    parts.append(f'<g transform="translate(800 70)">{inner}</g>')
    # icons
    for i, (cols, label) in enumerate(((d, "App icon"), (l, "Light"))):
        ic = icon(b, cols, 150)
        x = 860 + i * 190
        inner = ic[ic.index("</defs>") + 7:-6]
        parts.append(f'<g transform="translate({x} 500)">{inner}</g>')
        if cols is l:
            parts.append(f'<rect x="{x}" y="500" width="150" height="150" rx="33" fill="none" stroke="#DADAD4" stroke-width="2"/>')
        p, _ = T(label, "inter", 16, x, 680, "#66665F")
        parts.append(p)
    # small size test
    parts.append(mark_group(b, l, 1260, 520, 110))
    parts.append(mark_group(b, l, 1390, 548, 54))
    parts.append(mark_group(b, l, 1460, 562, 26))
    p, _ = T("Small sizes", "inter", 16, 1260, 680, "#66665F")
    parts.append(p)
    # palette
    for i, (n, hx) in enumerate(b["palette"]):
        x = 860 + i * 175
        stroke = ' stroke="#DADAD4" stroke-width="2"' if hx.upper() in ("#F7F7F5", "#F2F4EF", "#F6EFE3", "#F3EBDD", "#EDE8E0") else ""
        parts.append(f'<rect x="{x}" y="740" width="160" height="90" rx="10" fill="{hx}"{stroke}/>')
        p, _ = T(n, "inter6", 16, x, 860, "#22221F")
        parts.append(p)
        p, _ = T(hx, "inter", 15, x, 882, "#66665F")
        parts.append(p)
    p, _ = T("Type: " + b["fonts"], "inter", 16, 860, 945, "#66665F")
    parts.append(p)
    # idea line under the mark
    p, _ = T(b["idea"], "inter", 19, 400, 880, d["main"], anchor="middle")
    parts.append(f'<g opacity="0.85">{p}</g>')
    return svg_doc(W, H, "".join(parts))


def main():
    jobs = []
    for b in BRANDS:
        out = os.path.join(ROOT, b["slug"])
        os.makedirs(out, exist_ok=True)
        files = {
            "mark.svg": (svg_doc(1000, 1000, b["mark"](b["dark"]), bg=b["dark"]["bg"]), 1000, 1000),
            "mark_transparent.svg": (svg_doc(1000, 1000, b["mark"](b["dark"])), 1000, 1000),
            "lockup_light.svg": (lockup(b, b["light"], 1800, 600), 1800, 600),
            "lockup_dark.svg": (lockup(b, b["dark"], 1800, 600), 1800, 600),
            "stacked_dark.svg": (stacked(b, b["dark"], 1200, 1200), 1200, 1200),
            "icon.svg": (icon(b, b["dark"], 1024), 1024, 1024),
            "board.svg": (board(b), 1600, 1000),
        }
        for name, (svg, w, h) in files.items():
            path = os.path.join(out, name)
            with open(path, "w") as fh:
                fh.write(svg)
            jobs.append({"svg": path, "png": path[:-4] + ".png", "w": w, "h": h, "scale": 1})
    render_svgs(jobs)
    print("rendered", len(jobs), "files")


if __name__ == "__main__":
    main()
