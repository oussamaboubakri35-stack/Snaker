#!/usr/bin/env python3
"""Step 1: finds the product in each phone photo (SAM 2.1, Apache-2.0) and puts photo and mask in the frame of the post.

usage: SAM=MODEL_DIR cut.py WORK_DIR [NAME ...]     WORK_DIR/src/NAME.jpg -> WORK_DIR/NAME_photo.png and NAME_mask.png (2160 x 2700, product at its final place)
"""
import os
import sys

import cv2
import numpy as np

W, H = 2160, 2700
# box around the product and points on it (0 to 1), turn in degrees (None = straighten), final height of the product (0 to 1), its centre in the post
P = {
    "warda": ("warda6", (.0, .035, .955, .985), [(.45, .3), (.45, .6), (.12, .85), (.8, .5)], None, .60, (.5, .555)),
    "boga": ("boga11", (.10, .0, .885, .985), [(.45, .1), (.45, .5), (.45, .9)], 0, .66, (.5, .56)),
    "harissa": ("harissa17", (.03, .10, .94, .945), [(.45, .5), (.45, .15), (.45, .9), (.1, .5), (.86, .5)], 0, .44, (.5, .535)),
    "manar": ("manar14", (.0, .0, .985, .99), [(.45, .3), (.5, .55), (.5, .8)], 0, .52, (.5, .475)),
    "oxo": ("saida10", (.20, .015, .62, .98), [(.40, .06), (.42, .4), (.42, .7), (.45, .95), (.33, .5)], None, .86, (.475, .565)),
    # second set: known brands, made into photos (photo.py)
    "nike": ("nike", (.04, .19, .97, .87), [(.3, .62), (.6, .55), (.8, .4), (.75, .78), (.15, .6)], 0, .385, (.5, .64)),
    "7up": ("7up", (.235, .10, .74, .84), [(.48, .3), (.5, .55), (.45, .75)], 0, .66, (.5, .635)),
    "redbull": ("redbull", (.15, .055, .80, .97), [(.45, .15), (.45, .5), (.45, .85)], 0, .72, (.5, .61)),
    "nutella": ("nutella", (.15, .10, .83, .94), [(.47, .2), (.47, .6), (.47, .88)], 0, .56, (.5, .655)),
    "heinz": ("heinz", (.22, .02, .77, .975), [(.5, .1), (.48, .45), (.48, .75), (.47, .93)], None, .72, (.5, .61)),
}


def segment(im, box, on):
    import torch
    from transformers import Sam2Model
    m = segment.m = getattr(segment, "m", None) or Sam2Model.from_pretrained(os.environ["SAM"]).eval()
    x = (cv2.resize(im, (1024, 1024), interpolation=cv2.INTER_AREA)[..., ::-1] / 255. - np.array([.485, .456, .406])) / np.array([.229, .224, .225])
    with torch.no_grad():
        o = m(pixel_values=torch.tensor(x.transpose(2, 0, 1)[None], dtype=torch.float32), input_points=torch.tensor(np.array(on)[None, None] * 1024, dtype=torch.float32),
              input_labels=torch.tensor([[[1] * len(on)]]), input_boxes=torch.tensor(np.array(box)[None, None] * 1024, dtype=torch.float32), multimask_output=False)
    z = o.pred_masks.float().reshape(256, 256).numpy(); h, w = im.shape[:2]; k = 1600 / max(h, w); z = cv2.resize(z, (round(w * k), round(h * k)), interpolation=cv2.INTER_CUBIC); z = (cv2.GaussianBlur(z, (0, 0), 2) > 0).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(z); z = (lab == max(range(1, n), key=lambda j: st[j, 4])).astype(np.uint8)
    z = cv2.morphologyEx(cv2.morphologyEx(z, cv2.MORPH_CLOSE, np.ones((15, 15))), cv2.MORPH_OPEN, np.ones((9, 9))); return z, k


def main(work, *names):
    for name in names or P:
        f, box, on, turn, height, (cx, cy) = P[name]; im = cv2.imread(f"{work}/src/{f}.jpg"); z, k = segment(im, box, on)
        c = max(cv2.findContours(z, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea); (x, y), (a, b), t = cv2.minAreaRect(c); t = (t + 45) % 90 - 45 if turn is None else turn
        R = cv2.getRotationMatrix2D((x, y), t, 1); q = cv2.transform(c.astype(np.float32), R)[:, 0]; lo, hi = q.min(0), q.max(0); s = height * H / (hi[1] - lo[1]); m = (lo + hi) / 2
        A = np.vstack([R, [0, 0, 1]]); M = np.array([[s, 0, cx * W - m[0] * s], [0, s, cy * H - m[1] * s], [0, 0, 1]]) @ A; F = M @ np.diag([k, k, 1])
        g = lambda i, border, S: cv2.warpAffine(i, S[:2], (W, H), flags=cv2.INTER_AREA if s * k < 1 else cv2.INTER_CUBIC, borderMode=border)
        cv2.imwrite(f"{work}/{name}_photo.png", g(im, cv2.BORDER_CONSTANT, F)); mask = cv2.warpAffine(cv2.GaussianBlur(z * 255, (0, 0), 2), M[:2], (W, H), flags=cv2.INTER_CUBIC); mask = np.clip((cv2.GaussianBlur(mask, (0, 0), 3).astype(float) - 110) / 60, 0, 1) * 255
        cv2.imwrite(f"{work}/{name}_mask.png", mask.astype(np.uint8)); cv2.imwrite(f"{work}/{name}_in.png", g(np.full(im.shape[:2], 255, np.uint8), cv2.BORDER_CONSTANT, F)); print(name, "turn", round(t, 1), "size", ((hi - lo) * s).round(), "scale of the photo", round(s * k, 2))


if __name__ == "__main__":
    main(*sys.argv[1:])
