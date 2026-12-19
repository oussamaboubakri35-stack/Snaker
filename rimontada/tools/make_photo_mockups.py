#!/usr/bin/env python3
"""Put the new signage onto the real photos of the shop (perspective mockups).

Usage: python3 make_photo_mockups.py   (needs signage/*.png from make_signage.py)
Writes mockups/storefront_after.jpg, storefront_before_after.jpg,
interior_after.jpg, interior_before_after.jpg.
"""
import os

import cv2
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PHOTOS = os.path.join(ROOT, "photos")
SIGN = os.path.join(ROOT, "signage")
OUT = os.path.join(ROOT, "mockups")
os.makedirs(OUT, exist_ok=True)

# Corners (TL, TR, BR, BL) measured on photos/storefront_front.jpg (2016x1512).
FASCIA = [(365, 416), (1788, 381), (1790, 567), (358, 590)]
LEFT_PANEL = [(412, 609), (661, 600), (627, 1247), (370, 1239)]
RIGHT_PANEL = [(1438, 585), (1762, 580), (1776, 1305), (1446, 1308)]
# Furniture standing in front of the right panel (kept from the photo).
OCCLUDERS = [
    [(1518, 1138), (1846, 1144), (1846, 1212), (1600, 1206)],                 # table top
    [(1678, 1206), (1710, 1206), (1710, 1335), (1678, 1335)],                 # table leg
    [(1380, 1110), (1548, 1110), (1562, 1196), (1588, 1222), (1592, 1264),
     (1548, 1292), (1548, 1340), (1380, 1340)],                               # two chairs
    [(1748, 1112), (1846, 1112), (1846, 1340), (1748, 1340)],                 # right chair
]


# Backlit poster seen through the glass door (measured on storefront_front.jpg)
DOOR_POSTER = [(1073, 748), (1248, 748), (1248, 919), (1073, 919)]
# Lightbox on the interior wall (measured on interior_wall.jpg, EXIF-rotated)
WALL_POSTER = [(366, 546), (1243, 497), (1252, 1398), (373, 1364)]


def load(path):
    return cv2.imread(path, cv2.IMREAD_COLOR)  # applies EXIF rotation


def load_rgba(path):
    im = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    if im.shape[2] == 3:
        im = np.dstack([im, np.full(im.shape[:2], 255, np.uint8)])
    return im


def warp_into(photo, art, quad, shade_strength=0.55, keep_bright=True, occluders=None,
              feather=1.2, bright_band=26):
    """Warp `art` (BGRA) onto `quad` of `photo` (BGR) with the photo's lighting."""
    h, w = photo.shape[:2]
    ah, aw = art.shape[:2]
    src = np.float32([[0, 0], [aw, 0], [aw, ah], [0, ah]])
    hm = cv2.getPerspectiveTransform(src, np.float32(quad))
    warped = cv2.warpPerspective(art, hm, (w, h), flags=cv2.INTER_AREA,
                                 borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    a = warped[..., 3:4].astype(np.float32) / 255
    if feather:
        a = cv2.GaussianBlur(a, (0, 0), feather)[..., None]
    col = warped[..., :3].astype(np.float32)

    # Lighting: very soft luminance of the original surface, normalised.
    gray = cv2.cvtColor(photo, cv2.COLOR_BGR2GRAY).astype(np.float32)
    region = (a[..., 0] > 0.5)
    soft = cv2.GaussianBlur(gray, (0, 0), 45)
    ref = np.median(soft[region]) + 1e-3
    shade = np.clip(soft / ref, 0.7, 1.5)[..., None]
    col = col * (1 - shade_strength + shade_strength * shade)
    col *= 0.93  # printed board under night light, not a screen

    out = photo.astype(np.float32) * (1 - a) + col * a

    if keep_bright:  # LED strips and lamps stay on top: near-white, low-saturation only,
        # so the old gold artwork underneath does not ghost through.
        sat = cv2.cvtColor(photo, cv2.COLOR_BGR2HSV)[..., 1].astype(np.float32)
        bright = np.clip((gray - 236) / 14, 0, 1) * np.clip((70 - sat) / 30, 0, 1)
        # only along the edges of the sign (LED trim, end lamps); the middle is the
        # old printed face, which must disappear completely
        qm = np.zeros((h, w), np.uint8)
        cv2.fillPoly(qm, [np.int32(quad)], 255)
        core = cv2.erode(qm, np.ones((bright_band * 2 + 1,) * 2, np.uint8))
        band = cv2.GaussianBlur((core == 0).astype(np.float32), (0, 0), 4)
        bright = bright * band
        bright = cv2.GaussianBlur(bright, (0, 0), 1.0)[..., None]
        out = out * (1 - bright * a) + photo.astype(np.float32) * (bright * a)

    if occluders:
        m = np.zeros((h, w), np.uint8)
        for poly in occluders:
            cv2.fillPoly(m, [np.int32(poly)], 255)
        m = m.astype(np.float32) / 255
        # inside the furniture outline: keep the photo where it is not dark board
        v = cv2.cvtColor(photo, cv2.COLOR_BGR2HSV)[..., 2].astype(np.float32)
        solid = np.clip((v - 60) / 40, 0, 1)
        keep = (m * solid)[..., None]
        keep = cv2.GaussianBlur(keep[..., 0], (0, 0), 0.8)[..., None]
        out = out * (1 - keep) + photo.astype(np.float32) * keep
    return np.clip(out, 0, 255).astype(np.uint8)


def before_after(before, after, label_h=70):
    h, w = before.shape[:2]
    pad = 24
    canvas = np.full((h + label_h, w * 2 + pad, 3), 18, np.uint8)
    canvas[label_h:, :w] = before
    canvas[label_h:, w + pad:] = after
    for x, t in ((20, "BEFORE"), (w + pad + 20, "AFTER")):
        cv2.putText(canvas, t, (x, 50), cv2.FONT_HERSHEY_DUPLEX, 1.4, (40, 183, 244), 2,
                    cv2.LINE_AA)
    return canvas


def main():
    fascia = load_rgba(os.path.join(SIGN, "fascia.png"))
    panel = load_rgba(os.path.join(SIGN, "menu_panel.png"))
    poster = load_rgba(os.path.join(SIGN, "wall_poster.png"))

    # Storefront
    photo = load(os.path.join(PHOTOS, "storefront_front.jpg"))
    out = warp_into(photo, fascia, FASCIA)
    out = warp_into(out, panel, LEFT_PANEL)
    out = warp_into(out, panel, RIGHT_PANEL, occluders=OCCLUDERS)
    out = warp_into(out, poster, DOOR_POSTER, shade_strength=0.3, keep_bright=False)
    cv2.imwrite(os.path.join(OUT, "storefront_after.jpg"), out, [cv2.IMWRITE_JPEG_QUALITY, 92])
    ba = before_after(photo, out)
    cv2.imwrite(os.path.join(OUT, "storefront_before_after.jpg"),
                cv2.resize(ba, None, fx=0.6, fy=0.6, interpolation=cv2.INTER_AREA),
                [cv2.IMWRITE_JPEG_QUALITY, 90])

    # Interior wall
    wall = load(os.path.join(PHOTOS, "interior_wall.jpg"))
    out2 = warp_into(wall, poster, WALL_POSTER, shade_strength=0.35, keep_bright=False, feather=1.5)
    cv2.imwrite(os.path.join(OUT, "interior_after.jpg"), out2, [cv2.IMWRITE_JPEG_QUALITY, 92])
    ba2 = before_after(wall, out2)
    cv2.imwrite(os.path.join(OUT, "interior_before_after.jpg"),
                cv2.resize(ba2, None, fx=0.6, fy=0.6, interpolation=cv2.INTER_AREA),
                [cv2.IMWRITE_JPEG_QUALITY, 90])


if __name__ == "__main__":
    main()
