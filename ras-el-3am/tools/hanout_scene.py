"""Video 2, "El 7anout": people pass a dark shop on a wet street until its sign lights up. Usage: see frames() in kit3d.py"""
import os
import sys
from decor import *

FPS, ON = 30, 11.6
s = new_scene(1080, 1920, int(sys.argv[2]), int(sys.argv[3]), .35)
quick(int(os.environ.get("THREADS", 4)))
world("#141C30", .55)
stucco, dark, blue = rough_up(mat("stucco", "#D8CCB8", .8), 5, .4, .05), mat("dark", "#14181C", .35, coat=.4), textured("blue", "wood", (2.4, .6), "zx", .28, 1, .3, .015, flat="#1F66AD")[0]
brass, white, red = mat("brass", "#D9A441", .2, metal=1), mat("white", BONE, .5, coat=.3), mat("red", RED, .4, coat=.6)
FLOOR, RIPPLE = textured("street", "cobbles", 3.4, "xy", .45, bump=.6, dist=.05, tint="#A8B2C4", wet=(.60, 1.7))
mesh("street", [(-60, -40, 0), (60, -40, 0), (60, 1.2, 0), (-60, 1.2, 0)], [(0, 1, 2, 3)], FLOOR)
box((60, 3.2, .16), textured("kerb", "stone", 2.4, "xy", .4, .5, .3)[0], .03, loc=(0, .85, .08))

# ---- the shop: 5.6 wide, front at y = .6
W, FY = 5.6, .6
for x, w in ((-W / 2 + .2, .4), (W / 2 - .2, .4), (.72, .22)):
    box((w, .4, 3.4), stucco, .03, loc=(x, FY + .2, 1.7))
box((W, .4, 1.9), stucco, .03, loc=(0, FY + .2, 4.3))
box((3.0, .4, .78), textured("zel", "zellige", .39, "xz", .16, 1, .5, .015)[0], .02, loc=(-.89, FY + .2, .39))
for x in (-W / 2 + .2, W / 2 - .2, .72):                                        # tiled feet of the pillars
    box((.44 if abs(x) > 1 else .26, .46, .86), textured("zel3", "zellige", .43, "xz", .16, 1, .5, .015)[0], .01, loc=(x, FY + .2, .43)); box((.50 if abs(x) > 1 else .32, .52, .08), stucco, .02, loc=(x, FY + .2, .90))
pot((-2.72, .05, .16), .52, .27, 26, .7, 1.05, seed=1); pot((2.74, .05, .16), .62, .30, 28, .6, 1.25, seed=2); pot((3.45, .2, .16), .42, .24, 20, .8, .8, "#8E4A2A", seed=3)
crate((-1.95, .08, .16), "#F08A1D", 1, .06); crate((-1.22, .05, .16), "#F2C927", 2, -.05); crate((-1.58, .12, .50), "#D8362F", 3, .03)
kit, ktail, khead = cat((.38, -.22, .16), 2.7, "#D9D2C6")
bo = empty((3.3, -.45, .16)); bo.rotation_euler = (0, 0, -.35)                   # chalk board
for d in (-1, 1):
    b_ = empty((0, d * .16, 0), bo); b_.rotation_euler = (d * .20, 0, 0); box((.62, .04, .92), mat("bfr", "#7A4B26", .5), .01, loc=(0, 0, .48), parent=b_); box((.52, .045, .76), mat("chalk", "#1C2422", .8), 0, loc=(0, -.004 if d < 0 else 0, .50), parent=b_)
b_ = empty((0, -.16, 0), bo); b_.rotation_euler = (-.20, 0, 0); text("2027", .24, mat("ck", BONE, .9), .004, 0, loc=(0, -.035, .58), parent=b_); box((.16, .01, .16), mat("ckn", NEON, .8, .3), 0, loc=(0, -.03, .38), rot=(0, math.pi / 4, 0), parent=b_)
box((W + .5, .75, .18), stucco, .03, loc=(0, FY + .1, 5.3))
for x in (-W / 2 - 5.2, W / 2 + 5.2):                                           # the neighbours, closed
    h = 4.2 if x < 0 else 6.0
    box((10, 3, h), mat("n", "#5C5A5E", .85), .03, loc=(x, FY + 1.9, h / 2))
    for i in (-1, 1):
        box((1.6, .06, 2.3), mat("shut", "#2F353B", .4, metal=.6), .01, loc=(x + i * 2.4 - math.copysign(1.4, x) * 0, FY + .37, 1.35))
        for z in np.arange(.35, 2.45, .16):
            box((1.6, .05, .03), dark, 0, loc=(x + i * 2.4, FY + .33, z))
glass = mat("glass", "#DDEBFF", .03, coat=1); g = glass.node_tree.nodes["Principled BSDF"].inputs; g["Alpha"].default_value = .16
mesh("window", [(-2.4, FY + .06, .78), (.61, FY + .06, .78), (.61, FY + .06, 3.0), (-2.4, FY + .06, 3.0)], [(0, 1, 2, 3)], glass)
box((.05, .08, 2.3), blue, 0, loc=(-.9, FY + .06, 1.9)); box((3.1, .10, .07), blue, .01, loc=(-.89, FY + .05, .80))
door = empty((2.38, FY + .12, 0)); box((1.55, .07, 2.7), blue, .02, loc=(-.78, 0, 1.40), parent=door)
box((1.05, .09, 1.65), mat("dglass", "#FFD9A0", .1, coat=1), .01, loc=(-.78, 0, 1.75), parent=door); box((.05, .14, .5), brass, .02, loc=(-1.40, -.07, 1.35), parent=door)
DG = bpy.data.materials["dglass"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
# inside: warm wall, shelves and things for sale
back, BK = mat("inside", "#FFC078", .8, 1), None; BK = back.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
mesh("back", [(-2.5, 3.2, 0), (2.5, 3.2, 0), (2.5, 3.2, 3.6), (-2.5, 3.2, 3.6)], [(0, 1, 2, 3)], back)
for z in (1.35, 2.15):
    box((2.8, .5, .05), mat("shelf", "#6B4322", .5), .01, loc=(-.9, 2.3, z))
cols = [mat("p%d" % i, c, .25, coat=1) for i, c in enumerate((NEON, RED, BONE, "#F2B705", "#3F8CFF"))]
for k in range(16):
    z, x = (1.38, 2.18)[k % 2], -2.1 + (k // 2) * .34
    m = cols[(k * 3) % 5]
    if k % 3:
        lathe([(.001, 0), (.10, 0), (.10, .28), (.045, .36), (.045, .44), (.001, .44)], m, 20, loc=(x, 2.2, z))
    else:
        box((.24, .24, .30), m, .02, loc=(x, 2.2, z + .15))
for k in range(5):
    ball(.17, cols[(k * 2) % 5], (-2.05 + k * .58, FY + .62, .97))
# striped awning
n = 10
for i in range(n):
    x0, x1 = -2.95 + i * .59, -2.95 + (i + 1) * .59
    m = white if i % 2 else red
    V = [(x0, FY - .02, 3.62), (x1, FY - .02, 3.62), (x1, FY - 1.15, 3.02), (x0, FY - 1.15, 3.02)]
    a = np.linspace(0, math.pi, 12)
    V += [(x0 + .295 - .295 * math.cos(t), FY - 1.16, 3.0 - .24 * math.sin(t) - .04) for t in a]
    mesh("aw", V, [(0, 1, 2, 3), (3, 2) + tuple(range(15, 3, -1))], m)
# the sign
box((4.7, .16, 1.22), dark, .03, loc=(0, FY - .08, 4.42))
tube = mat("tube", "#46534D", .35, 1); TB = tube.node_tree.nodes["Principled BSDF"].inputs
text("7ANOUTEK", 1.02, tube, .10, .004, space=1.14, loc=(0, FY - .24, 4.05))
for q in ((4.45, .05, .05, 0, 4.95), (4.45, .05, .05, 0, 3.89), (.05, .05, 1.10, -2.2, 4.42), (.05, .05, 1.10, 2.2, 4.42)):
    box(q[:3], tube, .02, loc=(q[3], FY - .2, q[4]))
# the town behind: roofs, a dome, a few lit windows
rnd = np.random.default_rng(7)
town, win = mat("town", "#232B3D", .9), mat("win", "#FFC27A", .6, 2.2)
for x, w, h in ((-9, 4, 8.2), (-5.2, 3.4, 10.4), (-1.6, 3.6, 8.8), (2.2, 3.2, 11.2), (5.6, 3.6, 9.2), (9.6, 4.2, 10.6)):
    box((w, 3, h), town, 0, loc=(x, 12, h / 2))
    for i in range(5):
        if rnd.random() < .75:
            box((.32, .05, .46), win, 0, loc=(x + rnd.uniform(-w / 2 + .4, w / 2 - .4), 10.47, h - rnd.uniform(.7, 3.0)))
ball(1.5, town, (-1.6, 12, 8.8)); lathe([(.001, 0), (.05, 0), (.02, .9), (.001, .92)], brass, 10, loc=(-1.6, 12, 10.25))
GAR = garland((-3.9, -.55, 5.42), (3.5, -.4, 6.1), .55, 15, ("#FFC46B", "#FFE3B0")) + garland((3.5, -.4, 6.1), (9, -.6, 5.6), .5, 10, ("#FFC46B",))
box((.07, .07, 6.2), dark, .02, loc=(3.5, -.4, 3.1))
for x, z in ((-5.3, 2.9), (4.9, 3.6), (4.9, 4.9)):                                 # neighbours: shutters over small windows
    box((.95, .08, .95), blue, .01, loc=(x, FY + .36, z)); box((.05, .1, .95), dark, 0, loc=(x, FY + .33, z)); box((1.1, .16, .07), stucco, .01, loc=(x, FY + .32, z - .52))
dust = Dust(90, ((-5, -7, .3), (5, 1, 6)), mat("dust", "#FFE2B0", .5, 1.2), .012)
# street lamp, left
box((.09, .09, 5.4), dark, .03, loc=(-3.9, -.5, 2.7)); box((.9, .09, .09), dark, .03, loc=(-3.5, -.5, 5.4)); lathe([(.001, .16), (.07, .16), (.24, 0), (.001, 0)], dark, 24, loc=(-3.1, -.5, 5.2)); ball(.10, mat("bulb", "#FFC27A", .4, 14), (-3.1, -.5, 5.19))

lamp = light("SPOT", (-3.1, -.5, 5.1), (-2.6, -1.2, 0), 420, "#FFB765", .45, 105, .8)
moon = hidden(light("AREA", (7, -9, 11), (0, 0, 2), 1, "#7FA6FF", 7))
backg = hidden(light("AREA", (0, 5.5, 8.5), (0, -3, 0), 1, "#8FB2FF", 6))
warm = hidden(light("AREA", (-.6, 2.2, 3.1), (-.6, 0, .6), 1, "#FFC07A", 2.2))
spill = hidden(light("AREA", (-.6, FY - .2, 1.9), (-.8, -4, 0), 1, "#FFB45C", 2.2))
neon = [hidden(light("AREA", (x, FY - .75, 4.4), (x * 1.3, -5, .6), 1, NEON, 1.4)) for x in (-1.5, 1.5)]
car = [light("SPOT", (0, -8, .8), (0, 0, 1), 1, "#FFF0D0", .35, 34, .8) for _ in (0, 1)]
sw = strip(1, "#E8FFF4", .5, 8)
flash = hidden(light("POINT", (0, 0, 2), (0, 0, 0), 0, "#EAF4FF", .06))
FLASH = [13.1, 14.3, 15.2, 18.3, 19.1, 21.3, 22.7, 23.6]
CARS = [(.55, 1), (2.7, -1), (5.4, -1), (7.0, 1), (8.9, 1), (10.2, -1)]                                          # headlights passing: time at the middle, direction
cam = camera((0, -13, 1.7), (0, 0, 2.7), 34)

# people: start, speed (units a second, the sign is the direction), lane y, look, and where they stop (None walks on)
C = ["#C8452F", "#2F6FB5", "#E0A32E", "#3F8F5F", "#8A4FB0", "#D9D2C2", "#30343C", "#D46A8C"]
SK = ["#C98F68", "#A9714B", "#E3B08C"]
L = [(-1.6, 1.05, -1.6, "coat bag", .98, (-1.9, 0)), (-1.0, -1.15, -2.3, "hat coat", 1.03, (2.0, 1)), (.2, -.95, -1.3, "skirt bun", .93, (1.0, 0)), (1.2, 1.1, -2.6, "phone pack", 1.0, None), (2.3, -1.05, -1.7, "chechia", 1.0, None), (3.3, 1.2, -1.5, "pack long", .82, None), (4.4, -1.1, -2.4, "scarf skirt bag", .97, None), (5.4, 1.0, -1.6, "coat", 1.05, None), (6.4, -1.15, -2.7, "phone bun", .95, None),
     (7.9, 1.1, -1.9, "hat", 1.0, (-.9, 1)), (8.6, -1.05, -1.5, "scarf skirt", .95, (1.75, 0)), (9.6, 1.15, -2.7, "pack", 1.02, (-2.3, 1)), (10.2, -1.2, -2.2, "bun coat", .96, (2.9, 0)), (11.8, 1.9, -3.1, "pack", .84, (.1, 1)), (12.2, -1.8, -3.3, "chechia coat", 1.04, (1.35, 0)), (12.8, 2.0, -3.5, "skirt long bag", .95, (-1.35, 1))]
P = [Person(C[i * 3 % 8], ["#1A1F24", "#2B3A55", "#3A2C22"][i % 3], SK[i % 3], ["#17110D", "#3A2314", "#0D0A08"][i * 2 % 3], q[3], q[4]) for i, q in enumerate(L)]
L = [(q[0] - 2.4 if i < 9 else q[0], *q[1:]) for i, q in enumerate(L)]
X0 = 5.6


def people(t):
    for i, (p, (t0, v, y, kind, size, stop)) in enumerate(zip(P, L)):
        if stop and t0 + 2 * X0 / abs(v) < ON and t > ON - 1.2:                   # already gone by: they hear about it and come back
            t0, v = ON - .3 - .25 * i, v * 1.9
        x = -math.copysign(X0, v) + v * (t - t0)
        turn, walk, wave = math.copysign(math.pi / 2, v), 1.0, 0.0             # walking right means facing +x
        if stop and t > ON - .2:
            goal = stop[0]
            ts = t0 + (goal + math.copysign(X0, v)) / v                          # when they would be there
            ta = ON + .15 + .35 * ((i * 7) % 5) / 5
            if ts > ta:                                                          # still coming: they walk to their place
                ta = ts - .25
            if t > ta:
                a = -math.copysign(X0, v) + v * (ta - t0)
                T1 = max(.9, abs(goal - a) / 2.4); k = ramp(t, ta, ta + T1)
                x = a + (goal - a) * k
                turn += (math.pi - abs(turn)) * math.copysign(1, turn) * ramp(t, ta + T1 - .6, ta + T1)      # turn to the shop
                walk = 1 - ramp(t, ta + T1 - .35, ta + T1)
            if t > 14 and i % 5 == 0:
                wave = ramp(t, 14, 14.6) * (.95 + .05 * math.sin(t * 7 + i))
        if abs(x) > X0 + .4:
            p.hide()
            continue
        p.pose(x, y, turn, x * math.copysign(1, v) / (.44 * size), walk, wave)


def flick(t):
    for a, b, v in ((10.7, 10.78, .7), (10.98, 11.05, .9), (11.28, 11.36, 1.0)):
        if a <= t < b:
            return v
    return 0.0 if t < ON or t > 24.6 else 1.0


def frame(t):
    on = flick(t); warm_on = on if t > ON - .3 else on * .5
    kick = math.exp(-max(0, t - ON) * 4) * (1 if t >= ON else 0)
    people(t)
    if t < 3.35:
        c = key_at(t, [(0, (0, -14.2, 1.5, 0, 3.75, 60)), (3.35, (0, -13.0, 1.5, 0, 3.75, 60))])
    elif t < 7.55:
        c = key_at(t, [(3.35, (-4.6, -9.6, 1.2, -.3, 3.65, 49)), (7.55, (-3.3, -9.8, 1.2, 0, 3.65, 49))])
    elif t < ON - .02:
        c = key_at(t, [(7.55, (1.6, -11.2, .7, 0, 4.1, 56)), (ON, (.9, -9.8, .7, 0, 4.2, 56))])
    elif t < 16:
        c = key_at(t, [(ON, (0, -11.6, 1.7, 0, 3.9, 57)), (16, (0, -13.2, 2.1, 0, 3.8, 57))])
    elif t < 20:
        c = key_at(t, [(16, (3.6, -10.6, 1.5, .3, 3.95, 53)), (20, (1.2, -11.4, 1.9, .1, 3.95, 53))])
    else:
        c = key_at(t, [(20, (-1.0, -12.6, 1.8, 0, 3.9, 58)), (25, (0, -14.2, 1.5, 0, 3.75, 60))])
    cam.location = c[:3]; aim(cam, c[3:5][:1] + [0] + c[4:5]); cam.data.lens = c[5]
    RIPPLE.default_value = t * .6; dust.move(t)
    ktail.rotation_euler = (0, 0, .5 * math.sin(t * 1.9)); khead.rotation_euler = (0, 0, .5 * math.sin(t * .8))
    for i, g in enumerate(GAR):
        g.default_value = (2.2 + 5.5 * on) * (.85 + .15 * math.sin(t * 2.6 + i * 2))
    moon.data.energy = 1500 - 300 * on; backg.data.energy = 700
    BK.default_value = .05 + 1.25 * warm_on; DG.default_value = .03 + 1.1 * warm_on
    warm.data.energy = 6 + 190 * warm_on; spill.data.energy = 150 * warm_on
    TB["Emission Strength"].default_value = .015 + 4.2 * on * (1 + .8 * kick)
    TB["Emission Color"].default_value = (*lin(NEON), 1)
    for o in neon:
        o.data.energy = 210 * on * (1 + 1.2 * kick)
    for o, d in zip(car, (-.45, .45)):                                           # headlights sweep over the front and the wet street
        e = 0
        for tc, way in CARS:
            u = (t - tc) / 1.5
            if abs(u) < 1:
                x = way * u * 9; o.location = (x + d, -6.4, .75); aim(o, (x * .55 + d + way * 1.5, .6, 1.3)); e = 1900 * (1 - u * u)
        o.data.energy = e
    u = ((t - ON) / 3.6) % 1
    sweep(sw, -7 + 14 * u, -6, 6, (-3 + 6 * u, 0, 2.6)); sw.data.energy = 330 * math.sin(math.pi * u) * on
    f = max([math.exp(-(t - a) * 16) for a in FLASH if t >= a] or [0])
    i = sum(t >= a for a in FLASH)
    flash.location = ([-1.9, 1.0, 2.0, -.9, 1.75, .1, -2.3, 1.35][i % 8], -2.6, 1.75); flash.data.energy = 260 * f if f > .02 else 0
    lamp.data.energy = 420 * (.94 + .06 * math.sin(t * 31) * math.sin(t * 7))


frames(sys.argv, frame, FPS)
