"""Video 1, "El 7nach": something crawls in the fog, then the light comes on and it is the Snaker logo.
Usage: hnach_scene.py OUT_DIR PCT SAMPLES FIRST LAST [STEP] | times like t3.2,t9   (30 frames a second, 25 s)"""
import os
import sys
from decor import *
from kit3d import _head, _tube

FPS, DUR = 30, 25.0
s = new_scene(1080, 1920, int(sys.argv[2]), int(sys.argv[3]), .1)
quick(int(os.environ.get("THREADS", 4)))
world("#04100B", .4)
K, Z0 = 6.0 / 145, .16                                                          # the logo is 6 units tall
snk, white, ink = mat("snk", NEON, .20, .0, coat=1, vcol=True), mat("white", "#FFFFFF", .4, .2), mat("ink", INK, .3)
E_SNK, E_WH = snk.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], white.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
FLOOR, RIPPLE = wet("floor", "#0A100D", .11, 1.3, .16)
mesh("floor", [(-60, -30, 0), (60, -30, 0), (60, 60, 0), (-60, 60, 0)], [(0, 1, 2, 3)], FLOOR)

# path of the snake: it comes from far on the left, along the floor line, then climbs the S. Logo units, y down.
P = BODY[::-1]                                                                  # tail (50,160) to head (150,40)
d0 = (P[0] - P[1]) / np.linalg.norm(P[0] - P[1])
x = np.linspace(700, 0, 400)[:-1]
lead = np.c_[P[0, 0] - x, P[0, 1] + 3.0 * (1 - np.exp(-x / 40)) - 9 * np.sin(x / 34) * (1 - np.exp(-x / 60)) * .5 + d0[1] * 0]
PATH = np.vstack([lead, P])
S = np.r_[0, np.cumsum(np.linalg.norm(np.diff(PATH, axis=0), axis=1))]
LEN = np.linalg.norm(np.diff(P, axis=0), axis=1).sum()
END = S[-1]
to = lambda V: np.c_[(V[:, 0] - 118) * K, V[:, 2] * K, (169 - V[:, 1]) * K + Z0]
A, B = np.array(lin(NEON)), np.array(lin(DEEP))


def shade(V):
    t = np.clip(((V[:, 0] - 50) * 130 + (V[:, 1] - 30) * 140) / (130 ** 2 + 140 ** 2), 0, 1)[:, None]
    return A + (B - A) * t


N = 150
u0 = np.linspace(END - LEN, END, N)
bV, bF = _tube(np.c_[np.interp(u0, S, PATH[:, 0]), np.interp(u0, S, PATH[:, 1])], 8)
body = mesh("body", to(bV), bF, snk, True, shade(bV))
hV, hF = _head()
head = mesh("head", to(hV), hF, snk, True, shade(hV))
SC = 2 * math.pi * 8 / 13                                                       # size of one scale: 13 around the body
arc = np.linspace(0, LEN, N) / SC
tube_uv(body, 28, np.r_[np.full(8, arc[0]), arc, np.full(8, arc[-1])]); tube_uv(head, 28, np.linspace(0, 45 / SC, 40))
nt = snk.node_tree; NN, LK, pb = nt.nodes.new, nt.links.new, nt.nodes["Principled BSDF"]                      # scales: relief, and thin dark lines between them
uvn, mp, tc, th, bp, mx = NN("ShaderNodeUVMap"), NN("ShaderNodeMapping"), NN("ShaderNodeTexImage"), NN("ShaderNodeTexImage"), NN("ShaderNodeBump"), NN("ShaderNodeMix")
mp.inputs["Scale"].default_value = (1, 13, 1); tc.image, th.image = images("scales"); mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"; mx.inputs[0].default_value = .75
bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = .55, .05
A_, B_ = [x for x in mx.inputs if x.type == "RGBA"][:2]; O_ = [x for x in mx.outputs if x.type == "RGBA"][0]
LK(uvn.outputs[0], mp.inputs[0]); LK(mp.outputs[0], tc.inputs[0]); LK(mp.outputs[0], th.inputs[0]); LK(th.outputs[0], bp.inputs["Height"]); LK(bp.outputs[0], pb.inputs["Normal"])
LK(pb.inputs["Base Color"].links[0].from_socket, A_); LK(tc.outputs[0], B_); LK(O_, pb.inputs["Base Color"])
tV, tF, n = [], [], 0
for line in (((179, 40), (188, 40), (194, 35.5)), ((188, 40), (194, 44.5))):
    q = np.array(line, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; u = np.linspace(0, d[-1], 24)
    v, f = _tube(np.c_[np.interp(u, d, q[:, 0]), np.interp(u, d, q[:, 1])], 1.25, 12)
    tV.append(v); tF += [tuple(i + n for i in g) for g in f]; n += len(v)
tV = np.vstack(tV)
tongue = mesh("tongue", to(tV), tF, snk, True, shade(tV))
eyem = mat("eye", INK, .4, 1); EYE = eyem.node_tree.nodes["Principled BSDF"].inputs
eye = box((5.5 * K, 1.6 * K, 5.5 * K), eyem, .01); key = box((12 * K, 1.6 * K, 12 * K), white, .01)
REST = math.atan2(*(P[-1] - P[-2])[::-1])                                        # direction of the neck in the finished logo


def pose(k, t, flick):
    """k = 1 is the finished logo. The head is END - (1 - k) * ... along the path."""
    sh = k * END
    u = np.linspace(sh - LEN, sh, N)
    w = (1 - ramp(k, .93, 1)) * 2.2                                              # the body still ripples while it moves
    pts = np.c_[np.interp(u, S, PATH[:, 0]), np.interp(u, S, PATH[:, 1])]
    pts[:, 1] += w * np.sin(u / 17 - t * 5) * np.clip((sh - u) / 30, 0, 1)
    r = np.full(N, 8.0) - (1 - ramp(k, .9, 1)) * 5.0 * np.clip(1 - np.arange(N) / 46, 0, 1)   # thin tail while crawling
    V, _ = _tube(pts, r)
    body.data.vertices.foreach_set("co", to(V).astype(np.float32).ravel()); body.data.update()
    T = pts[-1] - pts[-4]
    a = (math.atan2(T[1], T[0]) - REST) * (1 if k < .9995 else 0)
    c, si, o = math.cos(a), math.sin(a), pts[-1]
    f = 1 + .35 * flick
    for ob, V in ((head, hV), (tongue, tV)):
        q = V.copy(); q[:, :2] -= (150, 40)
        if ob is tongue:
            q[:, 0] = 26 + (q[:, 0] - 26) * f
        q[:, 0], q[:, 1] = q[:, 0] * c - q[:, 1] * si + o[0], q[:, 0] * si + q[:, 1] * c + o[1]
        ob.data.vertices.foreach_set("co", to(q).astype(np.float32).ravel()); ob.data.update()
    e = np.array([[11.25 * c + 2.75 * si + o[0], 11.25 * si - 2.75 * c + o[1], 0]])
    eye.location = to(e)[0] - (0, 9.2 * K, 0); eye.rotation_euler = (0, math.pi / 4 + a, 0)
    return to(np.array([[o[0], o[1], 0]]))[0]


back_l = light("SPOT", (1, 16, 4.6), (0, -6, 2.0), 1, "#14E08A", .3, 92)
rim = light("AREA", (-9, 5, 8), (0, 0, 3), 1, "#8FFFD0", 3)
key_l = light("AREA", (-5, -10, 8), (0, 0, 3), 1, "#FFFFFF", 6)
fill = light("AREA", (7, -8, 3), (0, 0, 2.5), 1, "#9FD8FF", 3)
for o in (rim, key_l, fill):
    hidden(o)
key_l.visible_glossy = fill.visible_glossy = True                                # these two stand behind the camera: they only make the skin shine
sw = [strip(1, "#E8FFF4", .35, 8), strip(1, "#9FFFD2", .25, 8)]
for o in sw:
    o.visible_volume_scatter = False
fog((80, 70, 40), (0, 14, 19), .0135, .45, "#CFFFE6")
cam = camera((0, -13, 1.2), (0, 0, 3), 32)
q = np.random.default_rng(12)                                                    # pebbles, grass that moves, dust in the light
wetrock = rough_up(mat("rock", "#1B2521", .22, coat=1), 5, .35, .06)
rocks([(x, y, s) for x, y, s in zip(q.uniform(-31, 10, 330), q.uniform(-3.6, 9, 330), .05 + .26 * q.random(330) ** 3) if abs(y) > .75 + s and not (abs(x) < 4 and y < 0 and s > .14)], wetrock)
sp = []
for cx, cy in zip(q.uniform(-34, 13, 120), q.uniform(1.6, 9.5, 120)):
    tall = (1.0 if abs(cx) < 4.6 else 2.3) * (.55 + .6 * q.random())
    sp += [(cx + q.normal() * .22, cy + q.normal() * .22, tall * (.5 + .6 * q.random()), .05 + .05 * q.random()) for _ in range(int(q.integers(7, 15)))]
grass = Grass(sp, mat("grass", "#0E3A26", .45, coat=.2))
dust = Dust(260, ((-32, -5, .2), (10, 6, 7)), mat("dust", "#9FFFD2", .5, 2.2), .016)
ON = 14.0                                                                        # the light


def frame(t):
    flick = max(0, math.sin(t * 9)) ** 6 * (1 if t < ON or t > 20 else 0)
    # crawl: shot 1 body slides past the lens, shot 2 head close-up, shot 3 it climbs the S, then the light
    if t < 5.0:
        k = .20 + .055 * t; h = pose(k, t, flick); cx = h[0]
        cam.location = (h[0] - 2.6 + .35 * t, -6.4, .75); aim(cam, (h[0] - 1.3 + .1 * t, 0, 1.05)); cam.data.lens = 26
        e_back, side = 5200, (h[0] - 1.0 + .25 * t)
    elif t < 9.0:
        k = .48 + .022 * (t - 5); h = pose(k, t, flick); side = h[0] + 1.5
        cam.location = (h[0] + 2.7 - .35 * (t - 5), -3.4 - .35 * (t - 5), .95); aim(cam, (h[0] + .55, 0, .78)); cam.data.lens = 36
        e_back = 4200
    else:
        k = min(1, .70 + .30 * ramp(t, 9.0, 13.3) ** .9); h = pose(k if t < 13.3 else 1, t, flick); side = .6
        x, y, z, tx, tz = key_at(t, [(9, (-3.0, -11.5, .8, -.6, 2.4)), (13.6, (.2, -13.0, 1.4, .1, 3.15)), (14, (.2, -13.0, 1.4, .1, 3.15)), (16.2, (1.6, -13.8, 2.2, .1, 3.2)), (20.5, (-1.2, -14.4, 2.6, .1, 3.3)), (25, (0, -15.2, 2.4, .1, 3.5))])
        cam.location = (x, y, z); aim(cam, (tx, 0, tz)); cam.data.lens = key_at(t, [(9, (34,)), (13.6, (45,)), (25, (47,))])[0]
        e_back = 7000
    on = ramp(t, ON, ON + .10) * (1 - ramp(t, 24.4, 24.8)); f = on * (1 + .9 * math.exp(-max(0, t - ON) * 5))
    back_l.location.x = side; aim(back_l, (side, -6, 1.5)); back_l.data.energy = e_back * (1 - .35 * on) * (.9 + .1 * math.sin(t * 2.3))
    RIPPLE.default_value = t * .55; grass.move(t); dust.move(t)
    hx = h[0]
    for i, o in enumerate(sw):                                                   # two lamps pass over the skin, one after the other
        u = ((t - .4 - i * 1.7) / 3.4) % 1
        x0 = (hx - 2.5) if t < 9 else 0
        sweep(o, x0 - 8 + 16 * u, -5.5, 5.5 - i * 1.5, (x0 - 3 + 6 * u, 0, 1.2 if t < 9 else 3))
        o.data.energy = math.sin(math.pi * u) * ((70 if t < 9 else 90) + 620 * on)
    rim.location.x = side - 8; rim.data.energy = 160 + 300 * on
    key_l.data.energy = 6 + 760 * f; fill.data.energy = 3 + 220 * f
    E_SNK.default_value = .10 * f; E_WH.default_value = .5 + 1.6 * f; EYE["Emission Strength"].default_value = 1
    EYE["Emission Color"].default_value = [.62 * (1 - on)] * 3 + [1]
    shown = t > 13.2
    key.hide_render = not shown
    z = ramp(t, 13.4, 13.75)
    key.scale = (max(.01, z),) * 3; p = to(np.array([[100, 100, 0]]))[0]; key.location = p - (0, 8.3 * K, 0); key.rotation_euler = (0, math.pi / 4 + (1 - z) * 2, 0)


frames(sys.argv, frame, FPS)
