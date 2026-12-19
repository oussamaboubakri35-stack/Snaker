"""Shared helpers for the Rimontada identity: text-to-outline and SVG rendering.

Text is shaped with HarfBuzz (correct Arabic joining) and converted to SVG
paths with fontTools, so every exported SVG is self-contained (no fonts needed).
SVGs are rasterised with the pre-installed Chromium through Playwright.
"""
import json
import os
import subprocess
import tempfile

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, "assets", "fonts")

# Brand palette
INK = "#0E0B09"
COAL = "#1A1512"
GOLD = "#F4B728"
GOLD_LIGHT = "#FFD66B"
BRONZE = "#B8741A"
FIRE = "#FF4A1C"
EMBER = "#C6241B"
CREAM = "#F6ECDA"

_cache = {}


def _font(name):
    if name not in _cache:
        path = os.path.join(FONTS, name)
        blob = hb.Blob.from_file_path(path)
        face = hb.Face(blob)
        hbfont = hb.Font(face)
        tt = TTFont(path)
        _cache[name] = (hbfont, tt, tt.getGlyphSet(), tt["head"].unitsPerEm)
    return _cache[name]


def shape(text, font, size, tracking=0.0, features=None):
    """Return (glyph placements, advance width in px). Placements are
    (glyph_name, x, y) in px with y pointing down from the baseline."""
    hbfont, tt, gs, upem = _font(font)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(hbfont, buf, features or {"kern": True, "liga": True})
    s = size / upem
    order = tt.getGlyphOrder()
    x = 0.0
    out = []
    n = len(buf.glyph_infos)
    for i, (info, pos) in enumerate(zip(buf.glyph_infos, buf.glyph_positions)):
        out.append((order[info.codepoint], x + pos.x_offset * s, -pos.y_offset * s))
        x += pos.x_advance * s + (tracking if i < n - 1 else 0)
    return out, x


def text_path(text, font, size, x=0.0, y=0.0, anchor="start", tracking=0.0, skew=0.0):
    """SVG path data for `text` with its baseline at (x, y).
    anchor: start | middle | end. skew: horizontal shear in degrees (italic)."""
    _, _, gs, upem = _font(font)
    placed, width = shape(text, font, size, tracking)
    if anchor == "middle":
        x -= width / 2
    elif anchor == "end":
        x -= width
    s = size / upem
    import math
    k = math.tan(math.radians(skew))
    pen = SVGPathPen(gs)
    for name, gx, gy in placed:
        # font units (y up) -> px (y down), with optional shear about the baseline
        t = (s, 0, -k * s, -s, x + gx, y + gy)
        gs[name].draw(TransformPen(pen, t))
    return pen.getCommands(), width


def text_metrics(text, font, size):
    _, width = shape(text, font, size)
    _, tt, gs, upem = _font(font)
    from fontTools.pens.boundsPen import BoundsPen
    bp = BoundsPen(gs)
    gs[tt.getBestCmap()[ord("H")]].draw(bp)
    cap = bp.bounds[3]
    return {"width": width, "cap": cap * size / upem,
            "asc": tt["hhea"].ascent * size / upem, "desc": -tt["hhea"].descent * size / upem}


def svg_doc(w, h, body, bg=None, defs=""):
    rect = f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
            f'width="{w}" height="{h}"><defs>{defs}</defs>{rect}{body}</svg>')


_RENDER_JS = r"""
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const jobs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  const browser = await chromium.launch();
  for (const j of jobs) {
    const page = await browser.newPage({ viewport: { width: j.w, height: j.h },
                                         deviceScaleFactor: j.scale });
    const svg = fs.readFileSync(j.svg, 'utf8');
    await page.setContent(`<html><body style="margin:0;background:transparent">${svg}</body></html>`);
    await page.screenshot({ path: j.png, omitBackground: true,
                            clip: { x: 0, y: 0, width: j.w, height: j.h } });
    await page.close();
  }
  await browser.close();
})();
"""


def render_svgs(jobs):
    """jobs: list of dicts {svg: path, png: path, w, h, scale}."""
    with tempfile.TemporaryDirectory() as td:
        js = os.path.join(td, "render.js")
        spec = os.path.join(td, "jobs.json")
        with open(js, "w") as fh:
            fh.write(_RENDER_JS)
        with open(spec, "w") as fh:
            json.dump(jobs, fh)
        subprocess.run(["node", js, spec], check=True)


def render_svg(svg_path, png_path, w, h, scale=1):
    render_svgs([{"svg": svg_path, "png": png_path, "w": w, "h": h, "scale": scale}])
