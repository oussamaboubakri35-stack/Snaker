"""Post 2, style 2 (giant): a 3 as tall as a tower stands over a small Tunisian town at dusk. OUT PCT SAMPLES"""
import random
import sys
from kit3d import *

s = new_scene(1080, 1350, int(sys.argv[2]), int(sys.argv[3]), .1)
world("#1B1A3A", .55)
random.seed(11)
wall = [mat("w%d" % i, c, .8) for i, c in enumerate(("#E9E2D6", "#D9CFC2", "#CFC6C4"))]
blue, lit, lit2 = mat("b", "#1F5FBF", .5), mat("lit", "#FFC46B", .5, 5), mat("lit2", "#FF9A45", .5, 4)
sky = []
stops = [(-2, "#FF9A4D"), (4, "#FF7A4A"), (10, "#C2456B"), (17, "#4A2A73"), (30, "#141233")]
for z in np.linspace(-2, 30, 40):                                               # smooth dusk, no visible bands
    i = max(k for k, q in enumerate(stops) if q[0] <= z + 1e-6); i = min(i, len(stops) - 2)
    t = (z - stops[i][0]) / (stops[i + 1][0] - stops[i][0])
    sky.append((z, [a + (b - a) * t for a, b in zip(lin(stops[i][1]), lin(stops[i + 1][1]))]))
V = [(x, 46, z) for z, _ in sky for x in (-60, 60)]
mesh("sky", V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(sky) - 1)], mat("sky", "#FFFFFF", 1, .9, vcol=True), colors=np.array([c for _, c in sky for _ in (0, 1)]))
mesh("ground", [(-60, -30, 0), (60, -30, 0), (60, 46, 0), (-60, 46, 0)], [(0, 1, 2, 3)], mat("g", "#5A4A48", .9))


def house(x, y, w, d, h):
    box((w, d, h), random.choice(wall), .02, loc=(x, y, h / 2))
    box((w + .06, d + .06, .07), wall[0], .01, loc=(x, y, h))
    for i in range(max(1, int(w / .5))):
        for j in range(max(1, int(h / .75))):
            if random.random() < .72:
                on = random.random() < .62
                X, Z = x - w / 2 + (i + .5) * w / max(1, int(w / .5)), .42 + j * .72
                if Z < h - .22:
                    box((.17, .04, .26), random.choice((lit, lit2)) if on else blue, 0, loc=(X, y - d / 2 - .01, Z))
    if random.random() < .28:
        r = min(w, d) * .36
        lathe([(r * math.cos(a), h + .03 + r * math.sin(a)) for a in np.linspace(0, math.pi / 2 - .01, 10)], wall[0], 28, loc=(x, y, 0))


for row, y in enumerate((-3.6, -2.0, -.4, 1.4, 3.6, 6.2, 9.5, 13, 18)):
    x = -11 - row * .8
    while x < 11 + row * .8:
        w = random.uniform(.8, 1.7)
        if not (abs(x + w / 2) < 2.9 and -1.2 < y < 2.6):
            house(x + w / 2, y + random.uniform(-.25, .25), w * .94, random.uniform(.9, 1.4), random.uniform(.7, 1.7) + .05 * row)
        x += w
for x, y, h in ((-3.9, 3.0, 5.0), (5.2, 7.5, 5.6)):                            # square minarets
    box((.8, .8, h), wall[0], .02, loc=(x, y, h / 2)); box((1.0, 1.0, .12), wall[1], .01, loc=(x, y, h)); box((.45, .45, .8), wall[0], .02, loc=(x, y, h + .45))
    lathe([(.28 * math.cos(a), h + .85 + .32 * math.sin(a)) for a in np.linspace(0, math.pi / 2 - .01, 10)], mat("gr", DEEP, .5), 28, loc=(x, y, 0))
    box((.2, .04, .5), lit, 0, loc=(x, y - .41, h * .72))
o = text("3", 13.6, mat("three", NEON, .32, .5, coat=.8), 1.9, .1, loc=(.0, .6, .75)); o.rotation_euler[2] = math.radians(-9)
light("SPOT", (-9, -12, 9), (0, 0, 4), 3600, "#FFD9B0", 1.2, 45)
light("AREA", (8, 3, 5), (0, 0, 4), 900, "#FF6A4A", 3)
light("POINT", (0, -2.0, 1.5), (0, 0, 0), 260, NEON, .5)
light("SPOT", (0, 24, 6), (0, -4, 3), 9000, "#FF8A50", 1, 70)
fog((130, 66, 60), (0, 12, 28), .0075, .3, "#FFC9B8")
camera((0, -19, 5.2), (0, 0, 4.7), 53)
render(sys.argv[1])
