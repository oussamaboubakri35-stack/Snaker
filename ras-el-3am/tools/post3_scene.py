"""Post 3, style 3 (fusion): half clock, half price tag, one circle and one hard light. OUT PCT SAMPLES"""
import sys
from kit3d import *

s = new_scene(1080, 1350, int(sys.argv[2]), int(sys.argv[3]), .0)
world("#FFFFFF", .75)
bg = mat("bg", "#E2E6DD", .9)
P = [(-9, 0)] + [(3.2 + 2.2 * math.sin(a), 2.2 - 2.2 * math.cos(a)) for a in np.linspace(0, math.pi / 2, 18)] + [(5.4, 16)]   # curved studio wall
mesh("cyc", [(x, y, z) for y, z in P for x in (-20, 20)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(P) - 1)], bg, True)
R, T = 2.35, .62
ink, face, red, metal = mat("ink", INK, .35, coat=.5), mat("face", "#FBFBF7", .45), mat("red", RED, .4), mat("metal", "#1A211E", .22, metal=.6, coat=1)
tag, white = mat("tag", NEON, .55), mat("white", "#FFFFFF", .5)
root = empty((0, 0, R + .02)); root.rotation_euler = (0, math.radians(-5), math.radians(-13))


def half(r0, r1, y0, y1, side, m, n=90):
    """Half ring in the plane facing the camera, from radius r0 to r1. side -1 is the left half."""
    a = np.linspace(-math.pi / 2, math.pi / 2, n)
    V = []
    for y in (y0, y1):
        for r in (r0, r1):
            V += [(side * r * math.cos(t), y, r * math.sin(t)) for t in a]
    F = []
    for i in range(n - 1):
        A, B, C, D = i, i + n, i + 2 * n, i + 3 * n                           # inner front, outer front, inner back, outer back
        F += [(A, B, B + 1, A + 1), (C, C + 1, D + 1, D), (B, D, D + 1, B + 1), (A, A + 1, C + 1, C)]
    for i in (0, n - 1):
        F.append((i, i + 2 * n, i + 3 * n, i + n))
    return mesh("half", V, F, m, parent=root)


half(0, R - .24, -.12, T, -1, face); half(R - .26, R, -T / 2, T, -1, metal)
for h in range(6, 13):                                                         # marks from 6 to 12
    a = math.pi / 2 - h * math.pi / 6
    k = (.12, .34) if h % 3 == 0 else (.07, .22)
    c, r = (math.cos(a), math.sin(a)), R - .42 - k[1] / 2
    dx = -.07 if h in (6, 12) else 0
    box((k[1], .04, k[0]), ink, .01, loc=(c[0] * r + dx, -.15, c[1] * r), rot=(0, -a, 0), parent=root)


def hand(deg, length, w, m, y):
    a = math.radians(90 - deg)
    box((length, .05, w), m, .02, loc=(math.cos(a) * length / 2, y, math.sin(a) * length / 2), rot=(0, -a, 0), parent=root)


hand(358 - 4, 1.15, .17, ink, -.22); hand(330, 1.62, .11, ink, -.28); hand(246, 1.6, .045, red, -.34)
half(0, R, -T / 2, T, 1, tag)
lathe([(.0001, 0), (.17, 0), (.17, .16), (.0001, .16)], red, 40, loc=(0, -.36, 0), rot=(math.pi / 2, 0, 0), parent=root)
for r0, r1, m, y in ((0, .20, mat("hole", "#0F1512", .8), -.325), (.20, .31, white, -.34)):
    lathe([(max(r0, .001), 0), (r1, 0), (r1, .03), (max(r0, .001), .03)], m, 48, loc=(1.12, y + .02, 1.52), rot=(math.pi / 2, 0, 0), parent=root)
c = bpy.data.curves.new("string", "CURVE"); c.dimensions, c.bevel_depth, c.bevel_resolution = "3D", .035, 6
sp = c.splines.new("BEZIER"); sp.bezier_points.add(2)
for q, co in zip(sp.bezier_points, ((1.12, -.2, 1.52), (2.25, -.85, 1.75), (3.9, .2, 1.25))):
    q.co = co; q.handle_left_type = q.handle_right_type = "AUTO"
c.resolution_u = 30; c.materials.append(red); link(bpy.data.objects.new("string", c), parent=root)
text("%", 2.3, ink, .06, .004, loc=(1.12, -.34, -1.05), parent=root)
light("SPOT", (-9, -9, 11), (0, 0, 1.8), 6200, "#FFF2DC", .16, 75, .3)
light("AREA", (7, -8, 5), (0, 0, 2), 160, "#CFFFE6", 4)
camera((0, -14.5, 3.3), (0, 0, 2.86), 61)
render(sys.argv[1])
