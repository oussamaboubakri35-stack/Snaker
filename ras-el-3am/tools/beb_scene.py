"""Video 5, "El beb": a great door closes on the light of 2027. Usage: beb_scene.py OUT_DIR PCT SAMPLES (t1,t2.5 | FIRST LAST STEP)"""
import os
import sys
from decor import *

FPS, DUR = 30, 25.0
s = new_scene(1080, 1920, int(sys.argv[2]), int(sys.argv[3]), .55)
quick(int(os.environ.get("THREADS", 4)))
world("#0A1A20", .35)
wall, door, stud = rough_up(mat("wall", "#3A484B", .8), 3, .45, .10), textured("door", "wood", (3.2, .8), "zx", .30, 1, .35, .02, flat="#2168A8")[0], mat("stud", "#D9A441", .22, metal=1)
neon, trim = mat("neon", NEON, .4, 1), mat("trim", "#C9BFAE", .7)
NE = neon.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
FLOOR, RIPPLE = textured("floor", "cobbles", 4.2, "xy", .45, bump=.55, dist=.05, tint="#9FB4BD", wet=(.56, 1.2))
mesh("floor", [(-60, -40, 0), (60, -40, 0), (60, 60, 0), (-60, 60, 0)], [(0, 1, 2, 3)], FLOOR)
R, ZC = 2.3, 4.6                                                                 # arch: half width and height of its centre


def arch(r, n=48, z0=0.0):
    a = np.linspace(0, math.pi, n)
    return [(r, z0)] + [(r * math.cos(t), ZC + r * math.sin(t)) for t in a] + [(-r, z0)]


def ring(p, q, y0, y1, m, **k):
    """Solid band between two outlines with the same number of points."""
    n = len(p)
    V = [(x, y, z) for y in (y0, y1) for o in (p, q) for x, z in o]
    F = []
    for i in range(n - 1):
        F += [(i, i + 1, n + i + 1, n + i), (2 * n + i, 3 * n + i, 3 * n + i + 1, 2 * n + i + 1), (i, 2 * n + i, 2 * n + i + 1, i + 1), (n + i, n + i + 1, 3 * n + i + 1, 3 * n + i)]
    return mesh("ring", V, F, m, **k)


inner = arch(R)
ux = [(R, 0)] + [(40 * math.cos(t) if abs(math.cos(t)) > .7 else 40 * math.cos(t), ZC + 40 * math.sin(t)) for t in np.linspace(0, math.pi, 48)] + [(-R, 0)]
outer = [(40, 0)] + ux[1:-1] + [(-40, 0)]
ring(inner, outer, 0, .9, wall)
ring(arch(R + .02), arch(R + .42), -.12, .02, trim)
ring(arch(R + .50), arch(R + .56), -.10, -.04, neon)
zel = textured("zel", "zellige", .56, "xz", .16, 1, .5, .02)[0]
ring(arch(R + .64), arch(R + 1.20), -.05, .02, zel); ring(arch(R + 1.21), arch(R + 1.33), -.14, .02, trim)
for d in (-1, 1):                                                               # tiled base of the wall, lanterns on brackets, plants
    box((9, .10, 1.40), textured("zel2", "zellige", .70, "xz", .16, 1, .5, .02)[0], 0, loc=(d * (R + 1.36 + 4.5), -.03, .70)); box((9, .2, .12), trim, .02, loc=(d * (R + 1.36 + 4.5), -.06, 1.46)); box((9, .2, .16), trim, .02, loc=(d * (R + 1.36 + 4.5), -.06, .08))
    pot((d * 4.25, -1.0, 0), .85, .46, 34, .80, 1.9, seed=5 + d); pot((d * 5.45, -.75, 0), .55, .32, 24, .7, 1.1, "#8E4A2A", seed=8 + d)
    box((.09, 1.25, .09), stud, .02, loc=(d * 4.15, -.60, 6.55)); pipe([(d * 4.15, 0, 6.55), (d * 4.15 + .001, 0, 6.2), (d * 4.15 + .002, 0, 5.9)], .04, stud).location = (0, -.05, 0)
LAN = [lantern((d * 4.15, -1.15, 6.5), 1.25) for d in (-1, 1)]
LL = [hidden(light("POINT", (d * 4.15, -1.15, 4.95), (0, 0, 0), 1, "#FFAE4D", .28), True) for d in (-1, 1)]
rocks([(x, y, s) for x, y, s in zip(*(lambda q: (q.uniform(-8, 8, 60), q.uniform(-7, -.4, 60), .03 + .07 * q.random(60)))(np.random.default_rng(4))) if abs(x) > 2.6], mat("peb", "#6D777A", .4, coat=.6))
kit, ktail, khead = cat((-3.05, -1.75, 0), -.55, s=1.35)
dust = Dust(150, ((-6, -9, .2), (6, 4, 8)), mat("dust", "#FFE2B0", .5, 1.5), .016)


def leaf(side):
    """One half of the door, hinged at x = side * R. Returns the hinge."""
    e = empty((side * (R - .02), .35, 0))
    a = np.linspace(0, math.pi / 2, 30)
    pts = [(0, .03)] + [((R - .02) * math.cos(t), ZC + (R - .02) * math.sin(t)) for t in a] + [(0.012, .03)]
    pts = [(R - .02, .03)] + pts[1:]
    X = [(side * (x - (R - .02)), z) for x, z in pts]
    n = len(X)
    V = [(x, y, z) for y in (-.09, .09) for x, z in X]
    F = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]
    mesh("leaf", V, F, door, parent=e)
    for z in (1.15, 2.9, 4.65):                                                  # iron bands
        box((R - .16, .03, .10), stud, .01, loc=(-side * (R / 2), -.105, z), parent=e)
    V, F = [], []                                                                # all studs of a leaf in one mesh
    ico = [(math.cos(u) * math.cos(v), -abs(math.sin(v)), math.sin(u) * math.cos(v)) for v in (0, .6, 1.2) for u in np.linspace(0, 2 * math.pi, 10, endpoint=False)] + [(0, -1, 0)]

    def add(x, z, r):
        if x < .10 or z < .2 or (z > ZC and (x + .12) ** 2 + (z - ZC) ** 2 > (R - .14) ** 2) or x > R - .14:
            return
        b = len(V)
        V.extend((side * (x - (R - .02)) + r * q[0], -.10 + r * q[1], z + r * q[2]) for q in ico)
        for j in range(2):
            F.extend((b + j * 10 + i, b + j * 10 + (i + 1) % 10, b + j * 10 + 10 + (i + 1) % 10, b + j * 10 + 10 + i) for i in range(10))
        F.extend((b + 20 + i, b + 20 + (i + 1) % 10, b + 30) for i in range(10))
    for z in (.45, 1.15, 2.9, 4.65):
        for x in np.arange(.18, R, .22):
            add(x, z, .055)
    for cz in (2.02, 3.77, 5.6):                                                 # rosettes
        for r, m in ((.62, 18), (.36, 11), (.10, 4)):
            for t in np.linspace(0, 2 * math.pi, m, endpoint=False):
                add(R / 2 + r * math.cos(t), cz + r * math.sin(t), .042)
    mesh("studs", V, F, stud, True, parent=e)
    return e


L, Rr = leaf(-1), leaf(1)
bpy.ops.mesh.primitive_torus_add(major_radius=.24, minor_radius=.035, location=(-(R - .02) + .28, -.2, 2.9), rotation=(math.pi / 2, 0, 0)); o = bpy.context.object; o.data.materials.append(stud); o.parent = Rr
bpy.ops.mesh.primitive_torus_add(major_radius=.24, minor_radius=.035, location=((R - .02) - .28, -.2, 2.9), rotation=(math.pi / 2, 0, 0)); o = bpy.context.object; o.data.materials.append(stud); o.parent = L
snk, white = mat("snk", NEON, .3, .35, coat=1, vcol=True), mat("white", "#FFFFFF", .5, 1.2)
logo = snaker(3.5, snk, white, mat("eye", INK, .3), loc=(.05, 5.2, .55))
box((4.6, 1.6, .5), mat("plinth", "#1B2628", .6), .03, loc=(0, 5.2, .25))

man = Person("#20262B", "#15181B", hair="#0D0A08", kind="coat", shiny=.4)

sun = light("SPOT", (0, 15, 5.2), (0, -6, 2.0), 1, "#FFD08A", .55, 80)
inside = hidden(light("AREA", (0, 1.6, 6.2), (0, 5.2, 1.5), 1, "#FFF1D6", 2.5))
moon = hidden(light("AREA", (-7, -11, 8), (0, 0, 3), 1, "#7FB4FF", 6))
green = hidden(light("AREA", (4, -6, 1.2), (0, 0, 4), 1, NEON, 3))
sw = [strip(1, "#DCEBFF", .4, 9), strip(1, "#9FFFD2", .3, 9)]
for o in sw:
    o.visible_volume_scatter = False
fog((90, 66, 46), (0, 10, 22), .017, .5, "#FFF3E0")
cam = camera((0, -15, 1.4), (0, 0, 3.6), 30)
DAYS = [4.5, 5.6, 6.7, 7.8]                                                      # one push of the door for each day
SHUT = 21.0


def openness(t):
    a = 78 - 5 * ramp(t, .2, 4.4)
    for d in DAYS:
        a -= 7.5 * min(1, 1 - math.exp(-max(0, t - d) * 9)) if t > d else 0
    a -= 4 * ramp(t, 9, 15.5)                                                    # about 26 degrees left
    a = a - (a - 13) * ramp(t, 15.5, 19.8)
    return max(0.0, a * (1 - ramp(t, 20.3, SHUT) ** 2))


def frame(t):
    a = math.radians(openness(t))
    L.rotation_euler[2], Rr.rotation_euler[2] = a * -1, a                        # both leaves swing towards us
    jolt = sum(math.exp(-(t - d) * 6) * math.sin((t - d) * 42) for d in DAYS + [SHUT] if t > d) * .035
    if t < 4.5:
        x, y, z, tz, lens = key_at(t, [(0, (0, -17.0, 1.1, 4.35, 47)), (4.5, (0, -14.6, 1.1, 4.1, 47))]); tx = 0
    elif t < 9:
        x, y, z, tz, lens = key_at(t, [(4.5, (-3.6, -8.6, .8, 3.5, 32)), (9, (-2.6, -8.0, 1.0, 3.5, 32))]); tx = .1
    elif t < 15.5:
        x, y, z, tz, lens = key_at(t, [(9, (0, -11.5, 1.9, 4.3, 42)), (15.5, (0, -8.8, 1.9, 3.9, 42))]); tx = 0
    elif t < 21.6:
        x, y, z, tz, lens = key_at(t, [(15.5, (.9, -14.5, .9, 3.9, 46)), (21.6, (.3, -12.6, 1.0, 3.9, 46))]); tx = 0
    else:
        x, y, z, tz, lens = key_at(t, [(21.6, (0, -17.0, 1.6, 4.5, 46)), (25, (0, -16.2, 1.6, 4.5, 46))]); tx = 0
    cam.location = (x + jolt, y, z + jolt * .6); aim(cam, (tx + jolt, 0, tz)); cam.data.lens = lens
    # the person: stands and looks, then goes in before it is too late
    k = ramp(t, 16.2, 20.2) if t >= 15.5 else 0
    py = -6.2 + k * 10.2 if t >= 15.5 else (-6.5 if t < 4.5 else 60)
    moving = .004 < k < .999
    man.pose(0, py if k < .985 else 500, math.pi, (t - 16.2) * 7.6 if moving else 0, 1 if moving else 0)      # we see the back
    closed = ramp(t, SHUT - .06, SHUT + .02)
    dead = ramp(t, 24.55, 24.9)
    RIPPLE.default_value = t * .5; dust.move(t)
    swing = .10 * sum(math.exp(-(t - d) * .9) * math.sin((t - d) * 4.2) for d in DAYS + [SHUT] if t > d)        # each push of the door makes the lanterns swing
    for i, ((e, gl), o) in enumerate(zip(LAN, LL)):
        a_ = swing + .035 * math.sin(t * 1.3 + i * 2); e.rotation_euler = (a_ * .7, a_, 0); f_ = 1 + .10 * math.sin(t * 11 + i * 3) * math.sin(t * 4.3)
        o.location = Vector((-math.sin(a_) * 1.5, math.sin(a_ * .7) * 1.5, -1.5)) + e.location; gl.default_value = 6 * f_ * (1 - dead); o.data.energy = 210 * f_ * (1 - dead)
    ktail.rotation_euler = (0, 0, .5 * math.sin(t * 1.7)); khead.rotation_euler = (0, 0, .35 * math.sin(t * .6) + sum(.3 * math.exp(-(t - d) * 3) for d in DAYS if t > d))
    for i, o in enumerate(sw):                                                   # lamps that pass over the lacquer and the brass
        u = ((t - .2 - i * 1.9) / 3.8) % 1
        sweep(o, -9 + 18 * u, -7.5, 6.5 - i * 2.5, (-2.5 + 5 * u, 0, 3.6))
        o.data.energy = math.sin(math.pi * u) * (420 + 260 * closed) * (1 - dead)
    sun.data.energy = 15000 * (1 - .97 * closed) * (.96 + .04 * math.sin(t * 3))
    inside.data.energy = 520 * (1 - closed)
    moon.data.energy = 900 + 500 * closed * (1 - dead)
    green.data.energy = (20 + 170 * closed * ramp(t, SHUT + .5, SHUT + .7)) * (1 - dead)
    NE.default_value = (.25 + 2.6 * ramp(t, SHUT + .5, SHUT + .62)) * (1 - dead)


frames(sys.argv, frame, FPS)
