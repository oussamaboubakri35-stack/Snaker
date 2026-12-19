#!/usr/bin/env python3
"""3D packaging mockups in Blender (bpy as a Python module, Cycles on CPU).

Builds a pizza-box stack, a cup with lid and straw, and a kraft takeaway bag,
textured with the artwork from make_packaging_art.py, on a dark backdrop lit
with a warm key and a fire-coloured rim.

Usage:
  python3 render_packaging.py                 # final renders
  python3 render_packaging.py --preview       # quick low-sample check
  python3 render_packaging.py --shot hero     # one shot only (hero | lid | bag)
"""
import argparse
import math
import os
import sys

import bpy  # noqa: I001  (bpy must come first: it registers bmesh and mathutils)
import bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_packaging_art import CUP_H, CUP_R_BOTTOM, CUP_R_TOP  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, "packaging", "art")
OUT = os.path.join(ROOT, "packaging")

BOX = (0.33, 0.33, 0.045)       # pizza box, metres
BAG = (0.24, 0.14, 0.30)        # kraft bag w, d, h


def srgb(hexcol, a=1.0):
    h = hexcol.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (*out, a)


# --------------------------------------------------------------------------
# Materials
# --------------------------------------------------------------------------
def image(name, non_color=False):
    im = bpy.data.images.load(os.path.join(ART, name), check_existing=True)
    if non_color:
        im.colorspace_settings.name = "Non-Color"
    return im


def principled(name, color, rough=0.5, metal=0.0, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = color
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if coat:
        b.inputs["Coat Weight"].default_value = coat
    return m


def print_mat(name, art, foil=None, rough=0.74):
    """Printed board: ink is matte, gold areas are foil (metallic, glossy)."""
    m = principled(name, (0, 0, 0, 1), rough)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Specular IOR Level"].default_value = 0.3
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = image(art)
    tex.interpolation = "Cubic"
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    if foil:
        f = nt.nodes.new("ShaderNodeTexImage")
        f.image = image(foil, non_color=True)
        f.interpolation = "Cubic"
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value = rough
        mr.inputs["To Max"].default_value = 0.42
        nt.links.new(f.outputs["Color"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], b.inputs["Roughness"])
        mm = nt.nodes.new("ShaderNodeMath")
        mm.operation = "MULTIPLY"
        mm.inputs[1].default_value = 0.18
        nt.links.new(f.outputs["Color"], mm.inputs[0])
        nt.links.new(mm.outputs["Value"], b.inputs["Metallic"])
    return m


def sock(socks, name, kind="RGBA"):
    """Mix nodes have several sockets per name (one per data type)."""
    return next(x for x in socks if x.name == name and x.type == kind)


def kraft_mat(name, art=None):
    """Kraft paper with fibre noise; optional transparent print on top."""
    m = principled(name, srgb("#C29567"), 0.78)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 260.0
    noise.inputs["Detail"].default_value = 10.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = srgb("#B08356")
    ramp.color_ramp.elements[1].color = srgb("#CFA272")
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.08
    bump.inputs["Distance"].default_value = 0.0004
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    col = ramp.outputs["Color"]
    if art:
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = image(art)
        tex.interpolation = "Cubic"
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        nt.links.new(tex.outputs["Alpha"], sock(mix.inputs, "Factor", "VALUE"))
        nt.links.new(col, sock(mix.inputs, "A"))
        nt.links.new(tex.outputs["Color"], sock(mix.inputs, "B"))
        # ink sits on the fibres: multiply a touch of the paper texture back in
        mul = nt.nodes.new("ShaderNodeMix")
        mul.data_type = "RGBA"
        mul.blend_type = "MULTIPLY"
        sock(mul.inputs, "Factor", "VALUE").default_value = 0.12
        nt.links.new(sock(mix.outputs, "Result"), sock(mul.inputs, "A"))
        nt.links.new(col, sock(mul.inputs, "B"))
        col = sock(mul.outputs, "Result")
    nt.links.new(col, b.inputs["Base Color"])
    return m


# --------------------------------------------------------------------------
# Geometry
# --------------------------------------------------------------------------
def to_object(bm, name, mats, smooth=False):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    return ob


def side_uv(n, co, sx, sy):
    """u across a vertical face as seen from outside, left to right."""
    if n.y < -0.5:
        return co.x / sx + 0.5
    if n.x > 0.5:
        return co.y / sy + 0.5
    if n.y > 0.5:
        return -co.x / sx + 0.5
    return -co.y / sy + 0.5


def bevel(ob, width, segments=3):
    mod = ob.modifiers.new("bevel", "BEVEL")
    mod.width = width
    mod.segments = segments
    mod.limit_method = "ANGLE"
    mod.harden_normals = True
    return mod


def pizza_box(name, loc, rot_deg, lid, side, bottom):
    sx, sy, sz = BOX
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz + sz / 2))
    bm.normal_update()
    uv = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        n = f.normal
        for lp in f.loops:
            co = lp.vert.co
            if n.z > 0.5:
                f.material_index = 0
                lp[uv].uv = (co.x / sx + 0.5, co.y / sy + 0.5)
            elif n.z < -0.5:
                f.material_index = 2
                lp[uv].uv = (co.x / sx + 0.5, co.y / sy + 0.5)
            else:
                f.material_index = 1
                lp[uv].uv = (side_uv(n, co, sx, sy), co.z / sz)
    ob = to_object(bm, name, [lid, side, bottom])
    ob.location = loc
    ob.rotation_euler = (0, 0, math.radians(rot_deg))
    bevel(ob, 0.0018)
    return ob


def cup(name, loc, rot_deg, wrap, lid_mat, straw_mat, n=160, rings=6):
    circ = 2 * math.pi * CUP_R_TOP
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    grid = []
    for j in range(rings + 1):
        t = j / rings
        r = CUP_R_BOTTOM + (CUP_R_TOP - CUP_R_BOTTOM) * t
        row = []
        for i in range(n + 1):  # duplicated seam column at the back
            th = -math.pi + 2 * math.pi * i / n
            row.append((bm.verts.new((r * math.sin(th), -r * math.cos(th), CUP_H * t)),
                        0.5 + th * r / circ, t))
        grid.append(row)
    for j in range(rings):
        for i in range(n):
            q = [grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]]
            f = bm.faces.new([c[0] for c in q])
            for lp, c in zip(f.loops, q):
                lp[uv].uv = (c[1], c[2])
    base = bm.faces.new([grid[0][i][0] for i in range(n - 1, -1, -1)])
    for lp in base.loops:
        lp[uv].uv = (0.5, 0.01)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    ob = to_object(bm, name, [wrap], smooth=True)
    ob.location = loc
    ob.rotation_euler = (0, 0, math.radians(rot_deg))

    # lid: flat ring + raised dome, glossy black plastic
    parts = []
    bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=CUP_R_TOP + 0.0028, depth=0.007,
                                        location=(0, 0, CUP_H + 0.0015))
    parts.append(bpy.context.object)
    bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=CUP_R_TOP - 0.006, depth=0.012,
                                        location=(0, 0, CUP_H + 0.006))
    parts.append(bpy.context.object)
    for p in parts:
        p.data.materials.append(lid_mat)
        bevel(p, 0.0016, 4)
        bpy.ops.object.shade_smooth()
        p.parent = ob
    # straw
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.0034, depth=0.12,
                                        location=(0.012, 0.004, CUP_H + 0.03),
                                        rotation=(math.radians(-6), math.radians(14), 0))
    straw = bpy.context.object
    straw.data.materials.append(straw_mat)
    bpy.ops.object.shade_smooth()
    straw.parent = ob
    return ob


def bag(name, loc, rot_deg, front, side, plain, inner, crease=0.018):
    w, d, h = BAG
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")

    def v(x, y, z):
        return bm.verts.new((x, y, z))

    fl = [v(-w / 2, -d / 2, 0), v(-w / 2, -d / 2, h)]
    fr = [v(w / 2, -d / 2, 0), v(w / 2, -d / 2, h)]
    br = [v(w / 2, d / 2, 0), v(w / 2, d / 2, h)]
    bl = [v(-w / 2, d / 2, 0), v(-w / 2, d / 2, h)]
    # gusset crease: the middle of each side folds inward towards the top
    mr = [v(w / 2, 0, 0), v(w / 2 - crease, 0, h)]
    ml = [v(-w / 2, 0, 0), v(-w / 2 + crease, 0, h)]

    def quad(vs, mat, uvf):
        f = bm.faces.new(vs)
        f.material_index = mat
        for lp in f.loops:
            lp[uv].uv = uvf(lp.vert.co)
        return f

    quad([fl[0], fr[0], fr[1], fl[1]], 0, lambda c: (c.x / w + 0.5, c.z / h))
    quad([br[0], bl[0], bl[1], br[1]], 0, lambda c: (-c.x / w + 0.5, c.z / h))
    quad([fr[0], mr[0], mr[1], fr[1]], 1, lambda c: (c.y / d + 0.5, c.z / h))
    quad([mr[0], br[0], br[1], mr[1]], 1, lambda c: (c.y / d + 0.5, c.z / h))
    quad([bl[0], ml[0], ml[1], bl[1]], 1, lambda c: (-c.y / d + 0.5, c.z / h))
    quad([ml[0], fl[0], fl[1], ml[1]], 1, lambda c: (-c.y / d + 0.5, c.z / h))
    f = bm.faces.new([fl[0], ml[0], bl[0], br[0], mr[0], fr[0]])
    f.material_index = 2
    bm.normal_update()
    ob = to_object(bm, name, [front, side, plain, inner])
    sol = ob.modifiers.new("paper", "SOLIDIFY")
    sol.thickness = 0.0009
    sol.offset = -1
    sol.material_offset = 3
    sol.use_rim = True
    bevel(ob, 0.0012, 2)
    ob.location = loc
    ob.rotation_euler = (0, 0, math.radians(rot_deg))

    # twisted paper handles glued inside the front and back walls
    for yy in (-d / 2 + 0.003, d / 2 - 0.003):
        cu = bpy.data.curves.new(name + "_handle", "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = 0.0032
        cu.bevel_resolution = 4
        sp = cu.splines.new("BEZIER")
        sp.bezier_points.add(2)
        pts = [(-0.058, yy, h - 0.04), (0.0, yy, h + 0.085), (0.058, yy, h - 0.04)]
        for bp, co in zip(sp.bezier_points, pts):
            bp.co = co
            bp.handle_left_type = bp.handle_right_type = "AUTO"
        ho = bpy.data.objects.new(name + "_handle", cu)
        ho.data.materials.append(plain)
        bpy.context.collection.objects.link(ho)
        ho.parent = ob
    return ob


def backdrop(mat):
    """Floor that curves up into a wall (infinity cove)."""
    bm = bmesh.new()
    prof = [(-3.0, 0.0)]
    r, y0 = 0.7, 0.55
    for k in range(17):
        a = k / 16 * math.pi / 2
        prof.append((y0 + r * math.sin(a), r - r * math.cos(a)))
    prof.append((y0 + r, 3.0))
    left = [bm.verts.new((-4, y, z)) for y, z in prof]
    right = [bm.verts.new((4, y, z)) for y, z in prof]
    for i in range(len(prof) - 1):
        bm.faces.new([left[i], right[i], right[i + 1], left[i + 1]])
    return to_object(bm, "backdrop", [mat], smooth=True)


# --------------------------------------------------------------------------
# Scene
# --------------------------------------------------------------------------
def target(name, co):
    e = bpy.data.objects.new(name, None)
    e.location = co
    bpy.context.collection.objects.link(e)
    return e


def area(name, loc, aim, power, size, color=(1, 1, 1), shape="RECTANGLE", size_y=None,
         spread=180):
    li = bpy.data.lights.new(name, "AREA")
    li.energy = power
    li.color = color
    li.shape = shape
    li.size = size
    li.size_y = size_y or size
    li.spread = math.radians(spread)
    ob = bpy.data.objects.new(name, li)
    ob.location = loc
    bpy.context.collection.objects.link(ob)
    c = ob.constraints.new("TRACK_TO")
    c.target = target(name + "_aim", aim)
    c.track_axis = "TRACK_NEGATIVE_Z"
    c.up_axis = "UP_Y"
    return ob


def point(name, loc, power, color, radius=0.05):
    li = bpy.data.lights.new(name, "POINT")
    li.energy = power
    li.color = color
    li.shadow_soft_size = radius
    ob = bpy.data.objects.new(name, li)
    ob.location = loc
    bpy.context.collection.objects.link(ob)
    return ob


def camera(loc, aim, lens, focus=None, fstop=None):
    cam = bpy.data.cameras.new("cam")
    cam.lens = lens
    ob = bpy.data.objects.new("cam", cam)
    ob.location = loc
    bpy.context.collection.objects.link(ob)
    c = ob.constraints.new("TRACK_TO")
    c.target = target("cam_aim", aim)
    c.track_axis = "TRACK_NEGATIVE_Z"
    c.up_axis = "UP_Y"
    if focus is not None:
        cam.dof.use_dof = True
        cam.dof.focus_distance = focus
        cam.dof.aperture_fstop = fstop
    bpy.context.scene.camera = ob
    return ob


def setup_render(res, samples):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.02
    sc.cycles.max_bounces = 8
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except TypeError:
        pass
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = "PNG"
    # Standard keeps the brand colours true (AgX pulls saturated gold/red towards pink)
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.exposure = -0.9
    world = bpy.data.worlds.new("world")
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = srgb("#16110E")
    bg.inputs["Strength"].default_value = 0.25
    sc.world = world


def build_props():
    lid = print_mat("lid", "pizza_lid.png", "pizza_lid_foil.png")
    side = print_mat("box_side", "box_side.png", "box_side_foil.png")
    bottom = principled("box_bottom", srgb("#141010"), 0.7)
    wrap = print_mat("cup_wrap", "cup_wrap.png", "cup_wrap_foil.png", rough=0.5)
    plastic = principled("lid_plastic", srgb("#0B0909"), 0.22, coat=0.3)
    straw = principled("straw", srgb("#E0401A"), 0.3, coat=0.4)
    bag_front = kraft_mat("bag_front", "bag_print.png")
    bag_side = kraft_mat("bag_side", "bag_side.png")
    bag_plain = kraft_mat("bag_plain")
    bag_inner = principled("bag_inner", srgb("#8E6A45"), 0.85)
    floor = principled("floor", srgb("#1C1714"), 0.6)
    return dict(lid=lid, side=side, bottom=bottom, wrap=wrap, plastic=plastic, straw=straw,
                bag_front=bag_front, bag_side=bag_side, bag_plain=bag_plain,
                bag_inner=bag_inner, floor=floor)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def shot_hero(m):
    backdrop(m["floor"])
    pizza_box("box_low", (-0.13, 0.04, 0.0), 9, m["lid"], m["side"], m["bottom"])
    pizza_box("box_top", (-0.125, 0.035, BOX[2] + 0.0004), -5, m["lid"], m["side"], m["bottom"])
    bag("bag", (0.19, 0.17, 0.0), -24, m["bag_front"], m["bag_side"], m["bag_plain"],
        m["bag_inner"])
    cup("cup", (0.17, -0.15, 0.0), -8, m["wrap"], m["plastic"], m["straw"])
    area("key", (-0.95, -0.7, 0.5), (0.0, 0.0, 0.08), 22, 0.9, (1.0, 0.93, 0.85),
         spread=60)
    area("fill", (0.95, -0.75, 0.55), (0.1, 0.0, 0.1), 8, 1.2, (0.9, 0.93, 1.0))
    area("rim", (0.45, 0.95, 0.3), (0.1, 0.0, 0.12), 30, 0.4, (1.0, 0.42, 0.14),
         spread=35)
    point("ember", (-0.05, 0.85, 0.08), 12, (1.0, 0.35, 0.1), 0.15)
    camera((0.06, -0.96, 0.9), (0.03, 0.06, 0.1), 50, focus=1.27, fstop=5.6)


def shot_lid(m):
    """Top-down flat lay: box lid with the cup beside it."""
    backdrop(m["floor"])
    pizza_box("box", (-0.06, 0.03, 0.0), 6, m["lid"], m["side"], m["bottom"])
    cup("cup", (0.2, -0.14, 0.0), 0, m["wrap"], m["plastic"], m["straw"])
    area("key", (-0.8, -0.3, 0.7), (0.0, 0.0, 0.0), 22, 0.9, (1.0, 0.93, 0.85), spread=60)
    area("fill", (0.7, -0.6, 0.6), (0.0, 0.0, 0.0), 6, 1.2, (0.9, 0.93, 1.0))
    area("rim", (0.5, 0.6, 0.25), (0.05, 0.0, 0.03), 22, 0.4, (1.0, 0.42, 0.14), spread=35)
    camera((0.04, -0.03, 0.9), (0.04, -0.03, 0.0), 42)


def shot_bag(m):
    """Bag hero with cup, three-quarter view."""
    backdrop(m["floor"])
    bag("bag", (0.0, 0.0, 0.0), -32, m["bag_front"], m["bag_side"], m["bag_plain"],
        m["bag_inner"])
    cup("cup", (0.2, -0.12, 0.0), 10, m["wrap"], m["plastic"], m["straw"])
    area("key", (-0.95, -0.7, 0.5), (0.0, 0.0, 0.12), 11, 0.9, (1.0, 0.93, 0.85), spread=60)
    area("fill", (0.95, -0.75, 0.55), (0.1, 0.0, 0.1), 6, 1.2, (0.9, 0.93, 1.0))
    area("rim", (0.45, 0.95, 0.3), (0.05, 0.0, 0.15), 30, 0.4, (1.0, 0.42, 0.14), spread=35)
    point("ember", (-0.2, 0.8, 0.08), 12, (1.0, 0.35, 0.1), 0.15)
    camera((0.28, -0.9, 0.42), (0.08, 0.0, 0.16), 66, focus=0.95, fstop=4.0)


SHOTS = {"hero": (shot_hero, (1600, 1200)), "lid": (shot_lid, (1600, 1200)),
         "bag": (shot_bag, (1080, 1350))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--shot", choices=sorted(SHOTS), action="append")
    a = ap.parse_args()
    for name in a.shot or sorted(SHOTS):
        fn, res = SHOTS[name]
        reset()
        if a.preview:
            res, samples = (res[0] // 2, res[1] // 2), 24
        else:
            samples = 160
        setup_render(res, samples)
        fn(build_props())
        path = os.path.join(OUT, f"packaging_{name}{'_preview' if a.preview else ''}.png")
        bpy.context.scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
        print("wrote", path)


if __name__ == "__main__":
    main()
