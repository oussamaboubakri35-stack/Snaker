"""Split the NEXT EDGE logo into separate transparent PNG layers for animation.

Usage: python3 split_logo.py <logo.jpg> <out_dir>

The logo is white artwork on near-black. Every layer is written as white RGBA
with alpha taken from the pixel brightness, so edges stay anti-aliased.
A layers.json file records each layer's position in the original logo.
"""
import json
import os
import sys

import cv2
import numpy as np

src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)

gray = cv2.imread(src, cv2.IMREAD_GRAYSCALE).astype(np.float32)
H, W = gray.shape
alpha = np.clip((gray - 14.0) / (240.0 - 14.0), 0, 1)
mask = (gray > 128).astype(np.uint8)

# Frame geometry measured from the logo (pixels, inclusive ranges).
FRAME = dict(x0=52, x1=920, y0=52, y1=1547, t=16)
VDIV = (747, 756)          # vertical divider x-range (top section)
HDIV = (1309, 1318)        # horizontal divider y-range

layers = {}


def save(name, region_mask, pad=0):
    ys, xs = np.nonzero(region_mask)
    if len(xs) == 0:
        return
    x0, x1 = max(xs.min() - pad, 0), min(xs.max() + pad + 1, W)
    y0, y1 = max(ys.min() - pad, 0), min(ys.max() + pad + 1, H)
    a = (alpha * region_mask)[y0:y1, x0:x1]
    rgba = np.zeros((y1 - y0, x1 - x0, 4), np.uint8)
    rgba[..., :3] = 245
    rgba[..., 3] = (a * 255).astype(np.uint8)
    cv2.imwrite(os.path.join(out, f"{name}.png"), rgba)
    layers[name] = dict(x=int(x0), y=int(y0), w=int(x1 - x0), h=int(y1 - y0))


# Soft region mask: a dilated version of the hard mask so anti-aliased edge
# pixels travel with their shape.
soft = cv2.dilate(mask, np.ones((5, 5), np.uint8))

frame = np.zeros_like(mask)
f = FRAME
frame[f["y0"]:f["y0"] + f["t"], f["x0"]:f["x1"] + 1] = 1
frame[f["y1"] - f["t"] + 1:f["y1"] + 1, f["x0"]:f["x1"] + 1] = 1
frame[f["y0"]:f["y1"] + 1, f["x0"]:f["x0"] + f["t"]] = 1
frame[f["y0"]:f["y1"] + 1, f["x1"] - f["t"] + 1:f["x1"] + 1] = 1
frame = cv2.dilate(frame, np.ones((3, 3), np.uint8))
save("frame", frame)

vdiv = np.zeros_like(mask)
vdiv[f["y0"]:HDIV[0], VDIV[0] - 1:VDIV[1] + 2] = 1
save("divider_v", vdiv)

hdiv = np.zeros_like(mask)
hdiv[HDIV[0] - 1:HDIV[1] + 2, f["x0"]:f["x1"] + 1] = 1
save("divider_h", hdiv)

rest = soft * (1 - frame) * (1 - vdiv) * (1 - hdiv)
hard_rest = mask * rest

# Connected components on the remaining artwork.
n, lab, stats, cent = cv2.connectedComponentsWithStats(hard_rest, connectivity=8)
comps = []
for i in range(1, n):
    x, y, w, h, area = stats[i]
    if area < 40:
        continue
    comps.append((i, x, y, w, h, area))

big_letters = [c for c in comps if c[3] > 120 and c[4] > 120 and c[1] < VDIV[0]]
streetwear = [c for c in comps if c[1] > VDIV[1] and c[2] < HDIV[0]]
bottom = [c for c in comps if c[2] > HDIV[1]]


def comp_mask(ids):
    m = np.isin(lab, ids).astype(np.uint8)
    return cv2.dilate(m, np.ones((5, 5), np.uint8)) * rest


# Big letters, grouped by row then sorted left to right.
rows = {"row1": (100, 580), "row2": (580, 1060), "row3": (1060, 1300)}
names = {"row1": ["N", "E1"], "row2": ["X", "T"], "row3": ["E2", "D", "G", "E3"]}
for row, (ya, yb) in rows.items():
    rc = sorted([c for c in comps if c[1] < VDIV[0] and ya <= c[2] < yb and c[5] > 500],
                key=lambda c: c[1])
    # merge components that overlap horizontally (letter counters etc.)
    groups = []
    for c in rc:
        if groups and c[1] < groups[-1]["x1"] - 4:
            groups[-1]["ids"].append(c[0])
            groups[-1]["x1"] = max(groups[-1]["x1"], c[1] + c[3])
        else:
            groups.append({"ids": [c[0]], "x1": c[1] + c[3]})
    for gname, g in zip(names[row], groups):
        save(f"letter_{gname}", comp_mask(g["ids"]))
    print(row, "groups:", len(groups))

save("streetwear", comp_mask([c[0] for c in streetwear]))

bars = sorted([c for c in bottom if c[4] > 100 and c[3] < 40], key=lambda c: c[1])
for k, c in enumerate(bars):
    save(f"bar_{k:02d}", comp_mask([c[0]]))
text = [c for c in bottom if c not in bars]
save("sousse_tn", comp_mask([c[0] for c in text]))
print("bars:", len(bars), "text comps:", len(text), "streetwear comps:", len(streetwear))

with open(os.path.join(out, "layers.json"), "w") as fh:
    json.dump({"canvas": {"w": W, "h": H}, "layers": layers}, fh, indent=1)
print(json.dumps(layers, indent=0))
