"""Blender test: the Snaker logo standing in real volumetric fog, lit from behind."""
import bpy, math, sys, time
F = sys.argv[1]; pct = int(sys.argv[2]); smp = int(sys.argv[3])
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
def mat(n, c, r=.5, e=0, m=0):
    M = bpy.data.materials.new(n); M.use_nodes = True; b = M.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = r; b.inputs["Metallic"].default_value = m
    if e: b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = e
    return M
dark, floor, white = mat("dark", (.012, .05, .03), .3), mat("floor", (.02, .025, .022), .18), mat("w", (1, 1, 1), .5, 18)
bpy.ops.mesh.primitive_plane_add(size=60); bpy.context.object.data.materials.append(floor)
# logo: centre line of the mark as a real tube, head and tongue as flat shapes
def P(x, y): return ((x - 115) / 28, 0, (170 - y) / 28 + .35)
def curve(name, segs, bevel, m, radii=None):
    c = bpy.data.curves.new(name, "CURVE"); c.dimensions = "3D"; c.bevel_depth = bevel; c.bevel_resolution = 8; c.use_fill_caps = True
    sp = c.splines.new("BEZIER"); sp.bezier_points.add(len(segs) - 1)
    for p, (h1, co, h2) in zip(sp.bezier_points, segs):
        p.handle_left_type = p.handle_right_type = "FREE"; p.handle_left, p.co, p.handle_right = P(*h1), P(*co), P(*h2)
    c.resolution_u = 40; c.materials.append(m); o = bpy.data.objects.new(name, c); S.collection.objects.link(o); return o
curve("body", [((150, 40), (150, 40), (60, 30)), ((50, 95), (100, 100), (150, 105)), ((145, 170), (50, 160), (50, 160))], 8 / 28, dark)
curve("t1", [((179, 40), (179, 40), (182, 40)), ((186, 40), (188, 40), (188, 40))], 1.25 / 28, dark)
for y in (35.5, 44.5): curve("t2", [((188, 40), (188, 40), (190, 40)), ((192, y), (194, y), (194, y))], 1.25 / 28, dark)
bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, location=P(156, 40)); h = bpy.context.object; h.scale = (24 / 28, 9 / 28, 10.5 / 28); h.data.materials.append(dark); bpy.ops.object.shade_smooth()
for x, y, r, d in ((100, 100, 9, .30), (161.25, 37.25, 3.6, .34)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=P(x, y)); o = bpy.context.object; o.scale = (r * 1.41 / 28,) * 3; o.scale[1] = .1; o.rotation_euler[1] = math.pi / 4; o.location[1] = -d; o.data.materials.append(white)
# fog box
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 4, 6)); b = bpy.context.object; b.scale = (40, 34, 14)
V = bpy.data.materials.new("fog"); V.use_nodes = True; nt = V.node_tree; nt.nodes.clear()
out, vs = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeVolumeScatter"); vs.inputs["Density"].default_value = float(sys.argv[4]); vs.inputs["Anisotropy"].default_value = .55
nt.links.new(vs.outputs[0], out.inputs["Volume"]); b.data.materials.append(V)
def light(kind, loc, tgt, e, c, size=.5, ang=1.6):
    L = bpy.data.lights.new("l", kind); L.energy, L.color = e, c
    if kind == "SPOT": L.spot_size, L.spot_blend, L.shadow_soft_size = ang, .5, size
    else: L.size = size
    o = bpy.data.objects.new("l", L); S.collection.objects.link(o); o.location = loc
    from mathutils import Vector
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
light("SPOT", (.8, 11, 5.4), (0, -6, 1.0), float(sys.argv[5]), (.10, 1, .42), .12, 1.5)
light("AREA", (-6, -7, 7), (0, 0, 2.5), 260, (.55, .8, 1), 3)
W = bpy.data.worlds.new("w"); S.world = W; W.use_nodes = True; W.node_tree.nodes["Background"].inputs[0].default_value = (.002, .006, .005, 1)
cam = bpy.data.cameras.new("c"); cam.lens = 30; co = bpy.data.objects.new("c", cam); S.collection.objects.link(co); co.location = (0, -13.5, 1.25); co.rotation_euler = (math.radians(98.5), 0, 0); S.camera = co
S.view_settings.look = "AgX - High Contrast"; S.view_settings.exposure = float(sys.argv[6])
r = S.render; r.engine = "CYCLES"; r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, pct
c = S.cycles; c.samples = smp; c.use_denoising = True; c.max_bounces = 3; c.volume_bounces = 0; c.diffuse_bounces = 1; c.glossy_bounces = 2; c.use_adaptive_sampling = False; c.use_light_tree = False
r.image_settings.file_format = "JPEG"; r.image_settings.quality = 94; r.use_persistent_data = True; r.filepath = F
bpy.ops.render.render(); t = time.time(); co.location.x = .02; bpy.ops.render.render(write_still=True); print("SECONDS per frame", round(time.time() - t, 2))
if len(sys.argv) > 7:                                  # same picture without volume: cost of real shadows and reflections only
    b.hide_render = True; r.filepath = sys.argv[7]; t = time.time(); bpy.ops.render.render(); t = time.time(); co.location.x = 0; bpy.ops.render.render(write_still=True); print("SECONDS no volume", round(time.time() - t, 2))
