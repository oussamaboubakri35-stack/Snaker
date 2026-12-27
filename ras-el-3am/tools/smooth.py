"""Frames in between: from every second frame, work out the missing one by following the movement (optical flow).
Where the two halves do not agree (hard cuts, legs, confetti) nothing is written and the frame goes on a list for Blender.
Usage: smooth.py DIR LAST LIST.txt [LIMIT]"""
import os
import sys
from multiprocessing import Pool
import cv2
import numpy as np

D, LAST, LIST = sys.argv[1], int(sys.argv[2]), sys.argv[3]
LIMIT = float(sys.argv[4]) if len(sys.argv) > 4 else 30.0
name = lambda i: os.path.join(D, f"{i:04d}.jpg")


def between(a, b):
    """Picture halfway between a and b, and how much the two estimates differ (mean of the worst 1% of 12-pixel blocks, 0 to 255)."""
    f = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); g, h = (cv2.cvtColor(q, cv2.COLOR_BGR2GRAY) for q in (a, b))
    f1, f2 = f.calc(g, h, None), f.calc(h, g, None); H, W = g.shape; y, x = np.mgrid[0:H, 0:W].astype(np.float32); out = []
    for im, q in ((a, f1), (b, f2)):
        m = cv2.remap(q, x - .5 * q[..., 0], y - .5 * q[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        out.append(cv2.remap(im, x - .5 * m[..., 0], y - .5 * m[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32))
    e = cv2.resize(np.abs(out[0] - out[1]).max(2), (W // 12, H // 12), interpolation=cv2.INTER_AREA)
    return np.clip((out[0] + out[1]) / 2, 0, 255).astype(np.uint8), float(np.sort(e.ravel())[-max(1, e.size // 100):].mean())


def job(i):
    if os.path.exists(name(i)):
        return i, -1.0
    if i + 1 > LAST:
        return i, 999.0
    im, e = between(cv2.imread(name(i - 1)), cv2.imread(name(i + 1)))
    if e <= LIMIT:
        cv2.imwrite(name(i) + ".tmp.jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 95]); os.replace(name(i) + ".tmp.jpg", name(i))
    return i, e


if __name__ == "__main__":
    cv2.setNumThreads(1)
    with Pool(4) as p:
        r = p.map(job, range(1, LAST + 1, 2))
    todo = [i for i, e in r if e > LIMIT]
    open(LIST, "w").write(" ".join(map(str, todo)))
    print(f"{D}: {sum(0 <= e <= LIMIT for _, e in r)} worked out, {len(todo)} for Blender")
