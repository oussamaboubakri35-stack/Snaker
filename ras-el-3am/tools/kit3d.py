"""Shared Blender pieces: materials, lights, fog, text and the Snaker logo in 3D (built from the numbers in the logo SVG)."""
import math
import os

import bpy
import numpy as np
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
FONT = os.path.join(ROOT, "snaker-reel", "assets", "fonts", "Anton.ttf")
NEON, DEEP, INK, BONE, RED = "#2BFF9C", "#00B85C", "#0A0A0A", "#ECEEE8", "#FF4545"


def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c]


def new_scene(w, h, pct=100, samples=32, exposure=0.0, look="brand"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    r, c = s.render, s.cycles
    r.engine, r.resolution_x, r.resolution_y, r.resolution_percentage = "CYCLES", w, h, pct
    c.samples, c.use_denoising, c.use_adaptive_sampling, c.use_light_tree = samples, True, False, False
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.volume_bounces = 6, 1, 3, 6, 0
    c.sample_clamp_indirect = 4
    r.use_persistent_data = True
    r.image_settings.file_format, r.image_settings.quality = "JPEG", 96
    if look == "brand":                                                      # keeps the neon green true, AgX washes it out
        s.view_settings.view_transform = "Khronos PBR Neutral"
    else:
        s.view_settings.look = look
    s.view_settings.exposure = exposure
    w_ = bpy.data.worlds.new("w")
    s.world, w_.use_nodes = w_, True
    return s


def world(color, strength=1.0):
    b = bpy.context.scene.world.node_tree.nodes["Background"]
    b.inputs[0].default_value, b.inputs[1].default_value = (*lin(color), 1), strength


def mat(name, color=BONE, rough=.5, emit=0.0, metal=0.0, coat=0.0, glass=0.0, vcol=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*lin(color), 1)
    b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = rough, metal
    b.inputs["Coat Weight"].default_value, b.inputs["Transmission Weight"].default_value = coat, glass
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (*lin(color), 1), emit
    if vcol:
        a = nt.nodes.new("ShaderNodeVertexColor")
        a.layer_name = "col"
        nt.links.new(a.outputs[0], b.inputs["Base Color"])
        nt.links.new(a.outputs[0], b.inputs["Emission Color"])
    return m


def link(o, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), parent=None):
    bpy.context.scene.collection.objects.link(o)
    o.location, o.rotation_euler, o.scale, o.parent = loc, rot, scale, parent
    return o


def empty(loc=(0, 0, 0), parent=None):
    return link(bpy.data.objects.new("e", None), loc, parent=parent)


def mesh(name, V, F, m, smooth=False, colors=None, **k):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(map(int, f)) for f in F])
    if colors is not None:
        a = me.color_attributes.new("col", "FLOAT_COLOR", "POINT")
        a.data.foreach_set("color", np.c_[colors, np.ones(len(colors))].astype(np.float32).ravel())
    me.materials.append(m)
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.update()
    return link(bpy.data.objects.new(name, me), **k)


def box(size, m, bevel=.03, **k):
    x, y, z = (s / 2 for s in size)
    V = [(a, b, c) for a in (-x, x) for b in (-y, y) for c in (-z, z)]
    o = mesh("box", V, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, **k)
    if bevel:
        b = o.modifiers.new("b", "BEVEL")
        b.width, b.segments = bevel, 3
    return o


def lathe(prof, m, n=64, **k):
    V = [(r * math.cos(a), r * math.sin(a), z) for r, z in prof for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(prof) - 1) for j in range(n)]
    return mesh("lathe", V, F, m, True, **k)


def text(body, size, m, depth=.2, bevel=.012, align="CENTER", space=1.0, **k):
    c = bpy.data.curves.new("t", "FONT")
    c.body, c.font, c.size, c.align_x = body, bpy.data.fonts.load(FONT, check_existing=True), size, align
    c.extrude, c.bevel_depth, c.resolution_u, c.space_character = depth / 2, bevel, 8, space
    c.materials.append(m)
    k.setdefault("rot", (math.pi / 2, 0, 0))
    return link(bpy.data.objects.new("t", c), **k)


def aim(o, target):
    o.rotation_euler = (Vector(target) - o.location).to_track_quat("-Z", "Y").to_euler()


def light(kind, loc, target, energy, color="#FFFFFF", size=1.0, angle=60, blend=.5):
    d = bpy.data.lights.new("l", kind)
    d.energy, d.color = energy, lin(color)
    if kind == "SPOT":
        d.spot_size, d.spot_blend, d.shadow_soft_size = math.radians(angle), blend, size
    elif kind == "AREA":
        d.size = size
    else:
        d.shadow_soft_size = size
    o = link(bpy.data.objects.new("l", d), loc)
    aim(o, target)
    return o


def wet(name, color="#0A100D", rough=.12, scale=1.6, bump=.10):
    """Wet floor: reflections that ripple. Returns the material and the input to animate (set it to the time)."""
    m = mat(name, color, rough, coat=.6)
    nt = m.node_tree
    n, b, c = nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeBump"), nt.nodes.new("ShaderNodeTexCoord")
    n.noise_dimensions = "4D"
    n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = scale, 2
    b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = bump, .25
    p = nt.nodes["Principled BSDF"]
    nt.links.new(c.outputs["Object"], n.inputs["Vector"]); nt.links.new(n.outputs[0], b.inputs["Height"])
    nt.links.new(b.outputs[0], p.inputs["Normal"]); nt.links.new(b.outputs[0], p.inputs["Coat Normal"])
    return m, n.inputs["W"]


def strip(energy, color="#FFFFFF", w=.5, h=7.0):
    """A long lamp that passes over glossy things: the highlight travels along them. Move it with sweep()."""
    o = light("AREA", (0, -6, 5), (0, 0, 2), energy, color, w)
    o.data.shape, o.data.size, o.data.size_y = "RECTANGLE", w, h
    o.visible_camera = False
    return o


def sweep(o, x, y, z, target):
    o.location = (x, y, z)
    aim(o, target)


def hidden(o, volume=False):
    """The lamp itself is not seen, in the picture or in a reflection. volume=False: it does not light the fog either."""
    o.visible_camera = o.visible_glossy = False
    o.visible_volume_scatter = volume
    return o


def frames(argv, draw, fps):
    """OUT_DIR PCT SAMPLES then t1.5,t3 (single moments) or FIRST LAST STEP. Existing frames are kept, so several runs can share the work."""
    out, a = argv[1], argv[4]
    os.makedirs(out, exist_ok=True)
    if a.startswith("t"):
        for q in a.split(","):
            draw(float(q[1:]))
            render(os.path.join(out, q + ".jpg"))
        return
    if a.startswith("@"):                                                       # @list.txt:worker:workers
        f, k, n = a[1:].split(":")
        todo = [int(x) for x in open(f).read().split()][int(k)::int(n)]
    else:
        todo = range(int(a), int(argv[5]), int(argv[6]))
    for i in todo:
        p = os.path.join(out, f"{i:04d}.jpg")
        if not os.path.exists(p):
            draw(i / fps)
            render(p)


def ramp(t, a, b):
    k = min(1, max(0, (t - a) / (b - a)))
    return k * k * (3 - 2 * k)


def key_at(t, keys):
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if t <= b:
            k = ramp(t, a, b)
            return [p + (q - p) * k for p, q in zip(x, y)]
    return keys[-1][1]


def quick(threads):
    """Settings for long films."""
    s = bpy.context.scene
    c = s.cycles
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces = 2, 0, 2, 0
    c.denoising_prefilter, c.denoising_quality = "FAST", "BALANCED"                  # a third less time, same picture
    s.render.threads_mode, s.render.threads, s.render.image_settings.quality = "FIXED", threads, 93


def camera(loc, target, lens=35, dof=None, fstop=2.0):
    c = bpy.data.cameras.new("c")
    c.lens, c.sensor_fit = lens, "HORIZONTAL"
    o = link(bpy.data.objects.new("c", c), loc)
    aim(o, target)
    if dof:
        c.dof.use_dof, c.dof.focus_distance, c.dof.aperture_fstop = True, dof, fstop
    bpy.context.scene.camera = o
    return o


def fog(size, loc, density, aniso=.5, color="#FFFFFF"):
    m = bpy.data.materials.new("fog")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    o, v = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeVolumeScatter")
    v.inputs["Density"].default_value, v.inputs["Anisotropy"].default_value, v.inputs["Color"].default_value = density, aniso, (*lin(color), 1)
    nt.links.new(v.outputs[0], o.inputs["Volume"])
    m.cycles.volume_sampling = "EQUIANGULAR"
    return box(size, m, 0, loc=loc), v


def only(lamp, lit, blockers=None):
    """Light linking: the lamp reaches only `lit`, and only `blockers` cast shadows in it (roots bring their children)."""
    for attr, roots in (("receiver_collection", lit), ("blocker_collection", blockers)):
        if roots is None:
            continue
        c = bpy.data.collections.new(attr)
        for r in roots:
            for o in [r, *r.children_recursive]:
                if o.type != "EMPTY" and o.name not in c.objects:
                    c.objects.link(o)
        setattr(lamp.light_linking, attr, c)


def ghosted(root):
    """Seen by lamps only: it casts shadows but never appears."""
    for o in [root, *root.children_recursive]:
        o.visible_camera = o.visible_glossy = o.visible_diffuse = o.visible_transmission = False
    return root


def pipe(P, r, m, n=14, **k):
    """Tube along a path drawn in the x-z plane."""
    P = np.array(P, float); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]
    N = np.c_[-d[:, 2], np.zeros(len(P)), d[:, 0]]; a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    V = np.concatenate([p + r * (np.outer(np.cos(a), q) + np.outer(np.sin(a), (0, 1, 0))) for p, q in zip(P, N)])
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(P) - 1) for j in range(n)]
    return mesh("pipe", V, F + [tuple(range(n)), tuple(range(len(V) - n, len(V)))], m, True, **k)


def back(t, a, d):
    k = min(1, max(0, (t - a) / d)) - 1
    return 1 + 2.70158 * k ** 3 + 1.70158 * k ** 2


def joined(objs, parent=None):
    """Join meshes into one object (fewer objects render faster). They must share the same parent space."""
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.object
    if parent:
        o.parent = parent
    return o


def ball(r, m, loc=(0, 0, 0), scale=(1, 1, 1), parent=None, seg=28):
    a = np.linspace(-math.pi / 2, math.pi / 2, seg // 2)
    return lathe([(max(1e-4, r * math.cos(t)), r * math.sin(t)) for t in a], m, seg, loc=loc, scale=scale, parent=parent)


def capsule(r0, r1, h, m, loc=(0, 0, 0), scale=(1, 1, 1), parent=None, n=18):
    """Rounded limb hanging down from loc: radius r0 at the top, r1 at the bottom."""
    a = np.linspace(0, math.pi / 2, 7)
    prof = [(max(1e-4, r1 * math.sin(t)), -h - r1 * math.cos(t)) for t in a] + [(max(1e-4, r0 * math.cos(t)), r0 * math.sin(t)) for t in a]
    return lathe(prof, m, n, loc=loc, scale=scale, parent=parent)


class Person:
    """Toy figure, 1.75 tall, walking towards -y of its own root (turn the root to choose the direction)."""

    def __init__(self, coat, legs="#1A1F24", skin="#C98F68", hair="#17110D", kind="", size=1.0, shiny=.35):
        R = self.root = empty()
        R.scale = (size,) * 3
        C, L, K, H = mat("coat", coat, shiny, coat=.35), mat("legs", legs, .5), mat("skin", skin, .45, coat=.2), mat("hair", hair, .5, coat=.2)
        self.body = empty((0, 0, 0), R)
        long = "coat" in kind or "skirt" in kind
        z0 = .42 if "skirt" in kind else .62 if long else .82
        w = .27 if "skirt" in kind else .235 if long else .20
        prof = [(.001, z0), (w * .96, z0), (w, z0 + .03), (.185, 1.06), (.195, 1.24), (.17, 1.36), (.10, 1.43), (.06, 1.455), (.001, 1.46)]
        lathe(prof, C, 28, scale=(1, .72, 1), parent=self.body)
        capsule(.052, .052, .08, K, (0, 0, 1.50), parent=self.body)
        ball(.128, K, (0, 0, 1.635), (.93, 1.0, 1.12), self.body)
        ball(.018, K, (0, -.128, 1.625), (1, 1.2, 1), self.body, 12)
        B, W = mat("btn", "#0B0C0E", .2, coat=1), mat("collar", BONE, .5)
        for d in (-1, 1):
            ball(.0155, B, (d * .046, -.117, 1.655), (1, .7, 1.25), self.body, 10); ball(.028, K, (d * .121, 0, 1.63), (.5, 1, 1.2), self.body, 10)
        for z, y in ((1.27, -.136), (1.15, -.137), (1.03, -.140)):
            ball(.013, B, (0, y, z), (1, .6, 1), self.body, 8)
        lathe([(.105, 1.405), (.112, 1.43), (.075, 1.475), (.062, 1.47)], W if "scarf" not in kind else C, 20, scale=(1, .8, 1), parent=self.body)
        if "scarf" in kind:
            ball(.150, C, (0, .018, 1.65), (.98, 1.0, 1.10), self.body); lathe([(.15, 1.30), (.175, 1.36), (.12, 1.50), (.10, 1.56)], C, 24, scale=(1, .85, 1), parent=self.body)
        elif "hat" in kind:
            lathe([(.001, 0), (.225, 0), (.225, .018), (.135, .03), (.125, .13), (.09, .15), (.001, .145)], H, 28, loc=(0, 0, 1.70), parent=self.body)
        elif "chechia" in kind:
            lathe([(.001, 0), (.128, 0), (.118, .10), (.10, .115), (.001, .118)], mat("chechia", "#B3202A", .7), 24, loc=(0, 0, 1.69), parent=self.body)
        else:
            ball(.137, H, (0, .022, 1.665), (.95, .98, 1.02), self.body)
            if "bun" in kind:
                ball(.062, H, (0, .06, 1.82), parent=self.body, seg=16)
            if "long" in kind:
                capsule(.12, .09, .20, H, (0, .055, 1.60), (1, .6, 1), self.body)
        if "pack" in kind:
            box((.27, .15, .38), mat("pack", "#E08A2E", .5), .06, loc=(0, .20, 1.17), parent=self.body)
        self.hips, self.knees, self.arms, self.elbows = [], [], [], []
        for d in (-1, 1):
            h = empty((d * .085, 0, .86), R); capsule(.085, .068, .36, L, parent=h)
            k = empty((0, 0, -.40), h); capsule(.066, .048, .34, L, parent=k)
            box((.105, .25, .085), mat("shoe", "#0E0E10", .3, coat=.6), .035, loc=(0, -.05, -.405), parent=k)
            a = empty((d * .205, 0, 1.345), self.body); capsule(.058, .05, .23, C, parent=a)
            e = empty((0, 0, -.26), a); capsule(.048, .042, .19, C, parent=e); ball(.046, K, (0, 0, -.25), parent=e, seg=14)
            self.hips.append(h); self.knees.append(k); self.arms.append(a); self.elbows.append(e)
        if "bag" in kind:
            b = empty((0, 0, -.27), self.elbows[1]); box((.09, .30, .28), mat("bag", NEON, .4, coat=.6), .015, loc=(0, 0, -.30), parent=b)
            for y in (-.07, .07):
                box((.012, .012, .18), mat("cord", BONE, .6), 0, loc=(0, y, -.09), parent=b)
        self.phone = "phone" in kind
        if self.phone:
            self.screen = box((.075, .012, .15), mat("screen", "#BFE0FF", .3, 5), .008, loc=(0, -.05, -.27), rot=(.5, 0, 0), parent=self.elbows[0])

    def pose(self, x, y, turn, phase=0.0, walk=1.0, wave=0.0, look=0.0):
        """phase in radians; walk 1 = walking, 0 = standing; wave 0 to 1 raises the left arm."""
        R = self.root
        R.location = (x, y, .035 * abs(math.sin(phase)) * walk * R.scale[0])
        R.rotation_euler[2] = turn
        self.body.rotation_euler[0] = -.05 * walk
        for i, p in enumerate((phase, phase + math.pi)):
            self.hips[i].rotation_euler[0] = -(.50 * math.sin(p) + .04) * walk
            self.knees[i].rotation_euler[0] = (.10 + .95 * max(0, math.cos(p)) ** 1.6) * walk
            self.arms[i].rotation_euler[0] = .48 * math.sin(p) * walk
            self.arms[i].rotation_euler[1] = (-1, 1)[i] * -.10
            self.elbows[i].rotation_euler[0] = -.12 - .32 * walk
        if self.phone and not wave:
            self.arms[0].rotation_euler[0], self.elbows[0].rotation_euler[0] = -.55, -1.25
        if wave:
            self.arms[0].rotation_euler[0] = -2.75 * wave
            self.elbows[0].rotation_euler[0] = -.3

    def hide(self, off=True):
        if off:
            self.root.location = (0, 500, 0)


# ------------------------------------------------------------------ the logo, in the units of its SVG (x right, y down)
def _bez(p, n=60):
    t = np.linspace(0, 1, n)[:, None]
    a, b, c, d = map(np.array, p)
    return (1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t ** 2 * c + t ** 3 * d


BODY = np.vstack([_bez(((150, 40), (60, 30), (50, 95), (100, 100))), _bez(((100, 100), (150, 105), (145, 170), (50, 160)))[1:]]).astype(float)


def _tube(P, r, n=28):
    """Tube along the 2D line P with radius r (one value or one per point), rounded at both ends."""
    P = np.asarray(P, float)
    r = np.broadcast_to(np.asarray(r, float), len(P)).copy()
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    for end, s in ((0, -1), (-1, 1)):                                       # round caps
        a = np.linspace(.12, math.pi / 2 - .02, 8)
        cap = P[end] + s * T[end] * r[end] * np.sin(a)[:, None]
        rc = r[end] * np.cos(a)
        if end == 0:
            P, r, T = np.vstack([cap[::-1], P]), np.r_[rc[::-1], r], np.vstack([np.repeat(T[:1], 8, 0), T])
        else:
            P, r, T = np.vstack([P, cap]), np.r_[r, rc], np.vstack([T, np.repeat(T[-1:], 8, 0)])
    N = np.c_[-T[:, 1], T[:, 0]]
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    V = np.concatenate([np.c_[p + nn * np.cos(a)[:, None] * q, np.sin(a) * q] for p, nn, q in zip(P, N, r)])
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(P) - 1) for j in range(n)]
    return V, F


def _head(n=28):
    top, bot = _bez(((134, 32), (150, 27), (170, 31), (179, 40)), 40), _bez(((134, 48), (150, 53), (170, 49), (179, 40)), 40)
    x = np.linspace(134.01, 178.9, 40)
    yt, yb = np.interp(x, top[:, 0], top[:, 1]), np.interp(x, bot[:, 0], bot[:, 1])
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    h, c = (yb - yt) / 2, (yb + yt) / 2
    V = np.concatenate([np.c_[np.full(n, X), C + H * np.cos(a), H * .86 * np.sin(a)] for X, C, H in zip(x, c, h)])
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(39) for j in range(n)]
    return V, F + [tuple(range(n))]


def snaker(height, body, white, ink, parent=None, loc=(0, 0, 0)):
    """The mark standing on z = 0 at `loc`, `height` units tall. Returns its empty."""
    k = height / 145.0                                                       # the drawing runs from y = 27 to y = 169
    e = empty(loc, parent)
    to = lambda V: np.c_[(V[:, 0] - 118) * k, V[:, 2] * k, (169 - V[:, 1]) * k]
    A, B = np.array(lin(NEON)), np.array(lin(DEEP))

    def add(V, F):
        t = np.clip(((V[:, 0] - 50) * 130 + (V[:, 1] - 30) * 140) / (130 ** 2 + 140 ** 2), 0, 1)[:, None]
        return mesh("snk", to(V), F, body, True, A + (B - A) * t, parent=e)

    add(*_tube(BODY, 8))
    add(*_head())
    for line in (((179, 40), (188, 40), (194, 35.5)), ((188, 40), (194, 44.5))):
        q = np.array(line, float)
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
        s = np.linspace(0, d[-1], 24)
        add(*_tube(np.c_[np.interp(s, d, q[:, 0]), np.interp(s, d, q[:, 1])], 1.25, 12))
    for x, y, w, m, z in ((100, 100, 12, white, 8.3), (161.25, 37.25, 5.5, ink, 9.2)):
        box((w * k, 1.6 * k, w * k), m, .1 * k, loc=((x - 118) * k, -z * k, (169 - y) * k), rot=(0, math.pi / 4, 0), parent=e)
    return e


def render(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
