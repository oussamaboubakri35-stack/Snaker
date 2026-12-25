"""Draw styles.html, the numbered sheet of the 7 post styles. All shapes are ours, with one invented bottle as the product.
Usage: python3 make_styles.py OUT.html   (then screenshot it at 1600 x 1170)"""
import math
import os
import random
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
FONT = lambda n: "file://" + os.path.join(ROOT, "snaker-reel", "assets", "fonts", n)
random.seed(4)


def bottle(x, y, s=1.0, rot=0, body="#2fae74", cap="#101216", extra=""):
    """Bottle standing on (x, y), 200 units tall at s = 1."""
    return f'''<g transform="translate({x} {y}) rotate({rot}) scale({s})" {extra}>
<path d="M-18-200h36v34c0 14 26 22 26 52v98c0 10-7 16-16 16h-56c-9 0-16-6-16-16v-98c0-30 26-38 26-52z" fill="{body}"/>
<rect x="-21" y="-212" width="42" height="24" rx="5" fill="{cap}"/><rect x="-44" y="-92" width="88" height="56" fill="#f6efdf"/>
<circle cx="0" cy="-64" r="17" fill="{cap}"/><path d="M-34-108c0-18 14-24 20-36v130h-20z" fill="#fff" opacity=".28"/></g>'''


def city(y, c, n=16):
    return "".join(f'<rect x="{i * 360 / n:.0f}" y="{y - (h := random.randint(18, 62))}" width="{360 / n + 1:.0f}" height="{h + 90}" fill="{c}"/>' for i in range(n))


def cloud(x, y, s, o=.9):
    return f'<g transform="translate({x} {y}) scale({s})" fill="#fff" opacity="{o}"><circle r="26"/><circle cx="30" cy="-12" r="32"/><circle cx="64" r="24"/><rect x="-10" y="0" width="82" height="25" rx="12"/></g>'


def man(s, fill, x, y, extra=""):
    return f'<g transform="translate({x} {y}) scale({s})" fill="{fill}" {extra}><ellipse cy="-62" rx="30" ry="38"/><path d="M-12-32h24v20c30 6 52 20 56 62h-136c4-42 26-56 56-62z"/></g>'


big = lambda t, x, y, size, fill, extra="": f'<text x="{x}" y="{y}" font-family="A" font-size="{size}" text-anchor="middle" fill="{fill}" {extra}>{t}</text>'
small = lambda t, x, y, size, fill, extra="": f'<text x="{x}" y="{y}" font-family="S" font-size="{size}" text-anchor="middle" fill="{fill}" {extra}>{t}</text>'
grad = lambda i, *c: f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1">' + "".join(f'<stop offset="{k / (len(c) - 1)}" stop-color="{v}"/>' for k, v in enumerate(c)) + "</linearGradient>"
shadow = lambda x, y, r: f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r * .16:.0f}" fill="#000" opacity=".45" filter="url(#b)"/>'

mon = '<path d="M50 372V250C50 180 130 150 180 150V372z" fill="#c9a77c"/>' + "".join(f'<path d="M{64 + 30 * i} {238 + 46 * j}a9 9 0 0 1 18 0v24h-18z" fill="#5c432c"/>' for j in range(3) for i in range(4))
collage = "".join(f'<polygon points="{p}" fill="{c}" filter="url(#d)"/>' for p, c in (("0,0 210,0 120,150 0,110", "#1d3fa8"), ("210,0 360,0 360,190 240,120", "#f2b705"), ("0,210 130,170 90,330 0,360", "#e8432d"), ("360,230 250,260 300,400 360,390", "#101216"), ("0,450 0,390 150,350 210,450", "#f2b705"), ("360,450 360,410 250,360 200,450", "#1d3fa8")))
splash = "".join(f'<circle cx="{random.randint(10, 350)}" cy="{random.randint(100, 440)}" r="{random.randint(2, 9)}" fill="{random.choice(["#e8432d", "#fff", "#1d3fa8"])}"/>' for _ in range(34))
rays = "".join(f'<polygon points="180,300 {180 + 420 * math.cos(a):.0f},{300 + 420 * math.sin(a):.0f} {180 + 420 * math.cos(a + .12):.0f},{300 + 420 * math.sin(a + .12):.0f}" fill="#7ff0d0" opacity=".10"/>' for a in [math.pi * (1.08 + .12 * k) for k in range(8)])

CARDS = [
    ("1", "Scene", "9ahwa, 3asir, zit, cosmétique", grad("g1", "#f7d27a", "#e98b3c", "#5a3a1c") + '<rect width="360" height="450" fill="url(#g1)"/><circle cx="262" cy="150" r="42" fill="#fff3c4" opacity=".9" filter="url(#b)"/><path d="M0 250q90-46 190-12t170-14v230H0z" fill="#8a5a22" filter="url(#b)"/><rect y="356" width="360" height="94" fill="#3a2414"/><path d="M0 372h360M0 396h360M0 424h360" stroke="#24150b" stroke-width="3"/>' + shadow(180, 372, 70) + bottle(180, 374, 1.12) + '<ellipse cx="60" cy="394" rx="46" ry="30" fill="#2fae74" transform="rotate(-24 60 394)" filter="url(#b)"/><ellipse cx="270" cy="378" rx="16" ry="11" fill="#6b3d1c"/><ellipse cx="296" cy="386" rx="16" ry="11" fill="#56300f"/>' + small("9ahwa mta3 dar", 180, 62, 27, "#3a2414")),
    ("2", "Giant", "fast food, livraison, promo", grad("g2", "#26336b", "#d8553a", "#f6a13c") + '<rect width="360" height="450" fill="url(#g2)"/>' + city(330, "#2a1c2c") + big("LIVRAISON", 180, 96, 78, "#fff") + shadow(180, 360, 90) + bottle(180, 368, 1.18, -8, "#e8432d") + '<ellipse cx="180" cy="350" rx="150" ry="34" fill="none" stroke="#ffd23f" stroke-width="5"/>' + bottle(180, 368, 1.18, -8, "#e8432d", extra='style="clip-path:inset(0 0 22% 0)"') + '<rect y="404" width="360" height="46" fill="#101216"/>' + small("CODE: SNAKE  ·  71 000 000", 180, 434, 18, "#fff")),
    ("3", "Fusion", "lancement, édition spéciale", grad("g3", "#0d1326", "#33405f") + '<rect width="360" height="450" fill="url(#g3)"/>' + big("MEDINA", 180, 250, 190, "#fff", 'opacity=".07"') + big("MEDINA", 180, 100, 84, "#ffd23f", 'transform="skewX(-8) translate(14 0)"') + shadow(180, 386, 120) + '<defs><clipPath id="l"><rect x="0" y="0" width="180" height="450"/></clipPath><clipPath id="r"><rect x="180" y="0" width="180" height="450"/></clipPath></defs>' + f'<g clip-path="url(#l)">{mon}</g><g clip-path="url(#r)">{bottle(180, 372, 1.22)}</g>' + small("nos bab, nos 9ahwa", 180, 424, 19, "#c9a77c")),
    ("4", "Big word", "sneakers, karaheb, streetwear", '<rect width="360" height="450" fill="#17242b"/>' + rays + grad("w4", "#a9bcc0", "#a9bcc0", "#17242b") + big("EDGE", 180, 272, 216, "url(#w4)") + '<polygon points="96,392 264,392 286,342 74,342" fill="#7ff0d0"/><polygon points="96,430 264,430 264,392 96,392" fill="#1d2a30"/>' + bottle(184, 336, 1.12, 16, "#e8432d")),
    ("5", "Island", "boissons, parfum, voyage", grad("g5", "#5d86b8", "#c7d9ea") + '<rect width="360" height="450" fill="url(#g5)"/>' + cloud(20, 130, 1.1) + cloud(250, 230, 1.0, .8) + big("FRESKA", 180, 168, 118, "#e8432d") + '<path d="M50 342h260l-44 40-40 42-40-8-46 16-36-44z" fill="#6d5d4c"/><ellipse cx="180" cy="342" rx="132" ry="20" fill="#57b04a"/><rect x="262" y="282" width="8" height="54" fill="#5c3a1e"/><circle cx="266" cy="268" r="30" fill="#d98a2b"/>' + shadow(172, 342, 46) + bottle(170, 344, 1.12, 0, "#2fae74") + cloud(-30, 420, 1.2) + cloud(240, 432, 1.3)),
    ("6", "Player", "sport, artistes, barbiers", '<rect width="360" height="450" fill="#cfd5e4"/>' + man(3.1, "#33406f", 270, 300) + man(2.3, "#aeb7d0", 80, 300, 'opacity=".8"') + big("10", 78, 336, 130, "#8f9bc0") + man(1.3, "#e8432d", 232, 412) + '<text x="24" y="378" font-family="S" font-size="32" fill="#e8432d">esm</text><text x="24" y="402" font-family="P" font-size="27" fill="#33406f">el batal</text>'),
    ("7", "Collage", "musique, sport, chabeb", '<rect width="360" height="450" fill="#f4f1ea"/>' + collage + splash + "".join(bottle(180 + dx, 424 + dy, 1.36, 0, c, c) .replace('#f6efdf', c).replace('opacity=".28"', 'opacity="0"') for dx, dy, c in ((-13, 5, "#f2b705"), (12, 6, "#e8432d"), (-6, -5, "#fff"))) + bottle(180, 424, 1.36, 0, "#2fae74") + '<text x="180" y="100" font-family="B" font-size="88" text-anchor="middle" fill="#f2b705" stroke="#101216" stroke-width="12" paint-order="stroke" stroke-linejoin="round" transform="rotate(-4 180 100)">Yalla!</text>'),
]
logo = open(os.path.join(ROOT, "snaker", "public", "favicon.svg")).read()
cards = "".join(f'<div class="c"><svg viewBox="0 0 360 450">{art}</svg><h2><i>{n}</i>{name}</h2><p>{use}</p></div>' for n, name, use, art in CARDS)
open(sys.argv[1], "w").write(f'''<!doctype html><meta charset="utf-8"><style>
@font-face{{font-family:A;src:url({FONT("Anton.ttf")})}}@font-face{{font-family:S;src:url({FONT("SchibstedGroteskwght800.ttf")})}}
@font-face{{font-family:M;src:url({FONT("SchibstedGroteskwght600.ttf")})}}@font-face{{font-family:P;src:url({FONT("PlayfairDisplaywght800.ttf")})}}@font-face{{font-family:B;src:url({FONT("Lobster.ttf")})}}
*{{box-sizing:border-box;margin:0}}body{{width:1600px;height:1170px;background:#101216;color:#f6efdf;font:20px/1.3 M;padding:44px;display:grid;grid-template-columns:repeat(4,1fr);gap:34px 32px;align-content:start}}
.c svg{{width:100%;display:block;border-radius:14px}}h2{{font:32px/1 S;margin:16px 0 6px;display:flex;gap:12px;align-items:baseline}}h2 i{{font-style:normal;color:#52c98f}}p{{color:#aab4b0}}
.t{{display:flex;flex-direction:column;justify-content:center;height:445px}}.t svg{{width:96px;height:96px;margin-bottom:26px;border-radius:21px;outline:2px solid #52c98f}}.t b{{font:56px/1.05 S;display:block;margin-bottom:16px}}
</style><svg width="0" height="0" style="position:absolute"><filter id="b"><feGaussianBlur stdDeviation="6"/></filter><filter id="d"><feDropShadow dx="3" dy="6" stdDeviation="5" flood-opacity=".45"/></filter></svg>
{cards}<div class="t">{logo}<b>7 styles<br>lel posts</b><p>Ab3ath el numrou w el produit.</p></div>''')
