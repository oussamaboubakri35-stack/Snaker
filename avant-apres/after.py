#!/usr/bin/env python3
"""Step 3: the "after" picture, in 3D (Blender, pip install bpy). The product keeps the pixels of its photo: they are projected on a real shape, so the new light, the shadows and the reflections are true.

usage: after.py WORK_DIR NAME SIZE% SAMPLES OUT.png      reads NAME_photo.png and NAME_mask.png, writes 1080 x 1350 at 100%
       SPLIT=1      the big word fits in the right half (for the slide cut in two)
       FILM=0-57    a film at 30 images a second, 1080 x 1920: writes OUT_0000.png and so on. Add STEP=2 or 1/3 (part 1 of 3) to share the work
"""
import os
import sys

import bpy
import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE + "/../ras-el-3am/tools")
from kit3d import *  # noqa: E402,F403
from decor import noise, rocks, rough_up, textured  # noqa: E402

work, name, pct, spp = os.path.abspath(sys.argv[1]), sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
out = os.path.abspath(sys.argv[5])
D, U = 10., 4.                                                          # distance of the product, width of the picture there
SPLIT, FILM = os.environ.get("SPLIT") == "1", os.environ.get("FILM"); moves = []
s = new_scene(1080, 1920 if FILM else 1350, pct, spp); s.render.use_persistent_data = bool(FILM); s.cycles.max_bounces, s.cycles.transmission_bounces, s.cycles.glossy_bounces, s.cycles.transparent_max_bounces = 8, 8, 4, 12
s.render.image_settings.file_format = "PNG"; rng = np.random.default_rng(4); pi = np.pi
ZC, HZ = 0., .5                                                          # height of the lens, and where the horizon is in the picture


def ease(x):
    x = min(1, max(0, x)); return x * x * (3 - 2 * x)


glide = lambda t: ease((t - .22) / 2.1)                                     # the camera of the film: 1 to the right, 1 closer
follow = lambda t, d: glide(t) - glide(t) * (d - glide(t)) / (D - glide(t))  # where a word at distance d must be to stay in the middle


def at(u, v, d):
    """the place in the world seen at (u, v) of the picture, at distance d"""
    return ((u - .5) * U * d / D, d, ZC - (v - HZ) * U * 1.25 * d / D)


def eye(z, fstop=None, focus=D, horizon=.5):
    global ZC, HZ, foc
    ZC, HZ, foc = z, horizon, focus; c = bpy.data.cameras.new("c"); c.sensor_fit, c.sensor_width, c.lens = "HORIZONTAL", 36, 36 * D / U; o = link(bpy.data.objects.new("c", c), (0, 0, z), (pi / 2, 0, 0)); s.camera = o; c.clip_end, c.shift_y = 500, (horizon - .5) * 1.25
    if fstop:
        c.dof.use_dof, c.dof.focus_distance, c.dof.aperture_fstop = True, focus, fstop
    return o


def picture(tag, rgb, alpha=None):
    """a picture made with numpy (0 to 1), for a material"""
    h, w = rgb.shape[:2]; p = f"{work}/tex_{name}_{tag}.png"; x = (np.clip(rgb, 0, 1) * 255).astype(np.uint8)[..., ::-1]; q = f"{p[:-4]}.{os.getpid()}.png"; cv2.imwrite(q, x if alpha is None else np.dstack([x, (np.clip(alpha, 0, 1) * 255).astype(np.uint8)])); os.replace(q, p); im = bpy.data.images.load(p); im.alpha_mode = "CHANNEL_PACKED"; return im


def paint(tag, im, rough=.4, emit=0., coat=0., alpha=False, metal=0., only_emit=False):
    m = mat(tag, "#000000", rough, coat=coat, metal=metal); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; t = nt.nodes.new("ShaderNodeTexImage"); t.image = im; t.interpolation = "Cubic"; t.extension = "EXTEND"
    if not only_emit:
        nt.links.new(t.outputs[0], b.inputs["Base Color"])
    nt.links.new(t.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    if alpha:
        nt.links.new(t.outputs[1], b.inputs["Alpha"])
    return m


def grid(V, uv, m, **k):
    """V: rows x columns x 3"""
    r, c = V.shape[:2]; F = [(i * c + j, i * c + j + 1, (i + 1) * c + j + 1, (i + 1) * c + j) for i in range(r - 1) for j in range(c - 1)]; o = mesh("grid", V.reshape(-1, 3), F, m, True, **k); L = o.data.uv_layers.new(name="uv"); q = np.array(uv).reshape(-1, 2)[[x for f in F for x in f]]; L.data.foreach_set("uv", q.astype(np.float32).ravel()); return o


def wall(im, d, v0=-.3, v1=1.3, u0=-.3, u1=1.3, emit=1.):
    """a glowing picture far behind"""
    V = np.array([[at(u, v, d) for u in (u0, u1)] for v in (v0, v1)]); return grid(V, [[(0, 1), (1, 1)], [(0, 0), (1, 0)]], paint("wall", im, 1., emit, only_emit=True))


def product(kind, thick=.5, rough=.35, emit=.18, coat=.3, gain=1., sat=1.1, gamma=1., wb=(1, 1, 1), fix=None):
    """the product: its photo projected on a can, a bag or a lid. Returns (object, bottom of it in the picture, its half width)"""
    ph = cv2.imread(f"{work}/{name}_photo.png").astype(np.float32) / 255; ma = cv2.imread(f"{work}/{name}_mask.png", 0).astype(np.float32) / 255; h, w = ma.shape; ph = fix(ph, ma) if fix else ph
    x = np.clip(ph[..., ::-1] * np.float32(wb) * gain, 0, 1.5); l = (x @ np.float32([.3, .59, .11]))[..., None]; x = np.clip(l + (x - l) * sat, 0, 1) ** gamma
    fat = cv2.erode(ma, np.ones((9, 9))); k = fat < .99; y = cv2.GaussianBlur(x * (1 - k[..., None]), (0, 0), 9) / (cv2.GaussianBlur((~k).astype(np.float32), (0, 0), 9)[..., None] + 1e-4); x = np.where(k[..., None], y, x)       # clean edge: no colour of the old table
    im = picture("product", x, np.clip((cv2.GaussianBlur(cv2.erode(ma, np.ones((3, 3))), (0, 0), 1.2) - .15) / .7, 0, 1)); ys = np.flatnonzero((ma > .5).any(1)); v0, v1 = ys[0] / h, ys[-1] / h; rows, cols = 90, 61; vs, ts = np.linspace(v0, v1, rows), np.sin(np.linspace(-pi / 2, pi / 2, cols)); E = []
    for v in vs:
        q = np.flatnonzero(ma[min(h - 1, int(v * h))] > .5); E.append((q[0] / w, q[-1] / w) if len(q) else (np.nan, np.nan))
    E = np.array(E); g = np.arange(rows)
    for j in (0, 1):
        ok = ~np.isnan(E[:, j]); e = np.interp(g, g[ok], E[ok, j]); E[:, j] = cv2.GaussianBlur(e[:, None], (1, 9), 0)[:, 0] if kind != "lid" else e
    E += np.array([-.006, .006]); V, uv = np.zeros((rows, cols, 3)), np.zeros((rows, cols, 2)); R = np.nanmax(E[:, 1] - E[:, 0]) / 2 * U
    for i, v in enumerate(vs):
        for j, t in enumerate(ts):
            u = (E[i, 0] + E[i, 1]) / 2 + (E[i, 1] - E[i, 0]) / 2 * t; p = (v - v0) / (v1 - v0)
            dep = {"can": R * np.sqrt(max(0, 1 - t * t)), "bag": thick * np.sqrt(max(0, 1 - abs(t) ** 2.6)) * min(1, (np.sin(pi * np.clip(p, .015, .985))) ** .45), "lid": 0.}[kind]
            V[i, j] = at(u, v, D - dep); uv[i, j] = u, 1 - v
    o = grid(V, uv, paint("product", im, rough, emit, coat, True)); return o, v1, R


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def mix(a, b, t):
    return np.array(a) * (1 - t) + np.array(b) * t


hexa = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])


# ================================================================ 1. Warda: a table in the wheat, Sunday couscous
def ear(m, r):
    """one ear of wheat with its stalk, as one mesh, 1.5 tall"""
    V, F = [], []

    def tube(P, rad, n=5):
        b = len(V)
        for (x, y, z), q in zip(P, rad):
            V.extend([(x + q * np.cos(a), y + q * np.sin(a), z) for a in np.linspace(0, 2 * pi, n, endpoint=False)])
        F.extend([(b + i * n + j, b + i * n + (j + 1) % n, b + (i + 1) * n + (j + 1) % n, b + (i + 1) * n + j) for i in range(len(P) - 1) for j in range(n)])
    bend = r.uniform(.05, .3); path = lambda z: (bend * (z / 1.5) ** 3, 0, z); tube([path(z) for z in np.linspace(0, 1.15, 8)], [.009] * 8)
    for i, z in enumerate(np.linspace(1.08, 1.5, 13)):
        x, _, zz = path(z)
        for q in (0, 1, 2):
            a = i * 1.05 + q * 2 * pi / 3; dx, dy = np.cos(a), np.sin(a); k = np.array([x + dx * .03, dy * .03, zz]); up = np.array([dx * .35, dy * .35, 1]) / 1.07
            tube([k, k + up * .02, k + up * .05, k + up * .085, k + up * .10], [.002, .017, .021, .011, .001], 6); tube([k + up * .09, k + up * .20 + (dx * .02, dy * .02, 0), k + up * r.uniform(.28, .40) + (dx * .06, dy * .06, 0)], [.0022, .0016, .0005], 3)
    return mesh("ear", V, F, m, True)


def warda():
    eye(1.78, .9, 9.45)
    o, v1, R = product("bag", .62, .28, .10, .5, 1.10, 1.12, .95, (1.05, 1., .90)); zt = at(.5, v1 - .017, D)[2]
    h, w = 500, 700; y, x = np.mgrid[0:h, 0:w] / np.array([h, w])[:, None, None]; hor = .60; sky = mix(hexa("#F8B24A"), hexa("#4E7DB8"), smooth(hor - y, 0, .62)[..., None]); sky = mix(sky, hexa("#FFD98A"), np.exp(-((hor - y) / .10) ** 2)[..., None] * .8)
    r = np.hypot((x - .70) * 1.1, y - .47); sky = mix(sky, hexa("#FFF3CF"), np.exp(-(r / .16) ** 2)[..., None] * .95); cl = cv2.resize(noise(h, w, 90, 3)[:, : w // 5], (w, h)); sky = mix(sky, hexa("#FFE3B8"), (smooth(cl, .55, .9) * smooth(hor - y, .08, .4) * .55)[..., None]); g = mix(hexa("#D9962E"), hexa("#8A5A17"), smooth(y, hor, 1)[..., None]); sky = np.where((y > hor)[..., None], g, sky)
    wall(picture("sky", sky), 90, emit=1.5)
    wood = textured("table", "wood", (3.2, .9), "xy", .42, .25, .55, .02)[0]; box((9, 8, .16), wood, .02, loc=(0, D - 2.6, zt - .08)); m1, m2, m3 = mat("w1", "#D99A34", .55), mat("w2", "#E8B552", .55), mat("w3", "#B97B22", .6)
    ears = [ear(m, rng) for m in (m1, m2, m3, m1, m2)]
    for e in ears:
        e.location = (0, -50, 0)
    field = []
    for _ in range(2600):                                                  # the field
        d = 13.5 + 40 * rng.random() ** 1.8; q = link(bpy.data.objects.new("e", ears[rng.integers(5)].data), ((rng.random() - .5) * U * 1.5 * d / D, d, zt - .80 + rng.uniform(-.12, .16)), (rng.normal(0, .06), rng.normal(.05, .08), rng.uniform(0, 6.3)), (1.25,) * 3); field.append((q, q.rotation_euler.x, q.rotation_euler.y, q.location.x * .9 + d * .35))
    moves.append(lambda t: [setattr(q, "rotation_euler", (a, b + .055 * np.sin(2.1 * t + ph) + .02 * np.sin(5.3 * t + 2.7 * ph), q.rotation_euler.z)) for q, a, b, ph in field])
    mesh("ground", [(-90, 12.5, zt - .5), (90, 12.5, zt - .5), (90, 95, zt + .4), (-90, 95, zt + .4)], [(0, 1, 2, 3)], mat("gr", "#B5761E", .9))
    for x, y, a, t in ((-1.52, 8.75, 1.45, .3), (-1.35, 8.55, 1.5, .1), (-1.72, 8.6, 1.42, -.12), (-1.2, 8.8, 1.52, .45)):                 # ears lying on the table, left
        link(bpy.data.objects.new("e", ears[1].data), (x - .55, y, zt + .03), (0, a, t), (.95,) * 3)
    # the bowl of couscous
    bx, by, br = 1.24, 8.95, .74; clay, glaze = mat("clay", "#A8481F", .45, coat=.3), mat("gl", "#1F6B3A", .2, coat=.8)
    lathe([(0, .03), (.30, .03), (.34, 0), (.38, .05), (.60, .22), (.72, .42), (.76, .50), (.72, .51), (.66, .42), (.3, .2), (0, .16)], clay, loc=(bx, by, zt), scale=(br / .74,) * 3); lathe([(.722, .415), (.765, .50), (.755, .515), (.715, .51), (.70, .47)], glaze, loc=(bx, by, zt), scale=(br / .74 * 1.004,) * 3)
    grain = mat("grain", "#F0CC7A", .6); n = 9000; a, q = rng.uniform(0, 2 * pi, n), np.sqrt(rng.random(n)) * .70; hh = .46 + .30 * (1 - (q / .70) ** 2) ** 1.1; ico = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]); f = [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]
    C = np.c_[q * np.cos(a), q * np.sin(a), hh + rng.normal(0, .006, n)]; Z = rng.uniform(.010, .017, n)[:, None, None]; V = (C[:, None] + ico[None] * Z).reshape(-1, 3); mesh("couscous", V, [tuple(i * 6 + k for k in t) for i in range(n) for t in f], grain, True, loc=(bx, by, zt)); lathe([(0, .75), (.2, .725), (.4, .655), (.6, .53), (.69, .46), (.69, .3)], grain, loc=(bx, by, zt))
    veg = {"c": mat("car", "#E8651A", .35, coat=.4), "z": mat("zuc", "#5E8F2A", .35, coat=.4), "p": mat("pum", "#F2A21C", .4, coat=.4), "k": mat("chick", "#E9C27C", .4, coat=.3), "r": mat("tom", "#C4260F", .25, coat=.6), "g": mat("pep", "#2F7A26", .2, coat=.8)}
    top = lambda x, y: .47 + .30 * max(0, 1 - (x * x + y * y) / .49) ** 1.1
    for k, x, y, ry, rz, ln in (("c", -.10, -.20, 1.35, .5, .36), ("c", .20, -.12, 1.3, -.6, .36), ("z", .02, .06, 1.4, 1.3, .38), ("z", -.26, .02, 1.25, 2.3, .34), ("g", .10, -.30, 1.5, .1, .50), ("c", .25, .14, 1.35, 1.0, .33)):
        capsule(.062, .045, ln, veg[k], (bx + x - .15 * np.cos(rz), by + y - .15 * np.sin(rz), zt + top(x, y) + .06)).rotation_euler = (0, -ry, rz)
    for x, y, z in ((-.02, -.05, .15), (-.18, -.14, .09)):
        box((.17, .13, .12), veg["p"], .03, loc=(bx + x, by + y, zt + top(x, y) + z * .6), rot=(.2, .3, rng.uniform(0, 3)))
    for _ in range(26):
        x, y = rng.normal(0, .23, 2); ball(.032, veg["k"], (bx + x, by + y, zt + top(x, y) + .025), seg=12)
    ball(.085, veg["r"], (bx + .02, by - .12, zt + top(.02, -.12) + .06), (1, 1, .85))
    n = 700; a = rng.normal(0, 1, (n, 2)); C = np.c_[np.where(rng.random(n) < .5, .25, -.75) + a[:, 0] * .55, 8.55 + a[:, 1] * .22, np.full(n, zt + .012)]; mesh("spill", (C[:, None] + ico[None] * .013).reshape(-1, 3), [tuple(i * 6 + k for k in t) for i in range(n) for t in f], grain, True)
    for _ in range(14):
        ball(.035, veg["k"], (rng.uniform(.2, .9), rng.uniform(8.3, 8.8), zt + .035), seg=14)
    hidden(light("AREA", (4.5, 15.5, ZC + 2.6), (0, D, 0), 2600, "#FFB85C", 1.8)); hidden(light("AREA", (-3.8, 4.5, ZC + 2.6), (0, D, 0), 620, "#FFEFD8", 3)); hidden(light("AREA", (3.4, 5.5, ZC + 1.2), (.8, D, 0), 130, "#FFD59A", 2)); world("#7A6A58", .35)


# ================================================================ 2. Boga: cold
def ice(size, m, loc, rot):
    o = box((size, size * rng.uniform(.8, 1), size * rng.uniform(.75, 1)), m, size * .16, loc=loc, rot=rot); o.modifiers["b"].segments = 4; me = o.data
    me.vertices.foreach_set("co", (np.array([v.co[:] for v in me.vertices]) * rng.uniform(.86, 1.08, (8, 3))).ravel()); me.polygons.foreach_set("use_smooth", [True] * 6); return o


def boga():
    vb = .89; eye((vb - .5) * U * 1.25 + .35, 1.1, 9.5); air, wet_air = [], []; o, v1, R = product("can", rough=.24, emit=.16, coat=.8, gain=1.22, sat=1.22, gamma=1.02, wb=(1.02, 1.0, .97)); zt = at(.5, v1 - .004, D - R * .95)[2]
    h, w = 600, 700; y, x = np.mgrid[0:h, 0:w] / np.array([h, w])[:, None, None]; r = np.hypot((x - .5) * 1.0, (y - .42) * 1.1); wl = mix(hexa("#FFB01F"), hexa("#B23A06"), smooth(r, .05, .42)[..., None]); wl = mix(wl, hexa("#4A1204"), smooth(r, .34, .72)[..., None]); wall(picture("wall", wl), 24, emit=1.0)
    fl, _ = wet("floor", "#3A1204", .08, 2.2, .05); mesh("floor", [(-30, 2, zt), (30, 2, zt), (30, 24, zt), (-30, 24, zt)], [(0, 1, 2, 3)], fl)
    word = mat("word", "#F3E3C6", .5, .10); d = 13.2; k = d / D; t = text("BERDA", 1.0, word, .25, .012, loc=(0, d, 0)); bpy.context.view_layer.update(); f = U * (.46 if SPLIT else .87 if FILM else .93) * k / t.dimensions.x; t.scale = (f, f * (1.04 if SPLIT else .90), f)
    bpy.context.view_layer.update(); t.location = (at(.745, 0, d)[0], d, at(.5, .243, d)[2]) if SPLIT else (0, d, at(.5, .302, d)[2]); moves.append(lambda q: setattr(t.location, "x", follow(q, d)))
    im = mat("ice", "#F6FBFF", .05, glass=1.); b = im.node_tree.nodes["Principled BSDF"]; b.inputs["IOR"].default_value = 1.31; rough_up(im, 3.2, .35, .06, 3)
    for x, y, sz in ((.98, 9.3, .62), (1.62, 9.0, .56), (1.38, 10.1, .66), (-1.02, 9.2, .60), (-1.66, 9.5, .62), (-1.35, 10.4, .6), (.55, 8.3, .40), (-.62, 8.2, .36), (2.15, 9.9, .6), (-2.2, 10.2, .62), (1.12, 8.05, .30), (-1.35, 8.1, .42)):
        ice(sz, im, (x, y, zt + sz * .45), (rng.uniform(-.25, .25), rng.uniform(-.25, .25), rng.uniform(0, 1.6)))
    ice(.50, im, (1.42, 9.6, zt + .80), (.5, .3, .6)); ice(.46, im, (-1.32, 9.7, zt + .78), (.3, -.4, 1.1))
    for x, y, z, sz in ((1.52, 9.2, 2.5, .34), (-1.55, 9.0, 2.15, .38), (1.2, 8.6, 3.35, .22), (-1.15, 9.3, 3.5, .26), (1.72, 10.5, 3.9, .3), (-1.75, 10.5, 1.45, .22)):
        q = ice(sz, im, (x, y, zt + z - (1.0 if SPLIT and x > 1 and z > 3 else 0)), tuple(rng.uniform(0, 3, 3))); air.append((q, q.location.copy(), q.rotation_euler.copy(), rng.uniform(-1, 1, 3)))
    drop = mat("drop", "#FFFFFF", .03, glass=1.); drop.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 1.33; me = ball(1, drop, (0, -40, 0), seg=16).data                       # cold: drops on the can and in the air
    ma = cv2.imread(f"{work}/{name}_mask.png", 0); cx = .5
    for _ in range(620):
        v = rng.uniform(.30, .87); t_ = rng.uniform(-.93, .93); q = np.flatnonzero(ma[int(v * 2700)] > 128); hw = (q[-1] - q[0]) / 2 / 2160; u = (q[-1] + q[0]) / 2 / 2160 + hw * t_; dep = hw * U * np.sqrt(1 - t_ * t_); sz = .008 + .030 * rng.random() ** 4
        if .44 < v < .72 and abs(t_) < .85 and rng.random() < .72:
            continue
        link(bpy.data.objects.new("d", me), at(u, v, D - dep), (0, 0, 0), (sz, sz * .55, sz * rng.uniform(1, 1.5)))
    for _ in range(170):
        a = rng.uniform(0, 2 * pi); q = rng.uniform(.75, 2.2); sz = .010 + .045 * rng.random() ** 5; link(bpy.data.objects.new("d", me), (q * np.cos(a) * .95, rng.uniform(8.2, 10.6), zt + 1.6 + q * np.sin(a) * 1.0 + rng.uniform(-.3, 1.6)), (0, 0, 0), (sz,) * 3); o_ = bpy.context.scene.collection.objects[-1]; wet_air.append((o_, o_.location.z, rng.uniform(.08, .30)))

    def go(t):
        for q, p, r_, w_ in air:
            q.location.z = p.z + .16 * t + .03 * np.sin(2 * t + 5 * w_[0]); q.rotation_euler = [r_[i] + w_[i] * .55 * t for i in range(3)]
        for q, z_, v_ in wet_air:
            q.location.z = z_ + v_ * t
    moves.append(go)
    hidden(light("AREA", (-3.2, 6.2, ZC + 2.4), (0, D, 0), 420, "#FFF3E0", 3.6)); o = light("AREA", (3.3, 7.4, ZC + .6), (0, D, 0), 300, "#FFFFFF", 1); o.data.shape, o.data.size, o.data.size_y = "RECTANGLE", .5, 5; hidden(o); o.visible_glossy = True
    hidden(light("AREA", (0, 14.5, ZC + 3.6), (0, D, 0), 330, "#FFC046", 3)); hidden(light("AREA", (0, 12, zt + .3), (0, D, zt + .4), 160, "#FF9A2E", 2)); world("#C8A27A", .55)



# ================================================================ 3. Harissa: the tin is the lighthouse of the Cap Bon
def glow(tag, h, w, f):
    """a light drawn in a picture, seen on a plane that faces the lens: f(y, x) from 0 to 1"""
    y, x = np.mgrid[0:h, 0:w] / np.array([h, w])[:, None, None]; a = np.clip(f(y, x), 0, 1); return picture(tag, np.repeat(a[..., None], 3, 2), a)


def light_plane(im, color, d, u0, u1, v0, v1, power):
    m = bpy.data.materials.new("glow"); m.use_nodes = True; power, turn = power if isinstance(power, tuple) else (power, None); nt = m.node_tree; nt.nodes.clear(); t, e, tr, add, o = (nt.nodes.new("ShaderNode" + k) for k in ("TexImage", "Emission", "BsdfTransparent", "AddShader", "OutputMaterial")); t.image = im; e.inputs[0].default_value = (*lin(color), 1)
    mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = power; nt.links.new(t.outputs[0], mu.inputs[0]); nt.links.new(mu.outputs[0], e.inputs[1]); nt.links.new(e.outputs[0], add.inputs[0]); nt.links.new(tr.outputs[0], add.inputs[1]); nt.links.new(add.outputs[0], o.inputs[0])
    g = grid(np.array([[at(u, v, d) for u in (u0, u1)] for v in (v0, v1)]), [[(0, 1), (1, 1)], [(0, 0), (1, 0)]], m); g.visible_shadow = False; g.visible_diffuse = False
    if turn is not None:                                                    # the lamp of a lighthouse: strong when it looks at us, thin when it looks away
        moves.append(lambda t: setattr(mu.inputs[1], "default_value", power * (.35 + .65 * abs(np.cos(1.15 * t + turn)))))
    return g


def stars(sky, hor, n=420):
    h, w = sky.shape[:2]
    for _ in range(n):
        a, b = int(rng.random() ** 1.3 * hor * .8 * h), int(rng.random() * w); sky[a, b] = np.clip(sky[a, b] + rng.uniform(.2, .9), 0, 1)
    return sky


def house(x, y, z, sz, m, blue, lamp, dome=False):
    b = box((sz, sz * .9, sz * .8), m, sz * .03, loc=(x, y, z + sz * .4)); mesh("door", [(x - sz * .10, y - sz * .456, z), (x + sz * .10, y - sz * .456, z), (x + sz * .10, y - sz * .456, z + sz * .36), (x - sz * .10, y - sz * .456, z + sz * .36)], [(0, 1, 2, 3)], blue)
    for q in (-.3, .3):
        mesh("win", [(x + q * sz - sz * .08, y - sz * .457, z + sz * .42), (x + q * sz + sz * .08, y - sz * .457, z + sz * .42), (x + q * sz + sz * .08, y - sz * .457, z + sz * .62), (x + q * sz - sz * .08, y - sz * .457, z + sz * .62)], [(0, 1, 2, 3)], lamp)
    if dome:
        ball(sz * .38, m, (x, y, z + sz * .8), (1, 1, .8), seg=20)
    return b


def boat(x, y, z, k, hull, trim, lamp, turn=0.):
    """a small fishing boat, 1 long at k = 1"""
    e = empty((x, y, z)); e.rotation_euler = (0, 0, turn); L = np.linspace(-.5, .5, 15); V, F = [], []
    for t in L:
        b = .17 * (1 - abs(2 * t) ** 2.6) + .004; up = .13 + .16 * abs(2 * t) ** 2.2 * (1.15 if t > 0 else .8); V += [(t, -b, up), (t, -b * .55, -.02), (t, b * .55, -.02), (t, b, up), (t, b * .8, up - .02), (t, -b * .8, up - .02)]
    n = 6; F = [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(14) for j in range(n)]; o = mesh("hull", V, F, hull, True, parent=e); o.scale = (k,) * 3
    for r_, q in (((.20, .16, .16), (-.17, 0, .21)), ((.24, .2, .02), (-.17, 0, .30))):
        box(tuple(c * k for c in r_), trim, .004 * k, loc=tuple(c * k for c in q), parent=e)
    for a, b_ in (((.06, 0, .08), (.06, 0, .78)), ((.06, 0, .74), (.47, 0, .27)), ((.06, 0, .74), (-.47, 0, .24)), ((.06, 0, .60), (.36, 0, .56))):
        a, b_ = Vector(a) * k, Vector(b_) * k; q = (b_ - a); c = lathe([(.008 * k, 0), (.006 * k, q.length)], trim, 8, loc=a, parent=e); c.rotation_euler = q.to_track_quat("Z", "Y").to_euler()
    ball(.022 * k, lamp, (.06 * k, 0, .80 * k), parent=e, seg=12); moves.append(lambda t: (setattr(e, "rotation_euler", (.05 * np.sin(1.7 * t + x), .03 * np.sin(1.3 * t + y), turn)), setattr(e, "location", (x + .035 * t * np.cos(turn), y + .035 * t * np.sin(turn), z + .012 * np.sin(2 * t + x))))); return e


def sea(color, rough, scale, bump, z=0.):
    m, _ = wet("sea", color, rough, scale, bump); m.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = 0; m.node_tree.nodes["Noise Texture"].inputs["Detail"].default_value = 6; tc = m.node_tree.nodes["Texture Coordinate"]; mp = m.node_tree.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (.55, 1.9, 1); m.node_tree.links.new(tc.outputs["Object"], mp.inputs[0]); m.node_tree.links.new(mp.outputs[0], m.node_tree.nodes["Noise Texture"].inputs["Vector"])
    moves.append(lambda t: mp.inputs["Location"].__setattr__("default_value", (.05 * t, -.32 * t, .22 * t))); mesh("sea", [(-160, 1, z), (160, 1, z), (160, 220, z), (-160, 220, z)], [(0, 1, 2, 3)], m); return m


def harissa():
    eye(1.45, 2.2, 9.6, .62); o, v1, R = product("can", rough=.32, emit=.24, coat=.4, gain=1.42, sat=1.22, gamma=1.08, wb=(1.0, 1.02, 1.30)); base = at(.5, v1 - .012, D - R)[2]; top = at(.5, .535 - .22, D)[2]
    h, w = 900, 1000; y, x = np.mgrid[0:h, 0:w] / np.array([h, w])[:, None, None]; hor = (HZ + .3) / 1.6; q = smooth(hor - y, 0, .52)[..., None]; sky = mix(hexa("#F07A4A"), hexa("#7A3F78"), smooth(q, .0, .28)); sky = mix(sky, hexa("#1B2556"), smooth(q, .22, .62)); sky = mix(sky, hexa("#070C26"), smooth(q, .55, 1.)); cl = noise(h, w, 150, 8); cl = cv2.resize(cl[:, : w // 3], (w, h)); sky = mix(sky, hexa("#FF9A6B"), (smooth(cl, .52, .85) * np.exp(-((hor - y - .10) / .09) ** 2) * .65)[..., None]); sky = stars(sky, hor); wall(picture("sky", sky), 200, emit=1.0)
    sea("#0B2240", .10, 1.6, .22)
    n, r_ = 300, 190; gx, gy = np.meshgrid(np.linspace(-3.4, 5.2, n), np.linspace(7.4, 14.5, r_)); nz = noise(512, 512, 90, 5); nz2 = noise(512, 512, 26, 9, 5); sm = lambda t, a, b, k: t[((b - 7) * k).astype(int) % 512, ((a + 5) * k).astype(int) % 512]
    n1, n2 = sm(nz, gx, gy, 55), sm(nz2, gx, gy, 75); jag = (n1 - .5) * .95 + (n2 - .5) * .42; rad = np.hypot(gx * .95, gy - 9.95); hill = base * smooth(1.50 - rad - jag * smooth(rad, .75, 1.2), 0, .50)
    cape = base * .93 * smooth(1.05 - np.hypot((gx - 2.75) / 2.35, (gy - 11.3) / 1.65) - jag * .35, 0, .42); z = np.maximum(hill, cape); z = z * .55 + np.floor(z * 7 + n2 * 1.4) / 7 * .45 * (z > .05); z = z + (n2 - .5) * .10 * smooth(z, .05, .3) - .06; lim = np.hypot(gx, gy - 10) < R * 1.3; z = np.where(lim, base - .004, np.minimum(z, base + .02))
    rock = rough_up(mat("rock", "#8A6E5A", .9), 9, .9, .06, 8); nt = rock.node_tree; no, rp = nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeValToRGB"); no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 3.2, 8; rp.color_ramp.elements[0].color, rp.color_ramp.elements[1].color = (*lin("#4A3A36"), 1), (*lin("#B89373"), 1); rp.color_ramp.elements[0].position, rp.color_ramp.elements[1].position = .38, .64
    tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Object"], no.inputs["Vector"]); nt.links.new(no.outputs[0], rp.inputs[0]); nt.links.new(rp.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"]); mesh("rock", np.c_[gx.ravel(), gy.ravel(), z.ravel()], [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(r_ - 1) for j in range(n - 1)], rock, False)
    bush = rough_up(mat("bush", "#3F5A2C", .9), 30, .8, .05, 4)
    for _ in range(46):
        a, b = rng.uniform(-1.3, 3.8), rng.uniform(8.9, 12.2); q = float(z[np.argmin(abs(gy[:, 0] - b)), np.argmin(abs(gx[0] - a))])
        if q > base * .72 and np.hypot(a, b - 10) > R * 1.9:
            ball(rng.uniform(.03, .085), bush, (a, b, q + .01), (1.3, 1, .7), seg=10)
    white, blue, lamp, red, metal = mat("lime", "#F4EFE6", .7), mat("blue", "#1E6FC0", .4), mat("lamp", "#FFC25A", .5, 7.), mat("red", "#A80F0C", .35, coat=.4), mat("metal", "#D9D4C8", .3, metal=.7)
    H = lambda a, b: float(z[np.argmin(abs(gy[:, 0] - b)), np.argmin(abs(gx[0] - a))])
    for a, b, sz, dm in ((1.66, 10.95, .30, 0), (1.98, 10.80, .27, 1), (2.36, 10.75, .25, 0), (2.62, 11.0, .32, 0), (1.80, 11.35, .30, 0), (2.95, 11.2, .30, 1), (2.22, 11.5, .28, 0), (3.3, 11.6, .32, 0), (2.7, 11.9, .3, 0)):
        front = min(H(a + q * sz, b - sz * .5) for q in (-.45, 0, .45))
        if front > base * .72:                                              # only where the ground is flat enough, never hanging on the cliff
            house(a, b, front - .03, sz, white, blue, lamp, dm)
    lt = empty((0, D, top + .02)); bulb = mat("bulb", "#FFF0C0", .5, 26.); lathe([(R * .98, -.02), (R * .98, .05), (R * .80, .05), (R * .80, .08)], metal, parent=lt); lathe([(R * .46, .05), (R * .46, .12), (0, .12)], red, parent=lt); lathe([(0, .13), (.10, .14), (.13, .24), (.10, .34), (0, .36)], bulb, 32, parent=lt); lathe([(R * .54, .40), (R * .50, .44), (R * .22, .58), (.02, .64), (.012, .78), (0, .78)], red, parent=lt)
    for k in range(10):
        a = k * pi / 5 + .1; lathe([(.011, .12), (.011, .41)], metal, 8, loc=(R * .44 * np.cos(a), R * .44 * np.sin(a), 0), parent=lt)
    for k in range(22):
        a = k * pi / 11; lathe([(.008, .08), (.008, .20)], metal, 6, loc=(R * .86 * np.cos(a), R * .86 * np.sin(a), 0), parent=lt)
    pipe_ = [(R * .86 + .010 * np.cos(t), .20 + .010 * np.sin(t)) for t in np.linspace(0, 2 * pi, 9)]; lathe(pipe_, metal, parent=lt)
    vl = HZ - (top + .27 - ZC) / 5; f = lambda y, x: np.exp(-((y - .5) / (.012 + .40 * x)) ** 2) * (1 - x) ** 1.3 * smooth(x, 0, .02); beam = glow("beam", 500, 900, f); light_plane(beam, "#FFE3A0", 10.05, .5, 1.45, vl - .16, vl + .10, (1.5, 0)); light_plane(beam, "#FFE3A0", 10.05, .5, -.45, vl - .11, vl + .15, (1.15, .4)); halo = glow("halo", 400, 400, lambda y, x: np.exp(-(np.hypot(x - .5, y - .5) / .13) ** 1.1) * smooth(.5 - np.hypot(x - .5, y - .5), 0, .2)); light_plane(halo, "#FFD98A", 9.2, .5 - .34, .5 + .34, vl - .27, vl + .27, .5)
    hl, hl2 = mat("hull", "#1F6FC4", .35, coat=.5), mat("hull2", "#D8342A", .35, coat=.5); boat(-1.55, 9.2, .02, .75, hl, white, lamp, .35); boat(-2.6, 17, .02, .8, hl2, white, lamp, -.3); boat(2.7, 24, .02, .9, hl, white, lamp, 2.8)
    hidden(light("POINT", (0, D - .55, top + .30), (0, 0, 0), 9, "#FFD48A", .15)); hidden(light("AREA", (-3.6, 4.2, 4.4), (0, D, 1.6), 420, "#FFE9D0", 2.2)); hidden(light("AREA", (4.5, 14, 3.2), (0, D, 1.4), 520, "#FF7A4A", 2.5)); hidden(light("AREA", (-4.2, 12.5, 3), (0, D, 1.6), 260, "#5A7CFF", 2.5)); world("#33406E", .55)


# ================================================================ 4. El Manar: the tin is the sun, going down into the sea
def clean_rim(ph, ma):
    """the rusty edge of the lid becomes even: its colour is averaged along the circle"""
    ys, xs = np.nonzero(ma > .5); cx, cy, r = xs.mean(), ys.mean(), (np.ptp(xs) + np.ptp(ys)) / 4; P = cv2.warpPolar(ph, (1000, 3000), (cx, cy), r, cv2.WARP_POLAR_LINEAR | cv2.INTER_CUBIC); Q = np.vstack([P[-400:], P, P[:400]]); S = cv2.medianBlur((np.clip(Q, 0, 1) * 255).astype(np.uint8), 5); S = np.stack([cv2.blur(S[..., c], (1, 301)) for c in range(3)], 2)[400:-400] / 255.; w = smooth(np.arange(1000) / 1000, .905, .925)[None, :, None]; P = (P * (1 - w) + S * w).astype(np.float32)
    B_ = cv2.warpPolar(P, (ph.shape[1], ph.shape[0]), (cx, cy), r, cv2.WARP_POLAR_LINEAR | cv2.WARP_INVERSE_MAP | cv2.INTER_CUBIC); d = np.hypot(np.arange(ph.shape[1])[None] - cx, np.arange(ph.shape[0])[:, None] - cy) / r; k = (smooth(d, .88, .905) * (d < .999))[..., None]; return (ph * (1 - k) + B_ * k).astype(np.float32)


def manar():
    eye(.42, 2.8, 10, .625); o, v1, R = product("lid", rough=.35, emit=.50, coat=.2, gain=1.16, sat=1.15, gamma=1.03, wb=(1.05, 1.0, 1.0), fix=clean_rim); cz = at(.5, .475, D)[2]
    h, w = 900, 1000; y, x = np.mgrid[0:h, 0:w] / np.array([h, w])[:, None, None]; hor = (HZ + .3) / 1.6; r = np.hypot((x - .5) * 1.6 * U, (y - (.475 + .3) / 1.6) * 1.6 * U * 1.25) / R; an = np.arctan2(y - (.475 + .3) / 1.6, x - .5); q = smooth(r, .9, 3.6)[..., None]
    sky = mix(hexa("#FFC25E"), hexa("#FF7A33"), smooth(q, 0, .30)); sky = mix(sky, hexa("#D8413F"), smooth(q, .25, .62)); sky = mix(sky, hexa("#3B1F5C"), smooth(q, .55, 1.)); rays = smooth(np.cos(an * 18) * .5 + .5, .35, .65) * np.exp(-(r - 1) / 1.5); sky = mix(sky, hexa("#FFF0B8"), np.clip(rays * .30, 0, 1)[..., None]); cl = cv2.resize(noise(h, w, 170, 12)[:, : w // 4], (w, h)); c2 = smooth(cl, .54, .80) * smooth(hor - y, .0, .06) * smooth(r, 1.05, 1.5); sky = mix(sky, hexa("#FFC79A"), (c2 * .55)[..., None]); wall(picture("sky", sky), 200, emit=1.05)
    sea("#0E3550", .06, 1.25, .16); steel = mat("steel", "#C6D2E0", .24, .04, coat=.8, metal=.35); P = [(R * a, b) for a, b in ((.93, .0), (.945, .05), (.965, .075), (.985, .07), (1.005, .03), (1.01, -.04), (1.0, -.5), (.9, -.5))]; k = lathe(P, steel, 160, loc=(0, D, cz), rot=(pi / 2, 0, 0))
    dark, trim, lamp = mat("hull", "#1C4F9C", .35, coat=.5), mat("trim", "#F3ECDD", .5), mat("lamp", "#FFD98A", .5, 16.); red = mat("hull2", "#B8261E", .4, coat=.4)
    boat(1.30, 8.2, .0, .92, dark, trim, lamp, -.22); boat(-1.72, 12.5, .0, .8, red, trim, lamp, .3); boat(3.6, 22, 0, .9, dark, trim, lamp, 2.9)
    gm = mat("gull", "#FDFBF5", .6)
    for x_, y_, z_, k_, t in ((1.42, 9.2, 2.12, .30, .3), (1.76, 9.6, 1.72, .20, -.2), (-1.52, 9.3, 2.16, .27, .5), (-1.80, 9.7, 1.72, .18, -.3), (-1.22, 9.9, 2.44, .14, .1)):
        sp = np.linspace(-1, 1, 25); fold = lambda q, up: abs(q) * up - .55 * max(0, abs(q) - .42) * (.5 + up); ch = lambda q: .17 * (1 - abs(q) ** 1.6) + .012; wing = lambda up: np.array([(q * .72, (-.5 if e else .5) * ch(q) * 1.1 + .16 * abs(q) ** 1.5, fold(q, up) + .0) for e in (0, 1) for q in sp]); g_ = mesh("gull", wing(.42), [(i, i + 1, i + 26, i + 25) for i in range(24)], gm, True, loc=(x_, y_, z_), rot=(.75, t * .5, t * .6), scale=(k_ * 1.35,) * 3); b_ = ball(.085, gm, (0, .02, -.01), (.62, 2.3, .62), g_, 14); beak = ball(.028, mat("beak", "#F29A1F", .5), (0, -.21, -.02), (.6, 2.2, .6), g_, 10)

        def fly(t_, g_=g_, wing=wing, p=(x_, y_, z_), ph=x_ * 3, sd=np.sign(x_)):
            g_.data.vertices.foreach_set("co", wing(.42 + .34 * np.sin(6.2 * t_ + ph)).ravel()); g_.data.update(); g_.location = (p[0] - sd * .10 * t_, p[1], p[2] + .05 * t_ + .02 * np.sin(6.2 * t_ + ph + 1.6))
        moves.append(fly)
    hidden(light("AREA", (-2.6, 2.5, 3.2), (0, D, cz), 330, "#FFF2DC", 2.5)); hidden(light("AREA", (3.5, 5, 1.8), (1.2, 8, .3), 90, "#FFC58A", 1.5)); hidden(light("AREA", (0, 16, 3.5), (0, D, 0), 500, "#FFB45C", 4)); world("#8A5A50", .5)


# ================================================================ 5. Saida OXO: cut paper
def flat(tag, pts, d, m, thick=.03):
    """a piece of paper: outline in picture coordinates, at distance d"""
    P = [at(u, v, d) for u, v in pts]; n = len(P); V = P + [(a, b + thick, c) for a, b, c in P]; return mesh(tag, V, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], m)


def torn(pts, amp=.004, step=.012):
    out_ = []
    for (a, b), (c, d_) in zip(pts, pts[1:] + pts[:1]):
        n = max(2, int(np.hypot(c - a, d_ - b) / step))
        for t in np.linspace(0, 1, n, endpoint=False):
            out_.append((a + (c - a) * t + rng.normal(0, amp * .7), b + (d_ - b) * t + rng.normal(0, amp * .6)))
    return out_


def biscuit(loc, rot, k, gold, choc):
    e = empty(loc); e.rotation_euler = rot; n = 64
    for zz in (-.16, .10):
        P = [(0, zz), (.93, zz), (.99, zz + .02), (1, zz + .06), (.98, zz + .10), (.93, zz + .12), (.80, zz + .115), (.78, zz + .095), (.74, zz + .095), (.72, zz + .115), (0, zz + .12)]; lathe([(a * k, b * k) for a, b in P], gold, n, parent=e)
    lathe([(0, -.05 * k), (.93 * k, -.05 * k), (.97 * k, .02 * k), (.93 * k, .10 * k), (0, .10 * k)], choc, n, parent=e)
    c = .37; ln = 2 * np.sqrt(.70 ** 2 - c * c / 2)                          # a lattice of thin ridges, and four holes that show the chocolate
    for zz, sg in ((.212, 1), (-.152, -1)):
        for a, b, t in ((c / 2, c / 2, -pi / 4), (-c / 2, -c / 2, -pi / 4), (c / 2, -c / 2, pi / 4), (-c / 2, c / 2, pi / 4)):
            box((ln * k, .045 * k, .035 * k), gold, .015 * k, loc=(a * k, b * k, zz * k), rot=(0, 0, t), parent=e)
        for a in (-c, c):
            for b in (-c, c):
                ball(.115 * k, choc, (a * k, b * k, (zz + .006 * sg) * k), (1, 1, .10), e, 20); lathe([(.112 * k, -.01 * k), (.150 * k, .018 * k), (.165 * k, -.01 * k)], gold, 28, loc=(a * k, b * k, zz * k), parent=e)
    return e


def oxo():
    eye(0, None); K = {k: rough_up(mat(k, c, .8), 60, .12, .004, 3) for k, c in (("yellow", "#FFC21A"), ("red", "#E5322B"), ("blue", "#1F3FB5"), ("bone", "#F5EFE2"), ("ink", "#141212"), ("brown", "#4A2413"))}
    flat("bg", [(-.4, -.4), (1.4, -.4), (1.4, 1.4), (-.4, 1.4)], 11.2, K["bone"])
    for col, d, pts in (("blue", 11.05, [(-.3, -.3), (.71, -.3), (.62, -.1), (.40, .36), (-.3, .56)]), ("yellow", 11.0, [(.63, -.3), (1.3, -.3), (1.3, .50), (.74, .30)]), ("red", 10.95, [(-.3, .65), (.34, .46), (.47, 1.3), (-.3, 1.3)]), ("ink", 10.95, [(.62, .52), (1.3, .35), (1.3, .82), (.74, .78)]), ("yellow", 10.85, [(-.3, .88), (.30, .80), (.66, 1.3), (-.3, 1.3)]), ("blue", 10.85, [(.56, .84), (1.3, .70), (1.3, 1.3), (.62, 1.3)])):
        flat("paper", torn(pts), d, K[col])
    o, v1, R = product("can", rough=.3, emit=.30, coat=.5, gain=1.12, sat=1.15); o.location.y = -.25
    ma = cv2.resize(cv2.imread(f"{work}/{name}_mask.png", 0), (1080, 1350))
    for col, d, fat, dx, dy in (("bone", 10.12, 17, 0, 0), ("red", 10.30, 21, .030, .014), ("blue", 10.45, 21, -.034, -.010), ("yellow", 10.6, 21, .052, .032)):
        z = cv2.dilate(ma, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * fat + 1,) * 2)); c = max(cv2.findContours((cv2.GaussianBlur(z, (0, 0), 4) > 127).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)[:, 0][::6]; flat("line", [(a / 1080 + dx, b / 1350 + dy) for a, b in c][::-1], d, K[col], .05)
    gold, choc = rough_up(mat("gold", "#D98E3A", .55, coat=.15), 14, .35, .02, 5), mat("choc", "#3A1A0C", .3, coat=.5)
    for u, v, d, k, rot in ((.835, .40, 9.0, .40, (1.15, .2, .3)), (.165, .56, 9.1, .36, (1.9, -.35, .2)), (.80, .80, 8.7, .46, (1.35, -.4, 1.0)), (.17, .885, 8.9, .34, (1.0, .35, .5)), (.93, .60, 9.6, .20, (2.2, .4, .1))):
        q = biscuit(at(u, v, d), rot, k, gold, choc); moves.append(lambda t, q=q, r_=rot, p=at(u, v, d), w_=rng.uniform(-1, 1, 3): (setattr(q, "rotation_euler", [r_[i] + .45 * w_[i] * t for i in range(3)]), setattr(q, "location", (p[0], p[1], p[2] + .05 * np.sin(1.6 * t + 4 * w_[0])))))
    for _ in range(120):
        a, q = rng.uniform(0, 2 * pi), rng.uniform(.22, .62); ball(rng.uniform(.012, .045), gold if rng.random() < .7 else choc, at(.5 + q * np.cos(a) * .95, .58 + q * np.sin(a) * .7, rng.uniform(8.8, 10)), tuple(rng.uniform(.5, 1.1, 3)), seg=8)
    f = bpy.data.fonts.load(HERE + "/fonts/Chango-Regular.ttf"); faces = [K["yellow"], K["bone"]]

    def letter(ch, size, off, depth, m):
        c = bpy.data.curves.new("t", "FONT"); c.body, c.font, c.size, c.align_x, c.align_y, c.extrude, c.offset = ch, f, size, "CENTER", "CENTER", depth / 2, off; c.materials.append(m); return link(bpy.data.objects.new("t", c), (0, -60, 0), (pi / 2, 0, 0))
    T = "9ARMECH!"; L = [letter(c, .70, 0, .1, K["ink"]) for c in T]; bpy.context.view_layer.update(); wd = [o_.dimensions.x + .075 for o_ in L]; wd[-1] -= .03; W = .47 if SPLIT else .84 if FILM else .93; mid = .748 if SPLIT else .5; k = U * W * .89 / sum(wd); u = mid - W / 2
    for i, (ch, a) in enumerate(zip(T, wd)):
        a = a * k / (U * .89); uc = u + a / 2; u += a; p = (uc - mid) / (W / 2) * .93; v = (.088 if SPLIT else .115) + .040 * (W / .93) * p * p; tilt = -p * .15 + (-.04, .05)[i % 2]
        for off, depth, dd, mt in ((-.004 * W, .10, 8.9, faces[i % 2]), (.032 * W, .06, 9.02, K["ink"]), (.064 * W, .05, 9.12, K["red"])):
            o_ = letter(ch, .70 * k, off, depth, mt); o_.location = at(uc, v, dd); o_.rotation_euler = (pi / 2, tilt, 0); moves.append(lambda t, o_=o_, i=i, tilt=tilt, p=o_.location.copy(): (setattr(o_, "location", (p.x + follow(t, p.y), p.y, p.z)), setattr(o_, "scale", (max(.001, pop((t - .20 - .055 * i) / .32)),) * 3), setattr(o_, "rotation_euler", (pi / 2, tilt + .035 * np.sin(4 * t + i), 0))))
    hidden(light("AREA", (-3.2, 3.5, 4.0), (0, D, 0), 900, "#FFF6E8", 1.3)); hidden(light("AREA", (3.5, 3, -.5), (0, D, 0), 160, "#FFFFFF", 4)); world("#FFFFFF", .55)


def pop(x):
    """0 to 1 with a small bounce"""
    x = min(1, max(0, x)); return 1 + 2.4 * (x - 1) ** 3 + 1.4 * (x - 1) ** 2


globals()[name]()
if not FILM:
    s.render.filepath = out; bpy.ops.render.render(write_still=True); sys.exit()
span, _, part = FILM.partition(":"); a, b = map(int, span.split("-")); k, n = map(int, (part or "0/1").split("/")); cam, z0 = s.camera, s.camera.location.z; aim_z = at(.5, .52, D)[2]
for f in range(a + k, b + 1, n):
    path = f"{out}_{f:04d}.png"
    if os.path.exists(path):
        continue
    t = f / 30; x = y = glide(t); cam.location = (x, y, z0); cam.rotation_euler = (pi / 2, 0, np.arctan(x / (D - y))); cam.data.shift_y = (HZ - .5) * 1.25 * D / (D - y)
    if cam.data.dof.use_dof:
        cam.data.dof.focus_distance = foc - y
    for m in moves:
        m(t)
    s.render.filepath = path; bpy.ops.render.render(write_still=True)
