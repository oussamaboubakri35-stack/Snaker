"""Post 1, style 4 (big word, night glow): the logo rises out of an open gift box in front of 2027. OUT PCT SAMPLES"""
import sys
from kit3d import *

s = new_scene(1080, 1350, int(sys.argv[2]), int(sys.argv[3]), .1)
world("#04100B", .5)
ink, neon, white = mat("ink", "#10201A", .3, coat=.7), mat("neon", NEON, .4, 1.6), mat("white", "#FFFFFF", .4, 2.2)
snk = mat("snk", NEON, .25, .32, coat=1, vcol=True)
mesh("floor", [(-30, -20, 0), (30, -20, 0), (30, 40, 0), (-30, 40, 0)], [(0, 1, 2, 3)], mat("floor", "#0A100D", .14))
text("2027", 7.3, mat("word", BONE, .6), .5, .03, loc=(0, 4.2, 1.25))


def gift(w, h, x, y, turn, closed=True):
    e = empty((x, y, 0)); e.rotation_euler[2] = math.radians(turn)
    for sx, sy, size in ((0, -1, (w, .08, h)), (0, 1, (w, .08, h)), (-1, 0, (.08, w, h)), (1, 0, (.08, w, h))):
        box(size, ink, .02, loc=(sx * (w / 2 - .04), sy * (w / 2 - .04), h / 2), parent=e)
    r = w * .13
    for q in ((0, -w / 2 - .006, h / 2, r, .02, h), (-w / 2 - .006, 0, h / 2, .02, r, h), (w / 2 + .006, 0, h / 2, .02, r, h)):
        box(q[3:], neon, 0, loc=q[:3], parent=e)
    if closed:
        t = w * .2
        box((w * 1.06, w * 1.06, t), ink, .02, loc=(0, 0, h), parent=e)
        box((r, w * 1.075, t * 1.03), neon, 0, loc=(0, 0, h), parent=e)
        box((w * 1.075, r, t * 1.03), neon, 0, loc=(0, 0, h), parent=e)
        for d in (-1, 1):                                                    # bow
            bpy.ops.mesh.primitive_torus_add(major_radius=w * .15, minor_radius=w * .038, location=(d * w * .15, 0, h + t / 2 + w * .12), rotation=(math.pi / 2, 0, 0))
            o = bpy.context.object; o.scale, o.parent = (1.15, .8, 1), e; o.rotation_euler[1] = d * .5; o.data.materials.append(neon); bpy.ops.object.shade_smooth()
    return e


gift(2.7, 1.5, 0, 0, 0, False)
box((2.5, 2.5, .02), mat("in", NEON, .5, 5), 0, loc=(0, 0, .12))
gift(1.02, .85, -2.42, -.5, 24)
gift(1.2, .7, 2.42, -.35, -19)
e = snaker(3.6, snk, white, mat("eye", INK, .3), loc=(.05, 0, 1.12)); e.rotation_euler[2] = math.radians(-8)
light("SPOT", (0, 0, .4), (0, 0, 5), 420, NEON, .5, 80, .8)
light("AREA", (-5, -7, 6), (0, 0, 2.2), 520, "#FFFFFF", 3)
light("AREA", (6, -3, 3.5), (0, 0, 1.5), 200, "#8FD0FF", 2)
light("SPOT", (0, 12, 3.6), (0, 0, 3.2), 5600, "#12D882", .6, 70)
light("AREA", (0, -1, 9), (0, 4.2, 4), 260, "#D8FFEC", 4)
fog((40, 34, 16), (0, 6, 7), .012, .3, "#CFFFE6")
camera((0, -13.4, 2.45), (0, 0, 2.08), 65)
render(sys.argv[1])
