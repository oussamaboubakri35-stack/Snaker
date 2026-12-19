"""Trace the NEXT EDGE logo into vector polygons so it renders sharp at any size.

Usage: python3 vectorize_logo.py <logo.jpg> <out_dir>

Writes:
  logo_vector.json  polygons (with nesting depth) in source-pixel coordinates,
                    cropped to the badge's outer frame
  logo.svg          the same shapes as an SVG (white artwork, even-odd fill)
"""
import json
import os
import sys

import cv2
import numpy as np

src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)

UP = 4  # trace at 4x for sub-pixel accuracy
gray = cv2.imread(src, cv2.IMREAD_GRAYSCALE)
big = cv2.resize(gray, None, fx=UP, fy=UP, interpolation=cv2.INTER_CUBIC)
big = cv2.GaussianBlur(big, (0, 0), 1.2)
_, bw = cv2.threshold(big, 128, 255, cv2.THRESH_BINARY)

contours, hier = cv2.findContours(bw, cv2.RETR_TREE, cv2.CHAIN_APPROX_NONE)
hier = hier[0]


def depth(i):
    d = 0
    while hier[i][3] != -1:
        i = hier[i][3]
        d += 1
    return d


polys = []
for i, c in enumerate(contours):
    if cv2.contourArea(c) < 30 * UP * UP:
        continue
    approx = cv2.approxPolyDP(c, 0.55 * UP, True)
    pts = (approx[:, 0, :].astype(np.float64) + 0.5) / UP - 0.5
    polys.append({"depth": depth(i), "pts": pts.round(2).tolist()})

# Crop to the outer frame (the depth-0 shape with the largest area).
outer = max((p for p in polys if p["depth"] == 0), key=lambda p: cv2.contourArea(
    np.array(p["pts"], np.float32)))
ox = min(x for x, _ in outer["pts"])
oy = min(y for _, y in outer["pts"])
ow = max(x for x, _ in outer["pts"]) - ox
oh = max(y for _, y in outer["pts"]) - oy
for p in polys:
    p["pts"] = [[round(x - ox, 2), round(y - oy, 2)] for x, y in p["pts"]]
polys.sort(key=lambda p: p["depth"])

data = {"width": round(ow, 2), "height": round(oh, 2), "polygons": polys}
with open(os.path.join(out, "logo_vector.json"), "w") as fh:
    json.dump(data, fh)

paths = " ".join(
    "M" + " L".join(f"{x},{y}" for x, y in p["pts"]) + " Z" for p in polys)
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {ow:.2f} {oh:.2f}" '
       f'width="{ow:.0f}" height="{oh:.0f}">\n'
       f'<rect width="100%" height="100%" fill="#0E0E0E"/>\n'
       f'<path fill="#F2F2F0" fill-rule="evenodd" d="{paths}"/>\n</svg>\n')
with open(os.path.join(out, "logo.svg"), "w") as fh:
    fh.write(svg)

print(f"badge {ow:.1f} x {oh:.1f}, {len(polys)} polygons, "
      f"{sum(len(p['pts']) for p in polys)} points, depths "
      f"{sorted(set(p['depth'] for p in polys))}")
