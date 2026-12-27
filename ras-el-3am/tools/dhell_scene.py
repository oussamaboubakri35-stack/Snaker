"""Video 3, "Edh-dhell": a small thing on a polished table and the big shadow that the right light gives it. Usage: see frames() in kit3d.py"""
import os
import sys
from decor import *

FPS, A = 30, [0, 5.4, 9.2, 13.0, 16.4, 20.6, 25.1]
s = new_scene(1080, 1920, int(sys.argv[2]), int(sys.argv[3]), .3)
quick(int(os.environ.get("THREADS", 4)))
world("#20160E", .35)
bone, neon, red, ink = mat("bone", BONE, .18, coat=1), mat("neon", NEON, .25, .35, coat=1), mat("red", RED, .25, coat=1), mat("ink", INK, .3, coat=1)
wood, brown, gold, warm = textured("woodo", "wood", (1.2, .3), "zx", .35, .6, .3, .01)[0], mat("coffee", "#2A1309", .08, coat=1), mat("gold", "#E0A640", .18, metal=1), mat("winw", "#FFC46B", .4, 4)
NEO = neon.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]


# ---- the things, about 1 unit tall, standing on z = 0
def cup():
    e = empty()
    lathe([(.001, 0), (.34, 0), (.64, .08), (.62, .10), (.30, .04), (.001, .04)], bone, 48, parent=e)
    lathe([(.001, .05), (.22, .05), (.30, .10), (.41, .45), (.45, .88), (.43, .90), (.41, .88), (.36, .45), (.26, .16), (.001, .14)], bone, 48, parent=e)
    lathe([(.001, .78), (.40, .78)], brown, 40, parent=e)
    for z, r in ((.80, .447), (.74, .441)):                                       # painted rings, foam, spoon, sugar
        lathe([(r, z - .012), (r + .004, z), (r, z + .012)], neon, 48, parent=e)
    lathe([(.001, .786), (.16, .786), (.17, .782)], mat("foam", "#D9A66B", .5), 28, loc=(.05, -.06, 0), parent=e)
    sp = empty((-.02, -.50, .115), e); sp.rotation_euler = (0, .05, .25); pipe(np.c_[np.linspace(-.42, .12, 8), np.zeros(8), .02 * np.sin(np.linspace(0, 3, 8))], .013, gold, 10, parent=sp); ball(.07, gold, (.17, 0, .0), (1.4, .9, .35), sp, 16)
    for x, y, q in ((-.44, .10, .3), (-.40, .24, .9)):
        box((.10, .10, .08), mat("sugar", "#FFFFFF", .7), .008, loc=(x, y, .13), rot=(0, 0, q), parent=e)
    a = np.linspace(-1.75, 1.75, 22)
    pipe(np.c_[.41 + .24 * np.cos(a) * 1.1, 0 * a, .53 + .23 * np.sin(a)], .05, bone, parent=e)
    box((.17, .05, .17), neon, .012, loc=(0, -.425, .52), rot=(-.16, math.pi / 4, 0), parent=e)
    return e


def crown():
    e = empty(); n = 60; r = .40; V, F = [], []
    for rr in (r, r - .035):
        for z in (0, 1):
            for i in range(n):
                q = i / n * 2 * math.pi; k = abs(((i / n * 6) % 1) - .5) * 2
                h = 0 if z == 0 else .20 + .36 * k
                V.append(((rr + .14 * h) * math.cos(q), (rr + .14 * h) * math.sin(q), h))
    for i in range(n):
        j = (i + 1) % n
        F += [(i, j, n + j, n + i), (2 * n + j, 2 * n + i, 3 * n + i, 3 * n + j), (n + i, n + j, 3 * n + j, 3 * n + i), (j, i, 2 * n + i, 2 * n + j)]
    mesh("crown", V, F, gold, parent=e)
    for i in range(6):
        q = i / 6 * 2 * math.pi; ball(.055, gold, ((r + .09) * math.cos(q), (r + .09) * math.sin(q), .60), parent=e, seg=16)
    return e


def flat_crown():
    """Cut-out used only for the shadow: three clear points."""
    e = empty(); P = [(-.44, 0), (.44, 0), (.60, .56), (.24, .27), (0, .70), (-.24, .27), (-.60, .56)]; n = len(P)
    mesh("fc", [(x, -.03, z) for x, z in P] + [(x, .03, z) for x, z in P], [(0, 1, 3), (1, 2, 3), (0, 3, 5), (3, 4, 5), (0, 5, 6)] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], gold, parent=e)
    for x, z in ((-.60, .60), (0, .75), (.60, .60)):
        ball(.075, gold, (x, 0, z), parent=e, seg=18)
    return e


def shoe():
    e = empty(); n = 26; X = np.linspace(0, 1, 34)
    ip = lambda x, P: np.interp(x, *zip(*P))
    width = lambda x: ip(x, [(0, .10), (.03, .17), (.12, .235), (.35, .22), (.55, .25), (.72, .285), (.88, .23), (.96, .15), (1, .07)])
    top = lambda x: ip(x, [(0, .30), (.03, .62), (.10, .72), (.17, .70), (.30, .64), (.40, .56), (.55, .40), (.70, .29), (.85, .22), (.95, .16), (1, .09)])
    V, F = [], []
    for x in X:                                                                 # upper: rounded sections from the heel to the toe
        a = np.linspace(0, math.pi, n); w, h = width(x), top(x)
        V += [((x - .5) * 1.75, -w * np.sign(np.cos(q)) * abs(np.cos(q)) ** .75, .14 + h * abs(np.sin(q)) ** .8) for q in a]
    for i in range(len(X) - 1):
        F += [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for j in range(n - 1)]
    F += [tuple(range(n)), tuple(range(len(V) - n, len(V)))]
    mesh("upper", V, F, bone, True, parent=e)
    V, F, m = [], [], 2 * len(X)                                                # sole
    for z, k in ((0, .98), (.03, 1.10), (.17, 1.12), (.20, 1.02)):
        V += [((x - .5) * 1.82, -width(x) * k, z + .06 * max(0, x - .8)) for x in X] + [((x - .5) * 1.82, width(x) * k, z + .06 * max(0, x - .8)) for x in X[::-1]]
    for q in range(3):
        F += [(q * m + i, q * m + (i + 1) % m, (q + 1) * m + (i + 1) % m, (q + 1) * m + i) for i in range(m)]
    mesh("sole", V, F + [tuple(range(m)), tuple(range(3 * m, 4 * m))], neon, parent=e)
    ball(.17, ink, (-.52, 0, .815), (1.35, .85, .22), e)                         # opening
    for i in range(5):
        x = .33 + i * .065; box((.035, .24, .03), red, .01, loc=((x - .5) * 1.75, 0, .16 + top(x)), rot=(0, .62, .35 * (-1) ** i), parent=e)
        for d in (-1, 1):
            ball(.020, gold, ((x - .5) * 1.75, d * .125, .135 + top(x)), (1, 1, .6), e, 10)
    for d in (-1, 1):                                                           # stitches, ridges of the sole, heel patch
        for i in range(22):
            x = .10 + i * .038; box((.034, .012, .010), red, 0, loc=((x - .5) * 1.75, d * (width(x) + .004), .235), parent=e)
        for i in range(17):
            x = .06 + i * .052; box((.018, .02, .10), bone, 0, loc=((x - .5) * 1.82, d * width(x) * 1.105, .10), parent=e)
    box((.05, .20, .30), red, .02, loc=(-.86, 0, .52), rot=(0, .07, 0), parent=e); ball(.10, bone, (-.30, 0, .84), (1.1, 1.3, .55), e, 16)
    box((.16, .05, .16), neon, .012, loc=(-.06, -.225, .40), rot=(-.25, math.pi / 4, 0), parent=e)
    return e


def wing(side=1):
    e = empty()
    for i in range(6):
        L, q = 1.25 - i * .13, 1.12 - i * .27
        o = ball(.5, bone, (0, 0, 0), (L, .05, .19), e, 20); o.rotation_euler = (0, q, 0)
        o.location = (-math.cos(q) * L * .42, 0, math.sin(q) * L * .42)
    return e


def house():
    e = empty(); box((1.0, .8, .56), bone, .02, loc=(0, 0, .28), parent=e)
    V = [(-.6, -.48, .54), (.6, -.48, .54), (.6, .48, .54), (-.6, .48, .54), (-.6, 0, 1.0), (.6, 0, 1.0)]
    V = [(y * 1.25, x * .8, z) for x, y, z in V]                                 # gable towards us
    mesh("roof", V, [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)], red, parent=e)
    box((.14, .14, .34), bone, .01, loc=(.30, .1, .92), parent=e); box((.2, .04, .34), wood, .01, loc=(0, -.41, .17), parent=e)
    for x in (-.32, .32):
        box((.18, .03, .18), warm, .01, loc=(x, -.40, .32), parent=e)
    for x in (-.32, .32):                                                        # window frames, sills, bushes, path, knob
        box((.22, .02, .025), wood, 0, loc=(x, -.415, .42), parent=e); box((.24, .06, .025), wood, 0, loc=(x, -.42, .215), parent=e); box((.02, .02, .19), wood, 0, loc=(x, -.417, .32), parent=e); box((.19, .02, .02), wood, 0, loc=(x, -.417, .32), parent=e)
        for q in (-.08, .06):
            ball(.09, mat("bush", "#2F8F4E", .7), (x + q, -.49, .06), (1, .8, .9), e, 14)
    box((.24, .30, .02), mat("path", "#B9AFA0", .8), 0, loc=(0, -.54, .01), parent=e); ball(.013, gold, (.06, -.435, .17), parent=e, seg=8); box((.28, .10, .04), bone, .005, loc=(0, -.44, .02), parent=e)
    for i in range(7):                                                          # rows of roof tiles
        for d in (-1, 1):
            k_ = (i + .5) / 7; box((.02, .98, .02), mat("tile", "#B8322C", .5), .004, loc=(d * .60 * (1 - k_), 0, .555 + .46 * k_), rot=(0, d * .66, 0), parent=e)
    box((.13, .04, .13), neon, .01, loc=(0, -.50, .72), rot=(0, math.pi / 4, 0), parent=e)
    return e


def castle():
    e = empty(); box((1.1, .4, .62), bone, 0, loc=(0, 0, .31), parent=e)
    for i in range(5):
        box((.12, .4, .12), bone, 0, loc=(-.44 + i * .22, 0, .68), parent=e)
    for x, r, h in ((-.62, .19, .86), (.62, .19, .86), (0, .22, 1.12)):
        lathe([(.001, 0), (r, 0), (r, h), (r * 1.25, h + .02), (r * 1.25, h + .08), (.001, h + .55)], bone, 24, loc=(x, 0, 0), parent=e)
        box((.02, .02, .3), bone, 0, loc=(x, 0, h + .65), parent=e)
        mesh("flag", [(x, 0, h + .80), (x + .26, 0, h + .72), (x, 0, h + .64)], [(0, 1, 2)], red, parent=e)
    return e


def dia(h=.62):
    e = empty(); o = box((h * .707,) * 3, mat("white", "#FFFFFF", .15, .9, coat=1), .02, loc=(0, 0, h / 2), rot=(0, math.pi / 4, 0), parent=e); o.scale = (1, .35, 1)
    return e


def grp(*parts):
    e = empty()
    for p in parts:
        p.parent = e
    return e


# ---- room: plaster wall, polished table
plaster = mat("plaster", "#D9B483", .85); nt = plaster.node_tree
tex, bmp = nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeBump"); tex.inputs["Scale"].default_value = 9; bmp.inputs["Strength"].default_value = .25; bmp.inputs["Distance"].default_value = .05
nt.links.new(tex.outputs[0], bmp.inputs["Height"]); nt.links.new(bmp.outputs[0], nt.nodes["Principled BSDF"].inputs["Normal"])
WY = 4.0
wall = mesh("wall", [(-14, WY, -5), (14, WY, -5), (14, WY, 14), (-14, WY, 14)], [(0, 1, 2, 3)], plaster)
tm = textured("table", "wood", (5.2, 1.3), "xy", .24, 1, .25, .012)[0]; tm.node_tree.nodes["Principled BSDF"].inputs["Coat Roughness"].default_value = .06
table = box((16, 3.6, .3), tm, .06, loc=(0, .1, -.15))
edge = box((16, .03, .26), textured("edge", "wood", (5.2, 1.3), "xz", .24, 1, .25, .012)[0], .01, loc=(0, -1.71, -.15))
panel = box((16, .2, 6), textured("panel", "wood", (5.2, 1.3), "xz", .3, 1, .3, .012, tint="#9A7A60")[0], .02, loc=(0, -1.45, -3.3))
for z in (-.95, -2.3):
    box((16, .06, .05), gold, .01, loc=(0, -1.57, z))

# a desk around it: lamp, books, plant, pencils
desk = empty((-2.62, 1.05, 0)); blk = mat("lampm", "#13523A", .22, coat=1); lathe([(.001, 0), (.34, 0), (.34, .05), (.05, .08), (.001, .08)], blk, 36, parent=desk)
pipe([(0, 0, .06), (-.10, 0, .5), (-.16, 0, 1.0), (.02, 0, 1.42), (.22, 0, 1.62)], .028, gold, 12, parent=desk); ball(.06, gold, (-.16, 0, 1.0), parent=desk, seg=14)
dh = empty((.26, 0, 1.64), desk); dh.rotation_euler = (.5, -.55, 0); lathe([(.03, .14), (.09, .12), (.13, .02), (.27, -.24), (.255, -.24), (.12, 0), (.001, .02)], blk, 36, parent=dh); bulb = mat("bulb", "#FFE0A8", .4, 6); ball(.09, bulb, (0, 0, -.13), parent=dh, seg=16); BULB = bulb.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
shelf = empty((2.45, 1.15, 0))
for i, (w_, d_, h_, c_, r_) in enumerate(((1.0, .72, .13, "#1F5F9A", .10), (.92, .66, .10, "#E9E3D3", -.08), (.84, .62, .15, "#B3202A", .16))):
    z_ = (0, .13, .23)[i]; b_ = empty((0, 0, z_), shelf); b_.rotation_euler = (0, 0, r_); box((w_, d_, h_), mat(f"bk{i}", c_, .35, coat=.5), .015, loc=(0, 0, h_ / 2), parent=b_); box((w_ - .03, d_, h_ - .04), mat("pages", "#EFE8D6", .8), 0, loc=(.02, -.012, h_ / 2), parent=b_)
plant = pot((2.45, 1.15, .38), .34, .19, 22, .75, .72, "#D9D2C2", 11)
stuffy = [desk, shelf, plant]
small = {k: f() for k, f in (("cup", cup), ("shoe", shoe), ("house", house), ("dia", dia))}
sh_cup, sh_crown, sh_shoe, w1, w2, sh_house, sh_castle = cup(), flat_crown(), shoe(), wing(), wing(), house(), castle()
logo = snaker(1, bone, bone, bone)
sc_cup, sc_shoe, sc_home, sc_castle, sc_logo = grp(sh_cup, sh_crown), grp(sh_shoe, w1, w2), grp(sh_house), grp(sh_castle), grp(logo)
casters = [sc_cup, sc_shoe, sc_home, sc_castle, sc_logo]
for c in casters:
    ghosted(c)

L0, M = Vector((0, -6.5, 1.5)), 3.0                                              # projector at rest, and how much it enlarges
proj = light("SPOT", L0, (0, WY, 3.3), 1, "#FFE0B0", .075, 58, .5)
point = box((.364, .05, .364), mat("pt", "#FFFFFF", .3, 6), .01, loc=(0, 500, 0), rot=(0, math.pi / 4, 0))     # the white keyframe inside the logo

key_l = light("SPOT", (-4.6, -3.0, 5.0), (0, 0, .4), 1, "#FFDCA8", 1.1, 52, .9)
rim = hidden(light("AREA", (3.0, 2.6, 2.6), (0, 0, .5), 1, "#FFB765", 1.2)); cool = hidden(light("AREA", (-5, 2.4, 3), (0, 0, .4), 1, "#7FA6FF", 1.6))
sw = [strip(1, "#FFF1DA", .30, 5), strip(1, "#9FFFD2", .20, 5)]
dust = Dust(110, ((-3.2, -4, .2), (3.2, 1.6, 6)), mat("dust", "#FFE2B0", .5, .25), .011)
stuff = [table, panel, edge, *small.values(), *stuffy, dust.o]
bpy.context.view_layer.update()
only(proj, [wall], casters)
for o in (key_l, rim, cool, *sw):
    only(o, stuff)
cam = camera((0, -9, 2.2), (0, 0, 2.6), 59)


def put(root, X, Z, size, spin=0, show=True):
    """Place a caster so that its shadow stands at (X, Z) on the wall, `size` units per unit of the thing."""
    root.location = L0 + (Vector((X, WY, Z)) - L0) / M if show else (0, 500, 0)
    root.scale = (max(1e-3, size / M),) * 3; root.rotation_euler = (0, 0, spin)


def bounce(t, a, d):
    k = min(1, max(0, (t - a) / d))
    return (k / .55) ** 2 if k < .55 else 1 - .16 * math.sin((k - .55) / .45 * math.pi) * (1 - k)


def flap(t, a, base, amp=.45):
    w = max(1e-3, back(t, a, .4)) if t > a else 1e-3
    f = math.sin((t - a) * 11)
    for o, k, x in ((w1, 1.25, -.60), (w2, 1.0, -.42)):
        o.location, o.scale, o.rotation_euler = (x, 0, .60), (base * w * k,) * 3, (0, amp * f + (-.12 if k > 1.1 else .30), 0)


def frame(t):
    i = max(k for k in range(6) if t >= A[k]); q = t - A[i]
    dead = 1.0
    if i == 3:
        dead = 1 - ramp(t, 13, 13.08) if t < 14.5 else ramp(t, 14.5, 14.62)
    dead *= 1 - .8 * ramp(t, 24.85, 25)
    sway = .16 * math.sin(t * 1.15)
    green = ramp(t, A[4] + 1.9, A[4] + 2.2) * (i == 4)
    for c in casters:
        put(c, 0, 0, 1, show=False)
    pick = {0: ["cup"], 1: ["shoe"], 2: ["house"], 3: ["cup"], 4: ["dia"], 5: ["cup", "shoe", "house"]}[i]
    for k, o in small.items():
        o.location = (0, 500, 0)
        if k in pick:
            j = pick.index(k); three = len(pick) == 3
            o.location = ((j - 1) * 1.55 if three else 0, -.35, 0)
            pop = .75 + .25 * back(q, j * .08, .35) if i else 1
            o.scale = ((.98 if three else 1.30) * pop,) * 3
            o.rotation_euler = (0, 0, .35 * math.sin(t * .9 + j) if k != "dia" else t * 1.1)
    Z0 = .75
    sh_crown.location, sh_crown.rotation_euler, sh_crown.scale = (0, 0, .86), (0, .10, 0), (1.12,) * 3
    if i in (0, 3):
        on = i == 0 or t > 14.5
        k = 1 if i == 0 else .6 + .4 * back(t, 14.5, .4)
        put(sc_cup, -.25, Z0, 2.62 * k, .25 * math.sin(t * .7), on)
        c = bounce(t, 1.5, .62) if i == 0 else 1
        sh_crown.location = (0, 0, .86 + 2.6 * (1 - c)); sh_crown.rotation_euler = (0, .10 + .4 * (1 - c), 0)
    elif i == 1:
        up = 1.0 * ramp(q, 1.5, 3.6)
        put(sc_shoe, .1, Z0 + .1 + up, 2.75 * (.62 + .38 * back(q, 0, .5)), .12 * math.sin(t))
        flap(t, A[1] + 1.0, 1.0)
    elif i == 2:                                                                  # the house turns on itself and comes back as a castle
        u = ramp(q, .75, 1.45); put(sc_home if u < .5 else sc_castle, 0, Z0, (3.5 if u < .5 else 2.65) * (.62 + .38 * back(q, 0, .5)), math.pi * u + .12 * math.sin(t))
    elif i == 4:
        u = ramp(q, .5, 2.0); put(sc_logo, .1, Z0 + .15, 4.4 * (.35 + .65 * u), (1 - u) * 2.5 * math.pi + .10 * math.sin(t) * u, q > .5)
    else:
        k = .6 + .4 * back(q, 0, .5)
        put(sc_cup, -2.55, Z0, 1.40 * k, .2 * math.sin(t)); put(sc_castle, 2.6, Z0, 1.30 * k, .2 * math.sin(t * .8)); put(sc_shoe, .45, Z0 + 1.2 + .15 * math.sin(t * 2), 1.30 * k, .1 * math.sin(t))
        flap(t, A[5] - 1, 1.0)
    proj.location = L0 + Vector((sway, 0, .05 * math.sin(t * .8))); aim(proj, (-sway * .6, WY, 3.1))
    w, g = np.array(lin("#FFE0B0")), np.array(lin(NEON))
    proj.data.color = tuple(w + (g - w) * .9 * green)
    proj.data.shadow_soft_size = .075 - .05 * (i == 4)
    kp = back(t, A[4] + 1.95, .35) if i == 4 and t > A[4] + 1.95 else 0
    point.location = (.1 - .546 - 2 * sway, WY - .06, .90 + 2.094 - .1 * math.sin(t * .8)) if kp else (0, 500, 0); point.scale = (max(1e-3, kp),) * 3
    proj.data.energy = 5200 * dead * (1 + .03 * math.sin(t * 23)) * (1 + 1.1 * green)
    key_l.data.energy = 2900 * dead + 10; rim.data.energy = 110 * dead; cool.data.energy = 40
    key_l.location.x = -4.6 + 1.3 * math.sin(t * .6); aim(key_l, (0, 0, .4))
    NEO.default_value = .35 + .3 * green + .8 * (1 - dead)
    dust.move(t); BULB.default_value = 7 * dead
    for n, o in enumerate(sw):                                                    # highlights that travel over the thing and the table
        u = ((t - .3 - n * 1.3) / 2.6) % 1
        sweep(o, -5 + 10 * u, -4.2, 3.0 + n, (-1.2 + 2.4 * u, 0, .5)); o.data.energy = 120 * math.sin(math.pi * u) * (.15 + .85 * dead)
    c = [lambda: key_at(t, [(0, (-.5, -9.4, 2.0, 0, 2.55, 59)), (5.4, (.5, -8.7, 2.1, 0, 2.5, 59))]),
         lambda: key_at(t, [(A[1], (2.2, -8.8, 1.5, .1, 2.6, 58)), (A[2], (1.2, -8.9, 1.7, 0, 2.7, 58))]),
         lambda: key_at(t, [(A[2], (-2.3, -8.8, 1.7, -.1, 2.55, 58)), (A[3], (-1.1, -9.0, 1.9, 0, 2.55, 58))]),
         lambda: key_at(t, [(A[3], (0, -8.2, 1.6, 0, 2.35, 58)), (A[4], (0, -9.2, 2.0, 0, 2.55, 58))]),
         lambda: key_at(t, [(A[4], (1.0, -8.3, 1.3, 0, 2.4, 57)), (A[5], (-.5, -9.3, 1.8, 0, 2.65, 57))]),
         lambda: key_at(t, [(A[5], (0, -9.0, 2.2, 0, 2.6, 57)), (25, (-.5, -9.5, 2.0, 0, 2.6, 59))])][i]()
    cam.location = c[:3]; aim(cam, (c[3], 0, c[4])); cam.data.lens = c[5]


frames(sys.argv, frame, FPS)
