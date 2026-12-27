"""Video 4, "El achbe7": three ghosts of 2026, and the light that fixes each one. Usage: see frames() in kit3d.py"""
import os
import sys
from decor import *

FPS, G, FIX, END, CTA = 30, [3.4, 8.2, 13.0], 2.45, 17.9, 21.6
s = new_scene(1080, 1920, int(sys.argv[2]), int(sys.argv[3]), .35)
quick(int(os.environ.get("THREADS", 4)))
world("#140E2E", .5)
SEVEN = ['#FF3B3B', '#FF9A1F', '#FFE14A', '#35D45A', '#27B5FF', '#6A5BFF', '#FF4FC3']
R, H = .92, 2.55
redeye, white, ink = mat("redeye", "#E00000", .3, 1.7), mat("w", "#FFFFFF", .2, .3, coat=1), mat("ink", "#07080A", .12, coat=1)
rad = lambda z: R if z < H - R else math.sqrt(max(0, R * R - (z - H + R) ** 2))


def skin(name):
    """Ghost skin: plain colour, or seven moving stripes. Returns the material and its knobs."""
    m = mat(name, BONE, .16, .0, coat=1); nt = m.node_tree; p = nt.nodes["Principled BSDF"]; N = nt.nodes.new
    co, sep, ma, fr, cr, mix = N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeMath"), N("ShaderNodeMath"), N("ShaderNodeValToRGB"), N("ShaderNodeMix")
    ma.operation, fr.operation, mix.data_type = "MULTIPLY_ADD", "FRACT", "RGBA"
    ma.inputs[1].default_value = 1 / H
    r = cr.color_ramp; r.interpolation = "CONSTANT"
    while len(r.elements) < 7:
        r.elements.new(.5)
    for i, c in enumerate(SEVEN):
        r.elements[i].position = i / 7; r.elements[i].color = (*lin(c), 1)
    L = nt.links.new
    L(co.outputs["Object"], sep.inputs[0]); L(sep.outputs[2], ma.inputs[0]); L(ma.outputs[0], fr.inputs[0]); L(fr.outputs[0], cr.inputs[0])
    rough_up(m, 7, .10, .05, 3)                                                  # cloth
    a, b = [x for x in mix.inputs if x.type == "RGBA"][:2]
    out = [x for x in mix.outputs if x.type == "RGBA"][0]
    L(cr.outputs[0], b); L(out, p.inputs["Base Color"]); L(out, p.inputs["Emission Color"])
    return m, dict(stripe=mix.inputs[0], color=a, shift=ma.inputs[2], alpha=p.inputs["Alpha"], glow=p.inputs["Emission Strength"])


def decal(pts, m, parent, zc, xc=0, lift=.02, rings=4):
    """Flat drawing laid on the curved front of the ghost."""
    P = np.array(pts, float); c = P.mean(0); V, F, n = [c], [], len(P)
    for k in range(1, rings + 1):
        V += list(c + (P - c) * k / rings)
    F = [(0, 1 + j, 1 + (j + 1) % n) for j in range(n)] + [(1 + k * n + j, 1 + (k + 1) * n + j, 1 + (k + 1) * n + (j + 1) % n, 1 + k * n + (j + 1) % n) for k in range(rings - 1) for j in range(n)]
    W = [(x + xc, -math.sqrt(max(.01, rad(z + zc) ** 2 - (x + xc) ** 2)) - lift, z + zc) for x, z in V]
    return mesh("decal", W, F, m, True, parent=parent)


class Ghost:
    n, m1, m2 = 84, 12, 16

    def __init__(self, name, hat):
        self.root = empty(); self.tilt = empty(parent=self.root)
        self.mat, self.k = skin(name); n = self.n
        rows = self.m1 + self.m2
        F = [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(rows - 1) for j in range(n)]
        self.body = mesh("ghost", self.shape(0), F, self.mat, True, parent=self.tilt)
        self.arms = []
        for d in (-1, 1):
            a = empty((d * .84, -.05, 1.30), self.tilt); ball(.2, self.mat, (d * .20, 0, 0), (1.75, .85, .85), a, 24); self.arms.append(a)
        self.eye = mat(name + "eye", "#07080A", .1, 0, coat=1); self.eyek = self.eye.node_tree.nodes["Principled BSDF"].inputs
        self.good, self.bad = empty(parent=self.tilt), empty(parent=self.tilt); q = np.linspace(0, 2 * math.pi, 28, endpoint=False)
        for d in (-1, 1):
            decal(np.c_[.115 * np.cos(q), .175 * np.sin(q)], self.eye, self.good, 1.70, d * .30); decal(np.c_[.034 * np.cos(q), .045 * np.sin(q)], white, self.good, 1.77, d * .30 + .035, .035, 1)
            E = np.array([(-.18, .09), (0, .10), (.18, .09), (.15, -.06), (.08, -.15), (0, -.18), (-.08, -.15), (-.15, -.06)]); a = d * .36
            decal(np.c_[E[:, 0] * math.cos(a) - E[:, 1] * math.sin(a), E[:, 0] * math.sin(a) + E[:, 1] * math.cos(a)], redeye, self.bad, 1.70, d * .33)
        for d in (-1, 1):                                                       # pink cheeks
            decal(np.c_[.10 * np.cos(q), .06 * np.sin(q)], mat("cheek", "#FF8FA8", .4, .15), self.good, 1.43, d * .47, .012)
        x = np.linspace(-.30, .30, 15)
        decal(np.r_[np.c_[x, .10 - .04 * (1 - (x / .3) ** 2)], np.c_[x[::-1][1:-1], .10 - .40 * np.sqrt(1 - (x[::-1][1:-1] / .3) ** 2)]], self.eye, self.good, 1.24)
        x = np.linspace(-.40, .40, 13); z = np.where(np.arange(13) % 2, -.02, .12)
        decal(np.r_[np.c_[x, z], np.c_[x[::-1][1:-1], -.16 + .22 * (x[::-1][1:-1] / .4) ** 2]], redeye, self.bad, 1.16)
        self.hat = empty((.0, 0, H - .13), self.tilt); hm = mat(name + "hat", hat, .2, coat=1); lathe([(.44, 0), (.42, .02), (.02, .92), (.001, .93)], hm, 40, parent=self.hat); ball(.12, white, (0, 0, .95), parent=self.hat, seg=20)
        for z, r in ((.18, .36), (.45, .235), (.70, .12)):
            lathe([(r + .012, z - .03), (r - .015, z + .03)], white, 40, parent=self.hat)

    def shape(self, p):
        a = np.linspace(0, 2 * math.pi, self.n, endpoint=False); V = []
        for i in range(self.m1):
            f = (i + .02) / self.m1 * math.pi / 2; r, z = R * math.sin(f), H - R + R * math.cos(f)
            V.append(np.c_[r * np.cos(a), r * np.sin(a), 0 * a + z])
        for i in range(self.m2):
            u = i / (self.m2 - 1); w = np.sin(7 * a + p); r = R * (1 + .10 * u * u) + .085 * w * u * u
            V.append(np.c_[r * np.cos(a) + .06 * math.sin(p * .8) * u * u, r * np.sin(a), (H - R) * (1 - u) + .13 * np.sin(7 * a + p + .9) * u ** 3])
        return np.concatenate(V)

    def pose(self, x, y, z, sc, t, m=0, lean=0, hat=0, turn=0, wave=1.0, face=True):
        """m: 0 scary, 1 happy"""
        self.root.location, self.root.scale, self.root.rotation_euler = (x, y, z), (sc,) * 3, (0, lean, turn)
        self.body.data.vertices.foreach_set("co", self.shape(t * 3).astype(np.float32).ravel()); self.body.data.update()
        for d, a in zip((-1, 1), self.arms):
            up = (-.55 + .4 * math.sin(t * 8 + d)) if m > .5 else .45 + .08 * math.sin(t * 2)
            a.rotation_euler = (0, d * up * wave, d * (-.25 if m > .5 else -.5))
        blink = .08 if (t * .37 + x) % 1 < .03 else 1
        self.good.location = (0, 0, 1.70 * (1 - blink) if m > .5 and face else 900); self.good.scale = (1, 1, blink)
        self.bad.location = (0, 0, 0 if m <= .5 and face else 900); self.hat.scale = (max(1e-3, hat),) * 3


T = [Ghost("a", RED), Ghost("b", "#8F78FF"), Ghost("main", NEON)]
MAIN = T[2]

# ---- the blurry ghost, made of cubes
C = .205
cells = [(i, j, k) for i in range(-5, 6) for j in range(-5, 6) for k in range(0, 13)]
fill = {(i, j, k) for i, j, k in cells if math.hypot(i, j) * C < rad(k * C + .1) * 1.02 and not (k == 0 and (i + j) % 2)}
shell = [q for q in fill if any((q[0] + a, q[1] + b, q[2] + c) not in fill for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)))]
front = {}
for i, j, k in shell:
    front[(i, k)] = min(front.get((i, k), 99), j)
EYES = {(-2, 8), (-1, 8), (-2, 9), (1, 8), (2, 8), (2, 9), (-2, 5), (-1, 6), (0, 5), (1, 6), (2, 5), (0, 4), (-1, 4), (1, 4)}
CEN = np.array([(i * C, j * C, k * C + .1) for i, j, k in shell]); isred = np.array([(i, k) in EYES and front[(i, k)] == j for i, j, k in shell])
UN = np.array([(a, b, c) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)], float) * C * .47; QF = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
rnd = np.random.default_rng(3); RND = rnd.random((len(CEN), 4))
cube = mat("cube", "#2A1D55", .2, coat=1)


def cubes(t, boom):
    c = CEN.copy(); step = math.floor(t * 9)
    for k in range(13):                                                           # rows slip sideways, like a broken file
        r = math.sin(step * 12.9 + k * 78.2) * 43758.5; r -= math.floor(r)
        if r > .72:
            c[np.abs(c[:, 2] - k * C - .1) < .01, 0] += (r - .86) * 2.6
    d = c - np.array((0, 0, 1.3)); c = c + d * boom * (1.0 + 2.2 * RND[:, :1]) + np.array((0, 0, -1.6)) * boom ** 2
    sz = 1 - boom
    return (c[:, None, :] + UN[None] * sz * (1 + .12 * isred[:, None, None])).reshape(-1, 3)


vox = empty(); parts = []
for flag, m in ((False, cube), (True, redeye)):
    I = np.where(isred == flag)[0]
    parts.append((I, mesh("vox", cubes(0, 0).reshape(-1, 8, 3)[I].reshape(-1, 3), [tuple(8 * q + v for v in f) for q in range(len(I)) for f in QF], m, parent=vox)))

# ---- speech bubble
bub = empty(); glass = mat("bub", "#F4F6F0", .15, .15, coat=1); BG = glass.node_tree.nodes["Principled BSDF"].inputs
box((1.95, .16, 1.40), glass, .16, parent=bub); mesh("tip", [(-.75, -.05, -.62), (-.25, -.05, -.62), (-1.0, -.05, -1.12), (-.75, .05, -.62), (-.25, .05, -.62), (-1.0, .05, -1.12)], [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)], glass, parent=bub)
neonm = mat("neon", NEON, .25, 1.4, coat=1); dots = [ball(.12, mat("dot", "#6D6488", .3, .4), (-.45 + n * .45, -.12, 0), parent=bub) for n in range(3)]
words = []
for n, w in enumerate(("CHNOUWA", "WIN", "KIFECH")):
    e = empty((0, -.10, .40 - n * .42), bub); box((.11, .06, .28), neonm, .01, loc=(-.72, 0, 0), parent=e); text(w, .36, ink, .03, .002, "LEFT", 1.05, loc=(-.52, 0, -.135), parent=e); words.append(e)

# ---- night: wet ground, glowing mist behind, stones, candles
FL, RIP = wet("ground", "#0B0914", .09, 1.2, .14)
mesh("ground", [(-40, -30, 0), (40, -30, 0), (40, 12, 0), (-40, 12, 0)], [(0, 1, 2, 3)], FL)
sky = bpy.data.materials.new("sky"); sky.use_nodes = True; nt = sky.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new
co, mp, gr, em, out, no, mul = N("ShaderNodeTexCoord"), N("ShaderNodeMapping"), N("ShaderNodeTexGradient"), N("ShaderNodeEmission"), N("ShaderNodeOutputMaterial"), N("ShaderNodeTexNoise"), N("ShaderNodeMath")
gr.gradient_type = "SPHERICAL"; mul.operation = "MULTIPLY"; no.inputs["Scale"].default_value = .35; mp.inputs["Scale"].default_value = (.088, 1, .088)
L(co.outputs["Object"], mp.inputs[0]); L(mp.outputs[0], gr.inputs[0]); L(co.outputs["Object"], no.inputs["Vector"]); ease = N("ShaderNodeMath"); ease.operation = "POWER"; ease.inputs[1].default_value = 2.0; L(gr.outputs[1], ease.inputs[0]); L(ease.outputs[0], mul.inputs[0]); L(no.outputs[0], mul.inputs[1])
pw = N("ShaderNodeMath"); pw.operation = "MULTIPLY"; L(mul.outputs[0], pw.inputs[0]); L(pw.outputs[0], em.inputs["Strength"]); L(em.outputs[0], out.inputs[0])
mesh("sky", [(-22, 0, -4), (22, 0, -4), (22, 0, 20), (-22, 0, 20)], [(0, 1, 2, 3)], sky, loc=(0, 11, 2.6))
stone = textured("stone", "stone", 1.6, "xz", .45, .5, .6, .03, tint="#C9C4E6")[0]
for x, y, z, r in ((-2.55, 2.6, 1.5, .06), (2.7, 3.2, 1.7, -.08), (-4.2, 5.2, 1.7, -.05), (4.5, 5.6, 1.5, .07)):
    e = empty((x, y, 0)); e.rotation_euler = (0, r, 0); a = np.linspace(0, math.pi, 20); P = [(.55, 0)] + [(.55 * math.cos(q), z - .55 + .55 * math.sin(q)) for q in a] + [(-.55, 0)]; n = len(P)
    mesh("stone", [(p, -.14, q) for p, q in P] + [(p, .14, q) for p, q in P], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], stone, parent=e)
    text("2026", .42, ink, .03, .002, space=1.05, loc=(0, -.17, z - .85), parent=e)
q = np.random.default_rng(6); bark = rough_up(mat("bark", "#120E1C", .7), 9, .6, .06)     # trees, grass, pebbles, an iron fence, bats, dust
for x, y, h, sd, ln in ((-3.7, 4.4, 6.6, 3, .06), (4.5, 5.0, 7.2, 11, -.12), (-6.6, 7.5, 7.5, 5, .05), (7.0, 8.0, 7.0, 8, -.05)):
    tree((x, y, -.05), h, sd, bark, ln)
sp = []
for cx, cy in [(x + a, y - .25) for x, y in ((-2.55, 2.6), (2.7, 3.2), (-4.2, 5.2), (4.5, 5.6)) for a in (-.6, -.3, .1, .45, .7)] + list(zip(q.uniform(-7, 7, 46), q.uniform(2.6, 8, 46))):
    sp += [(cx + q.normal() * .13, cy + q.normal() * .13, .25 + .50 * q.random(), .045) for _ in range(9)]
grass = Grass(sp, mat("grass", "#1E3B2E", .5, coat=.3)); rocks([(x, y, s) for x, y, s in zip(q.uniform(-6, 6, 90), q.uniform(-2.5, 7, 90), .04 + .16 * q.random(90) ** 2) if abs(x) > 1.7 or y > 2.6], textured("peb", "stone", 1.2, "xz", .35, .8, .5)[0])
V, F = [], []
for x in np.arange(-9, 9.01, .36):
    if abs(x) < 1.2:
        continue                                                                # the gate is open in the middle
    b = len(V); h = 1.75 + .12 * math.cos(x * 3); V += [(x + a * .028, 7 + c * .028, z) for z in (0, h) for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [(x - .07, 7, h), (x, 7, h + .26), (x + .07, 7, h)]; F += [(b, b + 1, b + 5, b + 4), (b + 1, b + 2, b + 6, b + 5), (b + 2, b + 3, b + 7, b + 6), (b + 3, b, b + 4, b + 7), (b + 8, b + 9, b + 10)]
iron = mat("iron", "#0C0A12", .35, metal=.6); mesh("fence", V, F, iron)
for d in (-1, 1):
    for z in (.35, 1.45):
        box((7.8, .05, .06), iron, 0, loc=(d * 5.1, 7, z))
    box((.34, .34, 2.3), stone, .02, loc=(d * 1.25, 7, 1.15)); ball(.24, stone, (d * 1.25, 7, 2.5), seg=20)
bats = []
for i in range(6):
    e = empty(); ball(.10, bark, (0, 0, 0), (.7, 1.3, .8), e, 12); W_ = []
    for d in (-1, 1):
        w = empty((0, 0, 0), e); mesh("wing", [(0, -.10, 0), (d * .30, -.16, .05), (d * .62, -.04, 0), (d * .46, .10, 0), (d * .32, .06, 0), (d * .18, .14, 0), (0, .10, 0)], [(0, 1, 2, 3, 4, 5, 6)], bark, parent=w); W_.append(w)
    bats.append((e, W_))
dust = Dust(160, ((-5, -5, .2), (5, 5, 7)), mat("dust", "#CDBBFF", .5, 1.6), .014)
flame, wax, fl = mat("flame", "#FFB04A", .4, 16), mat("wax", "#EADFC8", .4, .1), []
for x, y, h in ((-1.95, .2, .42), (-2.25, -.4, .26), (2.05, -.1, .36), (2.35, .5, .55), (1.75, -.8, .22)):
    lathe([(.001, 0), (.10, 0), (.095, h), (.001, h - .02)], wax, 18, loc=(x, y, 0)); fl.append(ball(.055, flame, (x, y, h + .09), (.8, .8, 2.0), seg=14))
cl = [light("POINT", (x, -.2, .8), (0, 0, 0), 1, "#FF9A3D", .08) for x in (-2.0, 2.05)]

# confetti: one mesh, moved by numpy
NC = 130; CR = np.random.default_rng(5).random((NC, 6)); cc = np.array([lin([NEON, RED, BONE, "#8F78FF"][i % 4]) for i in range(NC)])
cm = mat("conf", BONE, .15, .25, .5, 1, vcol=True); conf = mesh("conf", np.zeros((NC * 4, 3)), [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(NC)], cm, False, np.repeat(cc, 4, 0))


def confetti(t):
    q = t - END - CR[:, 0] * 1.5; z = 8.5 - (np.maximum(q, 0) * (1.3 + 1.0 * CR[:, 1])) % 8.6; x = (CR[:, 2] - .5) * 7 + .25 * np.sin(q * 2 + CR[:, 3] * 9); y = -2.6 + CR[:, 4] * 5
    a, b = q * 4 + CR[:, 5] * 9, q * 6 + CR[:, 3] * 9; u = np.c_[np.cos(a), np.sin(a) * .3, np.sin(a)] * .075; v = np.c_[-np.sin(a) * np.cos(b), np.sin(b), np.cos(a) * np.cos(b)] * .045
    c = np.c_[x, y, np.where(q < 0, 60, z)]
    conf.data.vertices.foreach_set("co", np.stack([c - u - v, c + u - v, c + u + v, c - u + v], 1).astype(np.float32).ravel()); conf.data.update()


rim = [hidden(light("AREA", (x, 4.5, 4.6), (0, 0, 1.8), 1, "#8D6BFF", 2)) for x in (-4, 4)]
torch = light("SPOT", (0, -7.5, 5.8), (0, 0, 1.6), 1, "#FFF6E2", .8, 36, .8); fillr = hidden(light("AREA", (0, -8, 1.2), (0, 0, 1.8), 1, "#6A55C8", 4))
disco = [light("SPOT", (x, 1.5, 7.5), (0, 0, 0), 1, c, .15, 32, .5) for x, c in ((-3, NEON), (0, "#8F78FF"), (3, RED))]
sw = [strip(1, "#EDE6FF", .9, 7), strip(1, "#9FFFD2", .6, 7)]
cam = camera((0, -10, 2.2), (0, 0, 2.6), 62)
setc = lambda sock, c: setattr(sock, "default_value", (*c, 1))
DARK, PURE, GREEN = np.array(lin("#2A1D55")), np.array(lin("#F3F6EF")), np.array(lin("#0F3323"))


def frame(t):
    i = -1 if t < G[0] else 0 if t < G[1] else 1 if t < G[2] else 2 if t < END else 3
    a = G[i] if 0 <= i < 3 else 0; q = t - a; on = ramp(q, FIX, FIX + .14) if 0 <= i < 3 else (1 - ramp(t, 24.45, 24.6) if i == 3 else 0)
    bob = lambda k: .09 * math.sin(t * 1.9 + k * 2)
    for g in T:
        g.pose(0, 500, 0, 1, t); g.k["stripe"].default_value = 0; g.k["alpha"].default_value = 1; g.k["glow"].default_value = 0; setc(g.k["color"], PURE if i == 3 and on > .5 else DARK)
        setc(g.eyek["Base Color"], lin("#07080A")); g.eyek["Emission Strength"].default_value = 0
    vox.location = bub.location = (0, 500, 0)
    if i < 0:
        k = ramp(t, 2.6, 3.4)
        for n, (x, y, sc) in enumerate(((-1.45, 1.6, .95), (1.5, 1.9, 1.0), (0, -.4, 1.12))):
            T[n].pose(x + (0, 0, 0)[n] + (-3, 3, 0)[n] * k, y - (3.2 * k if n == 2 else 0), .30 + bob(n), sc * (.96 + .04 * math.sin(t * 2 + n)), t + n * 2, 0, .04 * math.sin(t * 1.4 + n), turn=.22 * math.sin(t * 1.1 + n))
    elif i < 3:
        e = ramp(t, a + 4.55, a + 4.8); k = .7 + .3 * back(q, 0, .4); hop = .28 * on * abs(math.sin(q * 5)); x = 5.5 * e
        turn = .35 * math.sin(q * 1.6) * (1 - .5 * on); sc = 1.36 * k
        if i == 0 and on < 1:
            pass
        if i == 0:
            b = ramp(q, FIX, FIX + .55); setc(MAIN.k["color"], PURE)
            if b < 1:
                vox.location, vox.scale, vox.rotation_euler = (x, 0, .32 + bob(0)), (sc,) * 3, (0, 0, turn)
                P = cubes(t, b).reshape(-1, 8, 3)
                for I, o in parts:
                    o.data.vertices.foreach_set("co", P[I].astype(np.float32).ravel()); o.data.update()
            if q > FIX:
                MAIN.pose(x, 0, .32 + bob(0) + hop, sc * (.55 + .45 * back(q, FIX, .35)), t, 1, .05 * math.sin(t * 2.2), turn=turn)
        else:
            MAIN.pose(x, 0, .32 + bob(i) + hop, sc, t, on, .05 * math.sin(t * 2.2 + i), turn=turn)
        if i == 1:
            MAIN.k["stripe"].default_value = 1 - on; MAIN.k["shift"].default_value = -math.floor(t * 7) / 7 + .002; setc(MAIN.k["color"], GREEN); MAIN.k["glow"].default_value = .22 * (1 - on)
            setc(MAIN.eyek["Base Color"], lin(NEON)); setc(MAIN.eyek["Emission Color"], lin(NEON)); MAIN.eyek["Emission Strength"].default_value = 3
        if i == 2:
            setc(MAIN.k["color"], PURE); MAIN.k["alpha"].default_value = .16 + .84 * on
            kb = max(1e-3, back(q, .5, .35)) if q > .5 else 1e-3
            bub.location, bub.scale, bub.rotation_euler = (1.24 + x, -1.0, 3.70 + .5 * bob(4)), (.90 * kb,) * 3, (0, -.05, -.10 + .06 * math.sin(t * 2))
            for n, d in enumerate(dots):
                d.location.y = -.12 if on < .5 else 900; d.scale = (.8 + .35 * max(0, math.sin(t * 6 - n)),) * 3
            for n, w in enumerate(words):
                z = back(q, FIX + .15 + n * .28, .25) if q > FIX + .15 + n * .28 else 1e-3; w.scale = (max(1e-3, z),) * 3; w.location.y = -.10 if on > .5 else 900
    else:
        for n, (x, y, sc) in enumerate(((-1.42, 1.3, .92), (1.45, 1.5, .96), (0, -.5, 1.12))):
            j = abs(math.sin(math.pi * (t - END) + n * 1.05)); T[n].pose(x, y, .22 + .55 * j * on, sc, t + n * 2, on, .12 * math.sin((t - END) * math.pi * 2 + n) * on, max(0, back(t, END + .3 + n * .5, .35)) if on > .5 else 0, .3 * math.sin(t * 2 + n))
    confetti(t); dust.move(t); grass.move(t)
    for n, (e, W_) in enumerate(bats):                                            # they cross the sky, then the light sends them away
        u = ((t * (.10 + .012 * n) + n * .37) % 1); away = 6 * ramp(t, END, END + 1.2)
        e.location = ((1 if n % 2 else -1) * (-8 + 16 * u), 5.5 + (n % 3), 4.4 + .42 * n + .5 * math.sin(t * 1.4 + n * 2) + away); e.rotation_euler = (.25, .15 * math.sin(t * 2 + n), (-1 if n % 2 else 1) * -1.1)
        for d, w in zip((-1, 1), W_):
            w.rotation_euler = (0, -d * (.15 + .75 * math.sin(t * 13 + n * 1.7)), 0)
    party = on if i == 3 else 0
    p, nn = np.array(lin("#7A52FF")), np.array(lin(NEON)); em.inputs["Color"].default_value = (*(p + (nn - p) * .92 * party), 1)
    pw.inputs[1].default_value = (4.4 if i < 3 else 3.8) * (1 + .06 * math.sin(t * 5)) * (1 - .35 * on * (i < 3))
    for o in rim:
        o.data.energy = 520 - 180 * on
    fillr.data.energy = 75 + 50 * party
    torch.data.energy = 2300 * on * (1 if i < 3 else .75); torch.location.x = 2.2 * math.sin(t * 1.4); aim(torch, (0, 0, 1.7))
    for n, o in enumerate(disco):
        aim(o, (2.4 * math.sin(t * 2.1 + n * 2.1), -1 + 1.6 * math.cos(t * 1.7 + n), 0)); o.data.energy = 1500 * party
    for f, o in zip(range(5), fl):
        o.scale[2] = 2.0 + .4 * math.sin(t * 17 + f * 3)
    for f, o in enumerate(cl):
        o.data.energy = 26 * (1 + .25 * math.sin(t * 13 + f * 4) * math.sin(t * 5.3))
    RIP.default_value = t * .5
    for n, o in enumerate(sw):                                                    # highlights that slide over the ghosts
        u = ((t - .2 - n * 1.2) / 2.4) % 1; sweep(o, -6 + 12 * u, -6, 4.6 - n, (-1.4 + 2.8 * u, 0, 2)); o.data.energy = 190 * math.sin(math.pi * u) * (1 + .5 * on)
    if i < 0:
        c = key_at(t, [(0, (-.7, -11.0, 1.5, 0, 2.75, 64)), (3.4, (.3, -9.8, 1.7, 0, 2.7, 64))])
    elif i < 3:
        d = (1, -1, 1)[i]; c = key_at(q, [(0, (1.7 * d, -9.6, 1.3, 0, 2.65, 62)), (4.8, (-.9 * d, -9.0, 1.9, 0, 2.6, 62))])
    else:
        c = key_at(t, [(END, (0, -9.0, 1.2, 0, 2.7, 62)), (CTA, (1.3, -10.2, 1.8, 0, 2.75, 62)), (25, (-.6, -10.8, 1.6, 0, 2.8, 62))])
    cam.location = c[:3]; aim(cam, (c[3], 0, c[4])); cam.data.lens = c[5]


frames(sys.argv, frame, FPS)
