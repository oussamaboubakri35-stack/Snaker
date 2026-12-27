#!/usr/bin/env python3
"""The NEXT EDGE badge in 3D, built from assets/logo_vector.json: the letters come out of a black plate one after the other, on wet stone, at night.

usage: logo3d.py OUT_DIR SIZE% SAMPLES FIRST STEP [LAST]        1080 x 1920, 30 frames a second. Frames that exist are kept. Needs: pip install bpy
"""
import json
import math
import os
import sys

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE + "/../../ras-el-3am/tools")
from kit3d import aim, box, light, lin, link, mat, mesh, new_scene, world  # noqa: E402

out, pct, samples, first, step = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
last = int(sys.argv[6]) if len(sys.argv) > 6 else 140
BEAT, FPS = 60 / 129.2, 30
s = new_scene(1080, 1920, pct, samples, look="AgX - Medium High Contrast")
s.render.threads_mode, s.render.threads = "FIXED", int(os.environ.get("THREADS", "4"))
s.render.use_motion_blur, s.render.motion_blur_shutter = True, .5
s.cycles.sample_clamp_indirect = 3
world("#05080F", .5)

P = json.load(open(HERE + "/../assets/logo_vector.json"))["polygons"]
K = 2.0 / 868.24; pt = lambda p: ((p[0] - 434.12) * K, (1495.5 - p[1]) * K)                       # the badge is 2 wide and stands on the floor
ink, bone = mat("ink", "#0B0B0C", .32, coat=.6), mat("bone", "#EDEBE4", .28, coat=.5)


def shape(rings, depth, bevel=.007):
    c = bpy.data.curves.new("s", "CURVE"); c.dimensions, c.fill_mode, c.extrude, c.bevel_depth, c.bevel_resolution = "2D", "BOTH", depth / 2, bevel, 3; c.offset = -bevel                       # the bevel goes inwards: the letters keep their exact outline
    for r in rings:
        q = [pt(p) for p in r]; q = [p for p, n in zip(q, q[1:] + q[:1]) if math.dist(p, n) > 1e-4]
        sp = c.splines.new("POLY"); sp.points.add(len(q) - 1); sp.use_cyclic_u = True
        for a, p in zip(sp.points, q):
            a.co = (*p, 0, 1)
    c.materials.append(bone.copy()); return link(bpy.data.objects.new("s", c), rot=(math.pi / 2, 0, 0))


pts = [p["pts"] for p in P]; holes = {24: 39}
inside = lambda a, b: min(p[0] for p in a) > min(p[0] for p in b) and max(p[0] for p in a) < max(p[0] for p in b) and min(p[1] for p in a) > min(p[1] for p in b) and max(p[1] for p in a) < max(p[1] for p in b)
D, HIDE, SHOW = .16, .10, -.115                                                                      # thickness; y when hidden in the plate, and when out
plate = box((2.0, .22, 3.444), ink, .012, loc=(0, .11, 1.722))
frame = shape([pts[0], pts[1], pts[2], pts[3]], D * .7, .005)
part = lambda i: shape([pts[i]] + [pts[j] for j in range(39, 44) if inside(pts[j], pts[i])], D, .007 if i > 30 else .003)
T = {}                                                                                              # when each piece comes out, in beats
T[id(frame)] = (frame, .15, 1.3)
for k, i in enumerate((38, 37, 36, 35)):
    o = part(i); T[id(o)] = (o, .75 + k * .5, 1.0)                                                      # N E X T
for k, i in enumerate((34, 33, 32, 31)):
    o = part(i); T[id(o)] = (o, 2.55 + k * .25, .8)                                                     # E D G E
for k, i in enumerate(range(30, 20, -1)):
    o = part(i); T[id(o)] = (o, 1.6 + (9 - k) * .16, .7)                                               # STREETWEAR, from its first letter at the bottom
for k, i in enumerate(range(20, 12, -1)):
    o = part(i); T[id(o)] = (o, 2.7 + k * .12, .7)                                                      # the barcode
for k, i in enumerate((12, 11, 10, 9, 8, 7, 4, 6, 5)):
    o = part(i); T[id(o)] = (o, 2.95 + k * .1, .6)                                                       # SOUSSE - TN

# ---- wet stone, a dark wall far away, and the lights of the street out of focus
fl = mat("floor", "#10131A", .22); nt = fl.node_tree; b = nt.nodes["Principled BSDF"]; tc = nt.nodes.new("ShaderNodeTexCoord"); no = nt.nodes.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 1.3, 5
rp = nt.nodes.new("ShaderNodeMapRange"); rp.inputs[1].default_value, rp.inputs[2].default_value, rp.inputs[3].default_value, rp.inputs[4].default_value = .42, .62, .06, .38
br = nt.nodes.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value, br.inputs["Mortar Size"].default_value, br.offset = .8, .012, 0; bu = nt.nodes.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = .25; bu.invert = True
nt.links.new(tc.outputs["Object"], no.inputs["Vector"]); nt.links.new(no.outputs["Fac"] if "Fac" in no.outputs else no.outputs[0], rp.inputs[0]); nt.links.new(rp.outputs[0], b.inputs["Roughness"])
nt.links.new(tc.outputs["Object"], br.inputs["Vector"]); nt.links.new(br.outputs["Fac"] if "Fac" in br.outputs else br.outputs[1], bu.inputs["Height"]); nt.links.new(bu.outputs[0], b.inputs["Normal"])
mesh("floor", [(-30, -12, 0), (30, -12, 0), (30, 40, 0), (-30, 40, 0)], [(0, 1, 2, 3)], fl)
mesh("wall", [(-30, 17, 0), (30, 17, 0), (30, 17, 26), (-30, 17, 26)], [(0, 1, 2, 3)], mat("wall", "#0C1830", .8))
rng = np.random.default_rng(5)
for c, n, e in (("#FFB870", 22, 26), ("#FFE2C0", 9, 22), ("#E0203F", 11, 26), ("#5C86D8", 6, 18)):
    m = mat("bokeh" + c, c, emit=e)
    for _ in range(n):
        x, z = rng.uniform(-9, 9), rng.uniform(.6, 9) if rng.random() < .65 else rng.uniform(.3, 2.2)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=rng.uniform(.035, .10), location=(x, rng.uniform(10, 16), z)); bpy.context.object.data.materials.append(m)

key = light("AREA", (-3.2, -3.6, 5.2), (0, 0, 1.6), 0, "#FFE2C2", 1.6)
rim = light("AREA", (3.6, 1.2, 3.0), (0, 0, 1.7), 0, "#E0284C", 2.2)
rim2 = light("AREA", (-3.4, 1.6, 2.4), (0, 0, 1.7), 0, "#4C78E0", 2.2)
sweep = light("AREA", (-6, -2.4, 2.2), (0, 0, 1.8), 0, "#FFFFFF", .5); sweep.data.shape = "RECTANGLE"; sweep.data.size, sweep.data.size_y = .35, 5
back = light("AREA", (0, 4.5, 3.6), (0, 0, 1.6), 0, "#FFB36B", 3)
light("AREA", (0, 11, .6), (0, 17, 4.5), 5200, "#3E66C8", 5); light("AREA", (5, 12, .5), (6, 17, 2.5), 900, "#FF9A4D", 2)

cd = bpy.data.cameras.new("c"); cam = link(bpy.data.objects.new("c", cd)); s.camera = cam
cd.sensor_fit, cd.sensor_width, cd.lens, cd.dof.use_dof, cd.dof.aperture_fstop = "HORIZONTAL", 36, 62, True, .42
ease = lambda x: (lambda u: u * u * u * (u * (6 * u - 15) + 10))(min(1, max(0, x)))
soft = lambda x: 1 - (1 - min(1, max(0, x))) ** 4                                                    # fast out, long soft landing


def state(f):
    b = f / FPS / BEAT                                                                              # time in beats
    for o, t, d in T.values():                                                                      # each piece rises out of the black and lights up, instead of appearing at once
        o.location.y = HIDE + (SHOW - HIDE) * ease(min(1, max(0, (b - t) / (d * 1.5))) ** .6); g = ease((b - t - .06) / .55)
        o.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = [x + (y - x) * g for x, y in zip((*lin("#0B0B0C"), 1), (*lin("#EDEBE4"), 1))]
    u = ease(b / 5.6); drift = f / 140                                                              # one long camera move, close on the N, then the whole badge
    a, r, h = math.radians(-48 + 44 * u + 7 * drift), 3.7 + 3.75 * u - .55 * drift, 2.3 - .5 * u; tx, tz = -.42 * (1 - u), 2.45 - .80 * u
    cam.location = (tx + r * math.sin(a), -r * math.cos(a), h); aim(cam, (tx, 0, tz)); cd.dof.focus_distance = (cam.location - __import__("mathutils").Vector((tx * .8, -.15, tz))).length
    on = soft(b / 1.6); hit = math.exp(-max(0, b - 4) * 1.5) * (b >= 4)
    key.data.energy, rim.data.energy, rim2.data.energy, back.data.energy = 760 * on * ease(.25 + b / 5) + 420 * hit, 260 * on + 160 * hit, 210 * on, 420 * on
    w = (b - 1.0) / 3.4 if b < 4.6 else (b - 5.2) / 3.2                                            # the strip of light passes twice
    sweep.location.x = -5 + 10 * min(1, max(0, w)); aim(sweep, (sweep.location.x * .25, 0, 1.8)); sweep.data.energy = 170 * math.sin(math.pi * min(1, max(0, w)))


for f in range(-1, last + 3):                                                                      # keys, so Blender blurs what moves
    state(f)
    for o, *_ in T.values():
        o.keyframe_insert("location", index=1, frame=f); o.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Base Color"].keyframe_insert("default_value", frame=f)
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f); cd.dof.keyframe_insert("focus_distance", frame=f); sweep.keyframe_insert("location", frame=f); sweep.keyframe_insert("rotation_euler", frame=f)
    for l in (key, rim, rim2, back, sweep):
        l.data.keyframe_insert("energy", frame=f)
os.makedirs(out, exist_ok=True); s.render.image_settings.file_format = "PNG"
for f in range(first, last, step):
    p = f"{out}/{f:04d}.png"
    if not os.path.exists(p):
        s.frame_set(f); s.render.filepath = p; bpy.ops.render.render(write_still=True)
