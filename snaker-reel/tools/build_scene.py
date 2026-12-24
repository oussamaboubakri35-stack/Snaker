"""Builds the whole scene (tower, props, snake, light, camera) and its animation in Blender.
Usage: python3 build_scene.py OUT.blend SNAKE.pc2"""
import json
import math
import os
import random
import sys

import bpy  # noqa: I001
import numpy as np
from mathutils import Euler, Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import snake  # noqa: E402
from timeline import (BONK, CAP, D, DEFLATE, FPS, GROW, HIT, LETTERS, NFRAMES, POPS, S_LAND, SIGN,  # noqa: E402
                      SNAP, SPIN, SWEEP, TAG, Z, clamp, ease, ring, spring, track)

ROOT = os.path.dirname(HERE)
FONTS = os.path.join(ROOT, "assets", "fonts")
TEX = os.path.join(ROOT, "assets", "textures")
out_blend, cache = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
COL = scene.collection
random.seed(7)


# ---------------------------------------------------------------- materials
def rgb(h, a=1.0):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (a,)


_m = {}


def mat(name, color="#ffffff", rough=.5, metal=0.0, coat=0.0, bump=0.0, scale=20, emit=0.0, image=None, var=0.0):
    if name in _m:
        return _m[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    col = rgb(color)
    b.inputs["Base Color"].default_value = col
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = .12
    if emit:
        b.inputs["Emission Color"].default_value = col
        b.inputs["Emission Strength"].default_value = emit
    if image:
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(os.path.join(TEX, image), check_existing=True)
        t.image.pack()
        nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    if bump or var:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = 4
        nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
        if bump:
            bp = nt.nodes.new("ShaderNodeBump")
            bp.inputs["Strength"].default_value = bump
            bp.inputs["Distance"].default_value = .02
            nt.links.new(n.outputs["Fac"], bp.inputs["Height"])
            nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
        if var:
            r = nt.nodes.new("ShaderNodeMapRange")
            r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = .3, .7
            r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = max(0.02, rough - var), rough + var
            nt.links.new(n.outputs["Fac"], r.inputs["Value"])
            nt.links.new(r.outputs["Result"], b.inputs["Roughness"])
    _m[name] = m
    return m


PLASTER = mat("plaster", "#F1EADD", .85, bump=.35, scale=9)
NICHE = mat("niche", "#1B5C9C", .8, bump=.25, scale=9)
BLUE = mat("blue", "#0F4C8A", .38, coat=.4, bump=.08, scale=14)
CREAM = mat("cream", "#F6EFDF", .45, coat=.2)
CLAY = mat("clay", "#C4622D", .6)
STUD = mat("stud", "#1a1c20", .35, .8)
METAL = mat("metal", "#b9bec4", .25, 1.0)
CARD = mat("card", "#C79A63", .9, bump=.2, scale=40)
INK = mat("ink", "#14181d", .5)
FLOOR = mat("floor", "#8C5A43", .30, bump=.06, scale=2.2, var=.14)
TILE = mat("tile", rough=.22, coat=.6, image="tile.png")
# the two colours of the Snaker logo (snaker/public/favicon.svg)
MARK_B = mat("brandink", "#101216", .40, coat=.3)
MARK_G = mat("brandmint", "#52C98F", .42, coat=.2, emit=.22)


# ---------------------------------------------------------------- geometry
def link(ob, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    COL.objects.link(ob)
    ob.location, ob.rotation_euler = loc, rot
    if parent:
        ob.parent = parent
    return ob


def empty(name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    return link(bpy.data.objects.new(name, None), parent, loc, rot)


def mesh(name, V, F, m, smooth=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in V], [], F)
    for x in (m if isinstance(m, (list, tuple)) else [m]):
        me.materials.append(x)
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.update()
    return bpy.data.objects.new(name, me)


def box(name, size, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), bevel=.02):
    x, y, z = (s / 2 for s in size)
    V = [(a, b, c) for a in (-x, x) for b in (-y, y) for c in (-z, z)]
    F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    ob = link(mesh(name, V, F, m), parent, loc, rot)
    if bevel:
        b = ob.modifiers.new("b", "BEVEL")
        b.width, b.segments = min(bevel, min(size) * .45), 3
        b.harden_normals = False
        ob.data.polygons.foreach_set("use_smooth", [True] * 6)
        ob.modifiers.new("wn", "WEIGHTED_NORMAL")
    return ob


def lathe(name, prof, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), n=40, caps=True):
    """prof: [(radius, z)] revolved around z."""
    V = [(r * math.cos(2 * math.pi * j / n), r * math.sin(2 * math.pi * j / n), z) for r, z in prof for j in range(n)]
    F = snake.grid_faces(len(prof), n, 0)
    k = (len(prof) - 1) * n
    if caps:
        F += [tuple(range(n))[::-1], tuple(range(k, k + n))]
    ob = link(mesh(name, V, F, m, True), parent, loc, rot)
    e = ob.modifiers.new("e", "EDGE_SPLIT")
    e.split_angle = math.radians(38)
    return ob


def shape(name, loops, depth, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), bevel=.008):
    """Extruded 2D shape standing in the xz plane, front face toward the camera (-y).
    loops: list of [(x, z)], inner loops become holes."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.fill_mode = "2D", "BOTH"
    cu.extrude, cu.bevel_depth, cu.bevel_resolution = max(.0005, depth / 2 - bevel), bevel, 2
    for lp in loops:
        sp = cu.splines.new("POLY")
        sp.points.add(len(lp) - 1)
        for p, (x, z) in zip(sp.points, lp):
            p.co = (x, z, 0, 1)
        sp.use_cyclic_u = True
    cu.materials.append(m)
    ob = bpy.data.objects.new(name, cu)
    return link(ob, parent, loc, (math.pi / 2 + rot[0], rot[1], rot[2]))


_f = {}


def text(body, font, size, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), depth=.03, bevel=.004, align="CENTER", space=1.0):
    if font not in _f:
        _f[font] = bpy.data.fonts.load(os.path.join(FONTS, font + ".ttf"))
    cu = bpy.data.curves.new("t_" + body, "FONT")
    cu.body, cu.font, cu.size = body, _f[font], size
    cu.align_x, cu.align_y, cu.space_character = align, "CENTER", space
    cu.extrude, cu.bevel_depth, cu.resolution_u = depth / 2, bevel, 6
    cu.materials.append(m)
    return link(bpy.data.objects.new("t_" + body, cu), parent, loc, (math.pi / 2 + rot[0], rot[1], rot[2]))


def arch(w, z0, spring_z, top, n=28, horseshoe=.0):
    """Arch opening outline: straight sides, then a round (optionally horseshoe) head."""
    rx, rz = w / 2 + horseshoe, top - spring_z
    a0 = math.acos((w / 2) / rx)
    P = [(-w / 2, z0)]
    for i in range(n + 1):
        a = math.pi + a0 - (math.pi + 2 * a0) * i / n
        P.append((rx * math.cos(a), spring_z + rz * math.sin(a)))
    P.append((w / 2, z0))
    return P


SNK = json.load(open(os.path.join(TEX, "snaker_mark.json")))


def rounded(w, r, n=12):
    """Rounded square outline."""
    k = w / 2 - r
    return [(sx * k + r * math.cos(a), sz * k + r * math.sin(a)) for sx, sz, a0 in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3))
            for a in np.linspace(a0 * math.pi / 2, (a0 + 1) * math.pi / 2, n)]


def brand_mark(parent, size, depth=.03, loc=(0, 0, 0)):
    """The Snaker logo: ink tile with rounded corners (radius 14/64, as in the SVG) and the mint S raised on it.
    size: side of the tile. loc: centre of the tile's back face."""
    e = empty("logo_", loc, parent)
    shape("logo_tile", [rounded(size, size * 14 / 64)], depth, MARK_B, e, (0, -depth / 2, 0), bevel=min(.006, depth * .2))
    shape("logo_s", [[(x * size, z * size) for x, z in lp] for lp in SNK], depth, MARK_G, e, (0, -depth, 0), bevel=min(.006, depth * .2))
    return e


# ---------------------------------------------------------------- animation
def fcurves(ob):
    ob.animation_data_create()
    if not ob.animation_data.action:
        ob.animation_data.action = bpy.data.actions.new(ob.name + "_a")
    act = ob.animation_data.action
    return lambda path, i: act.fcurve_ensure_for_datablock(ob, path, index=i)


FR = np.arange(0, NFRAMES + 2)


def bake(ob, loc=None, rot=None, scale=None):
    """Sample functions of time on every frame. Constant channels are written once."""
    fc = fcurves(ob)
    for path, fn in (("location", loc), ("rotation_euler", rot), ("scale", scale)):
        if fn is None:
            continue
        vals = []
        for f in FR:
            v = fn(f / FPS)
            vals.append((v, v, v) if isinstance(v, (int, float)) else tuple(v))
        vals = np.array(vals, float)
        for i in range(3):
            c = fc(path, i)
            y = vals[:, i]
            if np.ptp(y) < 1e-6:
                fr, y = FR[:1], y[:1]
            else:
                fr = FR
            c.keyframe_points.add(len(fr))
            c.keyframe_points.foreach_set("co", np.stack([fr, y], 1).ravel())
            c.keyframe_points.foreach_set("interpolation", [1] * len(fr))
            c.update()


def pop(k):
    """Props of floor k spring in as the snake arrives, so the niches above stay clean for captions."""
    t0 = ARRIVE[k]
    return lambda t: max(.0001, spring(t, t0, 2.4, 7))


ARRIVE = {1: 4.02, 2: 6.28, 4: 10.80, 5: 13.25, 6: 15.50}

# ================================================================ SET
def ledge(k):
    z = Z[k]
    box(f"ledge{k}", (2.62, .84, .12), BLUE, loc=(0, -.34, z - .06), bevel=.03)
    # tile band under the ledge
    n = 12
    V, F, uv = [], [], []
    for i in range(n):
        x0, x1 = -1.2 + 2.4 * i / n, -1.2 + 2.4 * (i + 1) / n
        o = len(V)
        V += [(x0, -.006, z - .32), (x1, -.006, z - .32), (x1, -.006, z - .12), (x0, -.006, z - .12)]
        F.append((o, o + 1, o + 2, o + 3)); uv += [(0, 0), (1, 0), (1, 1), (0, 1)]
    t = mesh(f"tiles{k}", V, F, TILE)
    t.data.uv_layers.new(name="uv").data.foreach_set("uv", [c for p in uv for c in p])
    link(t)
    if k < 7:
        for sx in (-1, 1):                              # small brackets
            box("br", (.09, .5, .16), BLUE, loc=(1.05 * sx, -.28, z - .19), bevel=.02)


def floor_shell(k):
    z, h = Z[k], Z[k + 1] - Z[k]
    outer = [(-1.2, z), (-1.2, z + h), (1.2, z + h), (1.2, z)]
    if k == 0:
        hole = arch(1.02, z + .02, z + 1.15, z + 1.78, horseshoe=.10)
    else:
        hole = arch(2.0, z + .0, z + .62, z + 1.14)
    outer = [(-1.2, z - .0), (-1.2, z + h), (1.2, z + h), (1.2, z - .0)]
    shape(f"front{k}", [outer, hole[::-1]], .14, PLASTER, loc=(0, .07, 0), bevel=.012)
    for sx in (-1, 1):
        box("side", (.12, .92, h), PLASTER, loc=(1.14 * sx, .60, z + h / 2), bevel=0)
    box("back", (2.2, .06, h), NICHE if k else BLUE, loc=(0, .95 if k else .22, z + h / 2), bevel=0)
    if k:
        box("shelf", (2.2, .95, .05), NICHE, loc=(0, .52, z - .02), bevel=0)
        # raised blue line around the arch
        a, b = arch(2.10, z, z + .62, z + 1.19), arch(2.0, z, z + .62, z + 1.14)
        shape("trim", [a, b[::-1]], .05, BLUE, loc=(0, -.01, 0), bevel=.006)


for k in range(0, 7):
    floor_shell(k)
for k in range(1, 8):
    ledge(k)
# roof: parapet and a small white dome
box("roof", (2.4, 1.1, .1), PLASTER, loc=(0, .5, Z[7] - .02), bevel=.02)
lathe("dome", [(.62 * math.cos(a), .60 * math.sin(a)) for a in np.linspace(0, 1.5, 14)], PLASTER, loc=(-.10, .72, Z[7] + .03))
lathe("finial", [(.03, 0), (.055, .05), (.02, .1), (.04, .15), (.004, .24)], BLUE, loc=(-.10, .72, Z[7] + .62), n=16)

# studded door
door_pts = arch(1.02, .02, 1.15, 1.78, horseshoe=.10)
shape("door", [door_pts], .06, BLUE, loc=(0, .13, 0), bevel=.004)
a, b = arch(1.22, 0, 1.15, 1.89, horseshoe=.10), arch(1.02, 0, 1.15, 1.78, horseshoe=.10)
shape("doorframe", [a, b[::-1]], .12, CLAY, loc=(0, -.01, 0), bevel=.012)
box("doorsplit", (.018, .02, 1.72), INK, loc=(0, .095, .88), bevel=0)
sv, sf = [], []


def stud(x, z, r=.017):
    o = len(sv)
    sv.extend(snake.ellipsoid(np.array([x, .10, z]), np.array([0, -1.0, 0]), np.array([0, 0, 1.0]), (r, r * .7, r), 6, 10).tolist())
    sf.extend(snake.grid_faces(6, 10, o))


for sx in (-1, 1):
    for x in (.08, .40):
        for i in range(11):
            stud(sx * x, .14 + i * .095)
    for z in (.14, .62, 1.09):
        for i in range(4):
            stud(sx * (.08 + .32 * i / 3), z)
    for rr in (.20, .11):                                # medallions
        for i in range(14):
            aa = 2 * math.pi * i / 14
            stud(sx * .24 + rr * .62 * math.cos(aa), .86 + rr * .9 * math.sin(aa), .012)
            stud(sx * .24 + rr * .62 * math.cos(aa), .38 + rr * .9 * math.sin(aa), .012)
    for i in range(9):
        aa = math.pi / 2 * (i + .5) / 9
        stud(sx * .46 * math.cos(aa), 1.20 + .46 * math.sin(aa))
link(mesh("studs", sv, sf, STUD, True))
for sx in (-1, 1):
    lathe("knob", [(.0, -.03), (.035, -.02), (.04, .0), (.02, .02), (.02, .05)], mat("brass", "#D9A441", .25, 1.0), loc=(sx * .09, .06, .86), rot=(math.pi / 2, 0, 0), n=16)
box("step", (1.5, .5, .09), PLASTER, loc=(0, -.12, .045), bevel=.02)

# bougainvillea and a clay pot
PINK, LEAF = mat("pink", "#E0357F", .6), mat("leaf", "#3C7A3A", .6)
for m_, n, sz in ((PINK, 520, .062), (LEAF, 240, .07)):
    V, F = [], []
    for i in range(n):
        h = random.random() ** .8
        c = Vector((1.22 + random.gauss(0, .13 + .10 * (1 - h)), -.10 + random.gauss(0, .12), .55 + 1.75 * h))
        e = Euler([random.uniform(0, 6.28) for _ in range(3)])
        o = len(V)
        for x, y, z_ in ((-1, 0, 0), (0, -.7, .25), (1, 0, 0), (0, .7, .25)):
            V.append(c + e.to_matrix() @ Vector((x, y, z_)) * sz * random.uniform(.7, 1.1))
        F.append((o, o + 1, o + 2)); F.append((o, o + 2, o + 3))
    link(mesh("bloom", V, F, m_))
lathe("pot", [(.16, 0), (.24, .36), (.27, .38), (.27, .46), (.22, .46)], CLAY, loc=(1.22, -.16, 0))
lathe("trunk", [(.035, 0), (.02, 1.4)], mat("wood", "#5b3b25", .8), loc=(1.22, -.12, .4), n=10)

# ground
box("ground", (400, 400, .1), FLOOR, loc=(0, 60, -.05), bevel=0)


# ================================================================ PROPS
# --- hook: the cheap sign
sg = empty("sign_pivot")
cheap = [("Y", "Lobster", "#E23A2E"), ("O", "PressStart2P", "#7C3AED"), ("U", "Pacifico", "#1C9C4A"), ("R", "PlayfairDisplaywght800", "#111111")]
cheap2 = [("B", "Bangers", "#E08A00"), ("R", "PressStart2P", "#D1126B"), ("A", "Pacifico", "#1552C8"), ("N", "PlayfairDisplaywght800", "#111111"), ("D", "Lobster", "#E23A2E")]
SW, SH = 1.42, .72
box("sign_b", (SW, .06, SH), mat("signyellow", "#FFE14A", .5), sg, bevel=.015)
box("sign_f", (SW + .06, .05, SH + .06), mat("pinkframe", "#FF6FAE", .5), sg, loc=(0, .02, 0), bevel=.015)
for row, z, st, size in ((cheap, .165, .31, .33), (cheap2, -.165, .27, .35)):
    for i, (ch, f, c) in enumerate(row):
        sz = size * {"PressStart2P": .78, "Anton": .95, "Pacifico": .95}.get(f, 1.12)
        text(ch, f, sz, mat("c" + c, c, .5), sg, ((i - (len(row) - 1) / 2) * st, -.045, z + (.02 if i % 2 else -.02)),
             (0, math.radians([-7, 5, -4, 8, -6][i]), 0), .03)
SX, SZ = .34, 1.72                                       # resting centre while it still hangs
G0 = SH / 2 + .03


def sign_loc(t):
    if t < SNAP:
        a = .035 * math.sin(9 * t)
        return SX + .02 * math.sin(9 * t), -.86, SZ + abs(a) * .1
    if t < SNAP + .42:                                   # swings on the left chain
        a = sign_rot(t)[1]
        hx, hz = SX - SW * .42, SZ + SH / 2
        r = Vector((SW * .42, 0, -SH / 2))
        r = Matrix.Rotation(a, 3, "Y") @ r
        return hx + r.x, -.86, hz + r.z
    p = sign_loc(SNAP + .4199)
    u = clamp((t - SNAP - .42) / (HIT - SNAP - .42))
    zf = .92
    x = p[0] + (.33 - p[0]) * u
    z = p[2] + (zf - p[2]) * u * u
    z += .10 * abs(math.sin(math.pi * clamp((t - HIT) / .20))) * (t > HIT)
    y = -.86 - .52 * u
    k = ease((t - HIT - .20) / .22, "in")                 # then it slams down onto its long edge
    return x + .05 * k, y, z * (1 - k) + (G0 + .03) * k


def sign_rot(t):
    if t < SNAP:
        return 0, .05 + .035 * math.sin(9 * t), 0
    a = .05 + 1.12 * ease((t - SNAP) / .34, "in") - .16 * ring(t, SNAP + .30, 3, 5)
    u = clamp((t - SNAP - .42) / (HIT - SNAP - .42))
    a += (math.pi / 2 - a) * u
    k = ease((t - HIT - .20) / .22, "in")
    a = a * (1 - k) + .07 * k + .05 * ring(t, HIT + .42, 5, 7)
    return -.20 * k, a, .10 * k


bake(sg, sign_loc, sign_rot)


def chain(name, n, m=METAL, r=.028, th=.007, parent=None, loc=(0, 0, 0)):
    V, F = [], []
    for i in range(n):
        o = len(V)
        for a in np.linspace(0, 2 * math.pi, 12, endpoint=False):
            for b_ in np.linspace(0, 2 * math.pi, 6, endpoint=False):
                rr = r + th * math.cos(b_)
                x, y, z = rr * .7 * math.cos(a), th * math.sin(b_), rr * 1.25 * math.sin(a)
                if i % 2:
                    x, y = y, x
                V.append((x, y, z - i * r * 1.9))
        F += [(o + p * 6 + q, o + p * 6 + (q + 1) % 6, o + ((p + 1) % 12) * 6 + (q + 1) % 6, o + ((p + 1) % 12) * 6 + q) for p in range(12) for q in range(6)]
    return link(mesh(name, V, F, m, True), parent, loc)


for sx in (-1, 1):
    c = chain("ch", 4, loc=(SX + sx * SW * .42, -.735, 2.27))
    bake(c, rot=lambda t, sx=sx: (0, (.5 * ring(t, SNAP + (.42 if sx < 0 else 0), 1.6, 1.8) + .05 * math.sin(9 * t) * (t < SNAP)), 0))

# --- 1: five letter blocks
UNI = "Schibsted" + "Groteskwght800"
blk = [("B", "Bangers", "#FFE14A", "#D1126B"), ("R", "PressStart2P", "#7C3AED", "#C8F31D"), ("A", "Pacifico", "#FF8A3D", "#1552C8"),
       ("N", "PlayfairDisplaywght800", "#F7B2D0", "#7a1230"), ("D", "Lobster", "#27B07A", "#fff3c4")]
for i, (ch, f, bgc, fgc) in enumerate(blk):
    x = -.27 + i * .315
    e = empty("blk", parent=None)
    box("cubeA", (.29, .135, .46), mat("bk" + bgc, bgc, .5), e, (0, -.0675, 0), bevel=.02)
    box("cubeB", (.29, .135, .46), CREAM, e, (0, .0675, 0), bevel=.02)
    text(ch, f, {"PressStart2P": .24, "Pacifico": .32}.get(f, .40), mat("c" + fgc, fgc, .5), e, (0, -.140, 0), (0, math.radians([-8, 6, -5, 7, -6][i]), 0), .02)
    text(ch, UNI, .40, MARK_B, e, (0, .140, 0), (math.pi, 0, 0), .02)
    t0 = BONK + .02 + .055 * i
    tilt0 = math.radians([-5, 4, -3, 5, -4][i])

    def bl(t, x=x, t0=t0):
        u = clamp((t - t0) / .46)
        return x, -.02, Z[1] + .235 + .62 * 4 * u * (1 - u) + .03 * abs(ring(t, t0 + .46, 5, 9))

    def br(t, t0=t0, tilt0=tilt0):
        u = ease(clamp((t - t0) / .46), "lin")
        return -(math.pi) * u, tilt0 * (1 - u) + .06 * ring(t, t0 + .46, 5, 8), 0
    bake(e, bl, br, lambda t, i=i: max(.0001, spring(t, ARRIVE[1] + .05 * i, 2.6, 8)))

# --- 2: seven paint cans
cans = ["#52C98F", "#F3EBDD", "#FF3D9A", "#B6F000", "#FF7A00", "#8B3DFF", "#00C2C7"]
RIS = .30
rs = empty("riser", (-.42, -.02, Z[2]))
box("riserb", (1.78, .36, RIS), CREAM, rs, (0, 0, RIS / 2), bevel=.02)
bake(rs, scale=lambda t: (1, 1, pop(2)(t)))
for i, c in enumerate(cans):
    x0 = -(-.33 + .25 * i)
    e = empty("can")
    m_ = mat("paint" + c, c, .35, coat=.6)
    lathe("canbody", [(.098, 0), (.104, .012), (.104, .25), (.098, .262)], METAL, e, n=32)
    lathe("label", [(.1055, .035), (.1055, .215)], m_, e, n=32)
    lathe("paint", [(.0, .262), (.088, .262), (.088, .27), (.06, .276), (.001, .278)], m_, e, n=32)
    if i < 2:
        hop = SWEEP + .62 + .12 * i
        sc_ = lambda t, i=i: 1.12 * max(.0001, spring(t, ARRIVE[2] + .04 * i, 2.6, 8))
        bake(e, lambda t, x0=x0, hop=hop: (x0, -.04, Z[2] + RIS + .16 * math.sin(math.pi * clamp((t - hop) / .24))),
             lambda t, hop=hop: (0, .10 * ring(t, hop + .24, 5, 8), 0), sc_)
        continue
    t0 = SWEEP + .10 + .26 * (i - 2) / 4 - .01
    vx, vy, vz = -(-.5 + 1.5 * random.random()), -(2.6 + 1.5 * random.random()), 2.6 + 1.2 * random.random()
    w = [random.uniform(-9, 9) for _ in range(3)]

    def cl(t, x0=x0, t0=t0, v=(vx, vy, vz)):
        s = max(0, t - t0)
        return x0 + v[0] * s, -.04 + v[1] * s, max(-3, Z[2] + RIS + v[2] * s - 5.2 * s * s)

    def cr(t, t0=t0, w=w):
        s = clamp(t - t0, 0, 2.2)
        return w[0] * s, w[1] * s, w[2] * s
    bake(e, cl, cr, lambda t, t0=t0, i=i: 1.12 * max(.0001, spring(t, ARRIVE[2] + .04 * i, 2.6, 8)) if t < t0 + 1.9 else .0001)

# --- 3: the logo at three sizes
for x, s, t0 in ((.76, .72, POPS[0]), (.17, .40, POPS[1]), (-.17, .20, POPS[2])):
    e = empty("plq", (x, -.02, Z[3]))
    c = empty("plqc", (0, 0, s / 2 + .01), e)
    box("plaque", (s, .09 * (.5 + s), s), CREAM, c, bevel=.05 * s + .01)
    brand_mark(c, s * .80, .03 * (.4 + s), (0, -.045 * (.5 + s) + .001, 0))
    bake(e, scale=lambda t, t0=t0: max(.0001, spring(t, t0, 3.0, 8)))

# --- 4: the price tag
tp = empty("tag", (-.36, -.04, Z[4] + 1.12))
box("tagb", (1.02, .035, .62), CARD, tp, (0, 0, -.60), bevel=.02)
box("tagb2", (.96, .014, .56), CREAM, tp, (0, .0175, -.60), bevel=.012)
text("DM FOR", "Bangers", .235, INK, tp, (.02, -.022, -.49), (0, -.03, 0), .008, .001)
text("PRICE", "Bangers", .28, mat("cred", "#D22B2B", .5), tp, (.02, -.022, -.71), (0, .02, 0), .008, .001)
text("25", UNI, .46, MARK_B, tp, (.15, .028, -.60), (0, 0, math.pi), .008, .001)
text("DT", UNI, .20, CLAY, tp, (-.24, .028, -.54), (0, 0, math.pi), .008, .001)
lathe("eyelet", [(.045, 0), (.045, .012), (.022, .012)], METAL, tp, (0, -.02, -.34), (math.pi / 2, 0, 0), 20)
lathe("string", [(.007, -.34), (.007, .0)], CREAM, tp, n=8)


def tag_rot(t):
    u = clamp((t - TAG) / .95)
    a = -3 * math.pi * (1 - (1 - u) ** 2.4)
    return 0, .03 * math.sin(2.4 * t) + .10 * ring(t, TAG, 1.8, 2.2), a + .10 * ring(t, TAG + .95, 2.0, 3) + .05 * math.sin(1.7 * t) * (t < TAG)


bake(tp, rot=tag_rot, scale=pop(4))

# --- 5: the phone
ph = empty("phone", (.34, .02, Z[5]))
box("body", (.60, .06, 1.10), CREAM, ph, (0, 0, .56), bevel=.05)
scr = box("screen", (.545, .01, 1.045), mat("screen", "#D9683A", .25, coat=.5, emit=.30), ph, (0, -.030, .56), bevel=.004)
vid = empty("video", (0, -.040, .70), ph)
shape("playc", [[(.17 * math.cos(a), .17 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 48, endpoint=False)]], .010, mat("playc", "#F6EFDF", .5, emit=.35), vid, bevel=.002)
shape("playt", [[(-.055, .088), (.095, 0), (-.055, -.088)]], .014, mat("playt", "#D9683A", .5, emit=.3), vid, (0, -.010, 0), bevel=.003)
# muted speaker badge
mu = empty("mute", (.19, -.045, 1.0), ph)
shape("mb", [[(.05 * math.cos(a), .05 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 28, endpoint=False)]], .010, mat("mutebg", "#E5484D", .5, emit=.5), mu, bevel=.001)
shape("spk", [[(-.028, .010), (-.014, .010), (.004, .026), (.004, -.026), (-.014, -.010), (-.028, -.010)]], .006, CREAM, mu, (0, -.007, 0), bevel=.0005)
for s_ in (-1, 1):
    box("x", (.028, .004, .005), CREAM, mu, (.022, -.008, 0), (0, s_ * math.pi / 4, 0), bevel=0)
bake(mu, scale=lambda t: 1 + .10 * max(0, math.sin(9 * t)))
YEL = mat("capyellow", "#FFD23F", .4, emit=.15)
for (body, w, z, m_, tm, t0) in (("People watch", 1.10, .36, YEL, INK, CAP[0]), ("on mute", .74, .15, CREAM, INK, CAP[1])):
    e = empty("cap", (0, -.11, z), ph)
    box("pill", (w, .06, .185), m_, e, bevel=.05)
    text(body, UNI, .145, tm, e, (0, -.034, 0), depth=.008, bevel=.001)
    bake(e, scale=lambda t, t0=t0: max(.0001, spring(t, t0 + .03, 2.8, 8)))
bake(ph, rot=lambda t: (0, .10 * ring(t, CAP[0], 3.5, 6), -.10 + .22 * ring(t, CAP[0], 2.4, 5)), scale=pop(5))

# --- 6: turntable, mismatched then matching packaging
tt = empty("table", (-.38, -.02, Z[6]))
lathe("disc", [(.60, 0), (.62, .015), (.62, .05), (.60, .065)], BLUE, tt, n=64)
SWAP = SPIN + .24


def pack(parent, matched):
    c1, c2, c3 = ("#F6EFDF", "#52C98F", "#F6EFDF") if matched else ("#FF3D9A", "#B6F000", "#FF7A00")
    A, B, C = mat("pk" + c1, c1, .5), mat("pk" + c2, c2, .5), mat("pk" + c3, c3, .5)
    bag = empty("bag", (-.26, .04, .065), parent)
    box("bagb", (.36, .20, .56), A, bag, (0, 0, .28), bevel=.012)
    for y in (-.06, .06):
        sh = shape("handle", [[(.09 * math.cos(a), .12 * math.sin(a)) for a in np.linspace(0, math.pi, 14)], [(.072 * math.cos(a), .102 * math.sin(a)) for a in np.linspace(0, math.pi, 14)][::-1]][:1], .012, A, bag, (0, y, .55), bevel=.001)
    cu = empty("cup", (.06, -.22, .065), parent)
    lathe("cupw", [(.085, 0), (.118, .30)], B, cu, n=40)
    lathe("lid", [(.126, .295), (.126, .32), (.110, .325), (.105, .36), (.0, .36)], C if matched else mat("lidp", "#8B3DFF", .4), cu, n=40)
    bx = empty("bx", (.36, .02, .065), parent)
    box("boxb", (.32, .24, .24), C if matched else mat("pkbox", "#FF7A00", .5), bx, (0, 0, .12), bevel=.012)
    if matched:
        brand_mark(bag, .27, .012, (0, -.099, .28))
        brand_mark(cu, .135, .012, (0, -.094, .165)).rotation_euler[0] = .10
        brand_mark(bx, .175, .012, (0, -.119, .122))
    else:
        text("brand", "Pacifico", .15, mat("cwht", "#ffffff", .5), bag, (0, -.104, .28), (0, -.15, 0), .008, .001)
        text("BRAND", "Bangers", .105, INK, cu, (0, -.112, .16), depth=.012, bevel=.001)
        text("BRAND", "PressStart2P", .054, mat("cblk", "#111111"), bx, (0, -.124, .13), depth=.008, bevel=.0005)


for matched in (False, True):
    e = empty("set", parent=tt)
    pack(e, matched)
    bake(e, scale=(lambda t: 1 if t < SWAP else .0001) if not matched else (lambda t: 1 if t >= SWAP else .0001))
bake(tt, rot=lambda t: (0, 0, -4 * math.pi * (1 - (1 - clamp((t - SPIN) / .95)) ** 2.6) + .04 * ring(t, SPIN + .95, 3, 6)), scale=pop(6))

# --- roof: the logo that keeps growing
lg = empty("logo", (.62, -.12, Z[7]))
lathe("post", [(.05, 0), (.05, .22)], METAL, lg, n=20)
lathe("base", [(.20, 0), (.20, .035), (.17, .05)], BLUE, lg, n=32)
ld = empty("disc", (0, 0, .20), lg)
shape("rim", [rounded(.94, .215)], .10, CREAM, ld, (0, 0, .47), bevel=.014)
brand_mark(ld, .86, .035, (0, -.049, .47))


def grow(t):
    s = 1 + .55 * spring(t, GROW[0], 3.2, 8) + .85 * spring(t, GROW[1], 3.2, 8) + 1.25 * spring(t, GROW[2], 3.0, 7)
    if t > GROW[2] + .2:
        s += .035 * math.sin(26 * t)
    if t > DEFLATE:
        s = s + (1 - s) * min(1.35, spring(t, DEFLATE, 2.6, 7))
    return max(.6, s)


bake(ld, lambda t: (0, 0, .20), lambda t: (0, .05 * math.sin(30 * t) * (GROW[2] < t < DEFLATE) + .10 * ring(t, DEFLATE, 3, 4), 0), grow)
bake(lg, lambda t: (.62 + .10 * (grow(t) - 1), -.12, Z[7]))

# --- the Snaker sign
DARK = mat("snkboard", "#101216", .35, coat=.5)
MINT = mat("mint", "#F4F5EF", .4, emit=.55)
sn = empty("snk")
box("board", (7.0, .30, 1.95), DARK, sn, bevel=.08)
box("bframe", (7.2, .22, 2.15), mat("snkframe", "#52C98F", .35, coat=.4), sn, (0, .06, 0), bevel=.08)
shape("snkmark", [[(x * 2.05, z * 2.05) for x, z in lp] for lp in SNK], .08, mat("snkgreen", "#52C98F", .4, emit=.7), sn, (-2.42, -.19, 0), bevel=.01)
text("Snaker", UNI, 1.55, MINT, sn, (.72, -.19, .06), depth=.08, bevel=.01, space=.95)
for sx in (-1, 1):
    lathe("rod", [(.035, 0), (.035, 14)], METAL, sn, (sx * 2.6, 0, 1.0), n=10)
SIGNZ = 16.55


def snz(t):
    if t < SIGN:
        return 34.0
    z = 34 - (34 - SIGNZ) * min(1.06, spring(t, SIGN, 1.5, 8.5) if t < SIGN + 2 else 1)
    return z + ease((t - 26.35) / .35, "in") * 14


bake(sn, lambda t: (.0, -.6, snz(t)), lambda t: (.05 * ring(t, SIGN + .2, 1.3, 2.2), .018 * ring(t, SIGN + .2, .9, 1.6), 0), lambda t: 1.17)

# --- CTA letters
LX = {c: snake.CTA_X0 + x for c, x in {"N": -1.16, "A": .10, "K": 1.36, "E": 2.50}.items()}
for (ch, x), t0 in zip(LX.items(), LETTERS):
    e = empty("let", (x, snake.CTA_Y, 0))
    s_ = empty("let2", (0, 0, 0), e)
    text(ch, UNI, 2.72, CREAM, s_, (0, 0, .985), depth=.42, bevel=.03)

    def ll(t, x=x, t0=t0):
        u = clamp((t - t0 + .34) / .34)
        hop = sum(.22 * math.sin(math.pi * (t - a) / .30) for a in (28.55 + (x - snake.CTA_X0 + 2.4) * .06, 29.35 + (x - snake.CTA_X0 + 2.4) * .06) if a < t < a + .30)
        return x, snake.CTA_Y, (7 * (1 - u * u) if t < t0 else 0) + hop + (60 if t < t0 - .34 else 0)
    bake(e, ll, lambda t, t0=t0: (0, .05 * ring(t, t0, 4, 7), 0),
         lambda t, t0=t0: (1 + .10 * ring(t, t0, 4.5, 8), 1, 1 - .16 * ring(t, t0, 4.5, 8)))

# ================================================================ SNAKE
F, mi, nv = snake.topology()
me = bpy.data.meshes.new("snake")
me.from_pydata(np.vstack(snake.verts(0)).tolist(), [], F)
GREEN = "#26B05C"
for m_ in (mat("skin", GREEN, .34, coat=.45, image="skin.png"), mat("head", GREEN, .34, coat=.45), mat("eye", "#060708", .06, coat=1.0),
           mat("shine", "#ffffff", .3, emit=1.2), mat("lid", "#1E9A4F", .38, coat=.3), mat("mouth", "#0b3b25", .5),
           mat("tongue", "#F2547D", .45), mat("blush", "#F08A7A", .7)):
    me.materials.append(m_)
me.polygons.foreach_set("material_index", mi)
me.polygons.foreach_set("use_smooth", [True] * len(F))
n_ = snake.NB + snake.NN
uvl = me.uv_layers.new(name="uv")
uvs = []
body_faces = (n_ - 1) * snake.M
for p in me.polygons:
    vs = list(p.vertices)
    if p.index < body_faces:
        i, j = divmod(p.index, snake.M)
        uvs += [i / (n_ - 1), j / snake.M, i / (n_ - 1), (j + 1) / snake.M, (i + 1) / (n_ - 1), (j + 1) / snake.M, (i + 1) / (n_ - 1), j / snake.M]
    else:
        uvs += [0, .30] * len(vs)
uvl.data.foreach_set("uv", uvs)
sk = link(bpy.data.objects.new("snake", me))
mc = sk.modifiers.new("cache", "MESH_CACHE")
mc.cache_format, mc.filepath, mc.frame_start = "PC2", cache, 0
mc.forward_axis, mc.up_axis = "POS_Y", "POS_Z"

# ================================================================ LIGHT, SKY, CAMERA
w = bpy.data.worlds.new("sky")
scene.world = w
w.use_nodes = True
nt = w.node_tree
bg = nt.nodes["Background"]
tc = nt.nodes.new("ShaderNodeTexCoord")
sep = nt.nodes.new("ShaderNodeSeparateXYZ")
rp = nt.nodes.new("ShaderNodeValToRGB")
mr = nt.nodes.new("ShaderNodeMapRange")
mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = -.05, .55
nt.links.new(tc.outputs["Generated"], sep.inputs[0])
nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
nt.links.new(mr.outputs["Result"], rp.inputs[0])
nt.links.new(rp.outputs[0], bg.inputs[0])
rp.color_ramp.interpolation = "B_SPLINE"
e = rp.color_ramp.elements
e[0].position, e[0].color = 0.0, rgb("#F0A36B")
e[1].position, e[1].color = 1.0, rgb("#132C4C")
for pos, c in ((.10, "#E08C6E"), (.26, "#7E6C8C"), (.50, "#2D4F78")):
    x = e.new(pos); x.color = rgb(c)
bg.inputs[1].default_value = .85

sun = bpy.data.lights.new("sun", "SUN")
sun.energy, sun.angle, sun.color = 4.4, math.radians(4), (1, .83, .64)
link(bpy.data.objects.new("sun", sun), rot=(math.radians(52), math.radians(4), math.radians(-38)))
rig = empty("lightrig")
fill = bpy.data.lights.new("fill", "AREA")
fill.energy, fill.size, fill.color = 130, 4, (.75, .86, 1)
fo = link(bpy.data.objects.new("fill", fill), rig, (3.4, -5.0, 2.2))
fo.rotation_euler = (Vector((0, 0, .4)) - Vector(fo.location)).to_track_quat("-Z", "Y").to_euler()
rim = bpy.data.lights.new("rim", "AREA")
rim.energy, rim.size, rim.color = 170, 1.6, (1, .62, .36)
ro = link(bpy.data.objects.new("rim", rim), rig, (2.9, 1.4, 2.4))
ro.rotation_euler = (Vector((0, -.4, .4)) - Vector(ro.location)).to_track_quat("-Z", "Y").to_euler()

bake(ro, lambda t: (2.9, 1.4, 2.4 if t < 26.7 else 60))

cam = bpy.data.cameras.new("cam")
cam.sensor_fit, cam.sensor_height, cam.lens = "VERTICAL", 36, 60
co = link(bpy.data.objects.new("cam", cam))
scene.camera = co


def st_cam(k, dist, dx=0.0, dz=0.0):
    c = Z[k] + 1.02 + dz
    return (dx * D[k] * .9, -dist, c + .35), (dx * D[k], 0, c)


_c = [(0, (-.26, -8.5, 1.70), (.0, 0, 1.60)), (SNAP, (-.20, -8.4, 1.68), (.0, 0, 1.58)), (HIT, (-.08, -8.4, 1.50), (.0, 0, 1.46)),
      (3.0, (.05, -8.1, 1.42), (-.02, 0, 1.46)), (3.85, (.05, -8.0, 1.46), (-.02, 0, 1.50))]
for (k, a, b) in ((1, 4.62, 5.98), (2, 6.76, 8.36), (3, 9.08, 10.55), (4, 11.28, 12.98), (5, 13.68, 15.2), (6, 15.96, 17.55)):
    p, q = st_cam(k, 7.75, .02)
    _c.append((a, p, q))
    p, q = st_cam(k, 7.05 if k != 3 else 6.6, .06 if k != 3 else -.06)
    _c.append((b, p, q))
_c += [(18.35, (0, -7.6, Z[7] + 1.35), (0, 0, Z[7] + 1.02)), (GROW[0], (.02, -7.3, Z[7] + 1.33), (0, 0, Z[7] + 1.02)),
       (GROW[2] + .15, (.10, -10.9, Z[7] + 1.95), (.10, 0, Z[7] + 1.95), "out"), (DEFLATE, (.10, -11.1, Z[7] + 1.95), (.10, 0, Z[7] + 1.95)),
       (DEFLATE + .55, (-.12, -7.2, Z[7] + 1.30), (-.12, 0, Z[7] + 1.05)), (22.80, (-.14, -6.9, Z[7] + 1.28), (-.14, 0, Z[7] + 1.03)),
       (23.75, (1.0, -33.8, 6.8), (0, 0, 9.75)), (26.30, (-.6, -33.0, 7.0), (0, 0, 9.8)),
       (27.02, (snake.CTA_X0, -25.4, 1.62), (snake.CTA_X0, 0, 1.72)), (30.6, (snake.CTA_X0 + .3, -24.4, 1.50), (snake.CTA_X0, 0, 1.70))]
cl, ct = track([(k[0], k[1], k[3] if len(k) > 3 else "io") for k in _c]), track([(k[0], k[2], k[3] if len(k) > 3 else "io") for k in _c])


def shake(t):
    s = 0
    for a, amp in ((HIT + .42, .05), (BONK, .03), (S_LAND, .10), *[(x, .05) for x in LETTERS]):
        s += amp * ring(t, a, 11, 9)
    return s


def cam_rot(t, last=[None]):
    d = Vector(ct(t)) - Vector(cl(t))
    e_ = d.to_track_quat("-Z", "Y").to_euler("XYZ", last[0]) if last[0] else d.to_track_quat("-Z", "Y").to_euler()
    last[0] = e_
    return tuple(e_)


bake(co, lambda t: (cl(t)[0] + .3 * shake(t), cl(t)[1], cl(t)[2] + shake(t)), cam_rot)
bake(rig, lambda t: (0, 0, cl(t)[2] - .9 if t < 23 else Z[7] - .5) if t < 26.7 else (snake.CTA_X0, snake.CTA_Y - .5, 1.0))
cam.dof.use_dof = False                   # depth blur is added in compose.py; it only adds noise here
cam.dof.aperture_fstop = .55
fo_e = empty("focus")
foc = track([(0, -.9), (3.8, -1.0), (4.6, -.35), (26.4, -.35), (27.0, snake.CTA_Y), (31, snake.CTA_Y)])
bake(fo_e, lambda t: (0, foc(t), ct(t)[2]))
cam.dof.focus_object = fo_e

# ================================================================ RENDER SETTINGS
r = scene.render
r.engine = "CYCLES"
r.fps, r.resolution_x, r.resolution_y = FPS, 1080, 1920
scene.frame_start, scene.frame_end = 0, NFRAMES - 1
c = scene.cycles
c.device, c.use_denoising, c.denoiser = "CPU", True, "OPENIMAGEDENOISE"
c.samples, c.use_adaptive_sampling = 6, False
c.denoising_quality, c.denoising_prefilter = "BALANCED", "FAST"
c.use_light_tree = False
c.use_fast_gi, c.fast_gi_method = True, "REPLACE"        # ambient bounce approximation: about twice as fast
c.ao_bounces = c.ao_bounces_render = 1
w.light_settings.distance = 2.0
c.max_bounces, c.diffuse_bounces, c.glossy_bounces = 4, 2, 2
c.caustics_reflective = c.caustics_refractive = False
r.use_motion_blur, r.motion_blur_shutter = True, .45
r.use_persistent_data = True
r.image_settings.file_format = "JPEG"
r.image_settings.quality = 96
scene.view_settings.view_transform = "AgX"
for look in ("AgX - Medium High Contrast", "Medium High Contrast"):
    try:
        scene.view_settings.look = look
        break
    except TypeError:
        pass
scene.view_settings.exposure = .38
bpy.ops.wm.save_as_mainfile(filepath=out_blend, compress=True)
print("saved", out_blend, len(bpy.data.objects), "objects")
