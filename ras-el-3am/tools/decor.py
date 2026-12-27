"""Details shared by the 3D scenes: drawn textures (zellige, cobbles, wood, snake scales), plants, lanterns, a cat, grass, dust in the light."""
import os
from PIL import Image, ImageDraw, ImageFilter
from kit3d import *

TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out", "tex")
rgb8 = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def noise(h, w, cell, seed, octaves=4):
    """Smooth noise that repeats at the edges, 0 to 1."""
    r, out, amp = np.random.default_rng(seed), np.zeros((h, w)), 1.0
    ch, cw = cell if isinstance(cell, tuple) else (cell, cell)
    for _ in range(octaves):
        g = r.random((max(1, h // ch), max(1, w // cw)))
        y, x = np.arange(h) / h * g.shape[0], np.arange(w) / w * g.shape[1]
        i, j = y.astype(int), x.astype(int); fy, fx = (y - i)[:, None], (x - j)[None]
        fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx); i2, j2 = (i + 1) % g.shape[0], (j + 1) % g.shape[1]
        out += amp * ((g[i][:, j] * (1 - fx) + g[i][:, j2] * fx) * (1 - fy) + (g[i2][:, j] * (1 - fx) + g[i2][:, j2] * fx) * fy)
        amp *= .5; ch, cw = max(2, ch // 2), max(2, cw // 2)
    return (out - out.min()) / (out.max() - out.min())


def _zellige():
    n, k = 512, 3; N = n * k; im, hm = Image.new("RGB", (N, N), rgb8("#C9C2B2")), Image.new("L", (N, N), 60); d, e = ImageDraw.Draw(im), ImageDraw.Draw(hm)

    def poly(c, P, col):
        P = [(c[0] + x * N, c[1] + y * N) for x, y in P]; d.polygon(P, rgb8(col)); e.polygon(P, 220)
    star = lambda R, r, a0=0, m=8: [((R if i % 2 == 0 else r) * math.cos(a0 + i * math.pi / m), (R if i % 2 == 0 else r) * math.sin(a0 + i * math.pi / m)) for i in range(2 * m)]
    for cx in (0, 1):
        for cy in (0, 1):
            poly((cx * N, cy * N), star(.235, .165, math.pi / 8), "#0D7A56"); poly((cx * N, cy * N), star(.10, .075), "#E9E3D3")
    c = (N / 2, N / 2)
    for i in range(8):                                                          # petals between the stars
        a = i * math.pi / 4; q = lambda r, b: (r * math.cos(a + b), r * math.sin(a + b))
        poly(c, [q(.262, 0), q(.345, .27), q(.455 if i % 2 == 0 else .425, 0), q(.345, -.27)], "#F1ECDF" if i % 2 == 0 else "#1F5F9A")
    poly(c, star(.245, .172), "#1F5F9A"); poly(c, star(.125, .092, math.pi / 8), "#E0A640"); poly(c, star(.05, .036), "#F1ECDF")
    im, hm = im.resize((n, n), Image.LANCZOS), hm.resize((n, n), Image.LANCZOS)
    a = np.asarray(im, float) * (.80 + .28 * noise(n, n, 64, 4)[..., None])
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), hm


def _cobbles():
    n = 1024; r = np.random.default_rng(8); im, hm = Image.new("RGB", (n, n), (34, 36, 40)), Image.new("L", (n, n), 0); d, e = ImageDraw.Draw(im), ImageDraw.Draw(hm); rows, cols = 10, 7; H, Wd = n / rows, n / cols
    for i in range(rows):
        for j in range(-1, cols + 1):
            q = np.random.default_rng(100 * i + (j % cols)); x0, y0 = (j + .5 * (i % 2)) * Wd, i * H; m = 5 + q.random(4) * 5; v = 86 + q.random() * 58; t = q.random() * 10
            b = (x0 + m[0], y0 + m[1], x0 + Wd - m[2], y0 + H - m[3]); d.rounded_rectangle(b, 26, (int(v + t), int(v + 2), int(v + 8 - t / 2))); e.rounded_rectangle(b, 26, int(185 + q.random() * 70))
    a = np.asarray(im, float) * (.62 + .62 * noise(n, n, 48, 3, 5)[..., None]); h = np.asarray(hm.filter(ImageFilter.GaussianBlur(7)), float) * (.86 + .14 * noise(n, n, 24, 5)); h[0], h[-1] = h[1], h[-2]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), Image.fromarray(np.clip(h, 0, 255).astype(np.uint8))


def _wood():
    h, w = 512, 2048; y = np.arange(h)[:, None] / h; g = noise(h, w, (128, 512), 2, 3); f = noise(h, w, (4, 256), 9, 3)
    ring = .5 + .5 * np.sin((y * 9 + g * 3.4) * 2 * math.pi); v = np.clip(.30 + .42 * ring + .38 * (f - .5), 0, 1)[..., None]
    gap = np.ones((h, 1)); gap[(np.arange(h) % 256) < 4] = .25
    c = (np.array(rgb8("#3A1D0E")) + (np.array(rgb8("#8F5529")) - np.array(rgb8("#3A1D0E"))) * v) * gap[..., None]
    return Image.fromarray(c.astype(np.uint8)), Image.fromarray(np.clip(255 * v[..., 0] * gap, 0, 255).astype(np.uint8))


def _scales():
    n = 256; y, x = np.mgrid[0:n, 0:n] / n; a, b = (x + y) % 1, (x - y) % 1; d = np.minimum(np.minimum(a, 1 - a), np.minimum(b, 1 - b)) * 2
    lean = (x * 1.0) % 1; h = np.clip(d * 2.2, 0, 1) ** .6 * (.72 + .28 * lean); c = .52 + .48 * np.clip(d * 3.2, 0, 1)
    return Image.fromarray((np.repeat(c[..., None], 3, 2) * 255).astype(np.uint8)), Image.fromarray((h * 255).astype(np.uint8))


def _stone():
    n = 512; a = noise(n, n, 128, 21, 6); c = .55 + .6 * a; crack = np.abs(noise(n, n, 128, 33, 4) - .5) < .006; h = noise(n, n, 32, 5, 5) * .7 + .3; c = np.where(crack, c * .35, c); h = np.where(crack, 0, h)
    return Image.fromarray(np.clip(np.stack([c * 150, c * 150, c * 158], -1), 0, 255).astype(np.uint8)), Image.fromarray((np.clip(h, 0, 1) * 255).astype(np.uint8))


def images(kind):
    """(colour, height) pictures of a texture, drawn once and kept in out/tex."""
    os.makedirs(TEX, exist_ok=True); P = [os.path.join(TEX, f"{kind}_{q}.png") for q in "ch"]
    if not all(map(os.path.exists, P)):
        for im, p in zip(globals()["_" + kind](), P):
            im.save(f"{p}.{os.getpid()}.png"); os.replace(f"{p}.{os.getpid()}.png", p)
    c, h = (bpy.data.images.load(p, check_existing=True) for p in P); h.colorspace_settings.name = "Non-Color"
    return c, h


def textured(name, kind, size=1.0, plane="xy", rough=.5, coat=0.0, bump=.3, dist=.03, tint=None, uv=False, wet=None, flat=None):
    """Material with a drawn texture; `size` = width of one repeat. plane: which two axes carry it. wet=(amount, ripple size): puddles. Returns (material, ripple clock or None)."""
    m = mat(name, BONE, rough, coat=coat); nt = m.node_tree; N, L, p = nt.nodes.new, nt.links.new, nt.nodes["Principled BSDF"]; col, hei = images(kind); asp = col.size[1] / col.size[0]
    co, sep, com = N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeCombineXYZ"); L(co.outputs["UV" if uv else "Object"], sep.inputs[0])
    sx, sy = size if isinstance(size, tuple) else (size, size * asp)
    for k, (ax, s) in enumerate(zip(plane, (sx, sy))):
        q = N("ShaderNodeMath"); q.operation = "DIVIDE"; q.inputs[1].default_value = s; L(sep.outputs["xyz".index(ax)], q.inputs[0]); L(q.outputs[0], com.inputs[k])
    a, b = N("ShaderNodeTexImage"), N("ShaderNodeTexImage"); a.image, b.image = col, hei; L(com.outputs[0], a.inputs[0]); L(com.outputs[0], b.inputs[0])
    out = a.outputs[0]
    if flat:                                                                    # one colour, a little darker in the grain
        gr = N("ShaderNodeMapRange"); gr.inputs["To Min"].default_value = .55; L(b.outputs[0], gr.inputs["Value"]); L(gr.outputs[0], (fm := N("ShaderNodeMix")).inputs[0]); fm.data_type = "RGBA"; A, B = [x for x in fm.inputs if x.type == "RGBA"][:2]; A.default_value, B.default_value = (0, 0, 0, 1), (*lin(flat), 1); out = [x for x in fm.outputs if x.type == "RGBA"][0]
    if tint:
        mx = N("ShaderNodeMix"); mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"; mx.inputs[0].default_value = 1; A, B = [x for x in mx.inputs if x.type == "RGBA"][:2]; B.default_value = (*lin(tint), 1); L(out, A); out = [x for x in mx.outputs if x.type == "RGBA"][0]
    bm = N("ShaderNodeBump"); bm.inputs["Strength"].default_value, bm.inputs["Distance"].default_value = bump, dist; L(b.outputs[0], bm.inputs["Height"]); L(bm.outputs[0], p.inputs["Normal"]); clock = None
    if wet:
        amount, rs = wet; big, rip, rb = N("ShaderNodeTexNoise"), N("ShaderNodeTexNoise"), N("ShaderNodeBump"); big.inputs["Scale"].default_value = .42; big.inputs["Detail"].default_value = 3; rip.noise_dimensions = "4D"; rip.inputs["Scale"].default_value = rs; rip.inputs["Detail"].default_value = 2; clock = rip.inputs["W"]
        L(co.outputs["Object"], big.inputs["Vector"]); L(co.outputs["Object"], rip.inputs["Vector"])
        ma = N("ShaderNodeMapRange"); ma.inputs["From Min"].default_value, ma.inputs["From Max"].default_value = 1 - amount - .10, 1 - amount + .06; L(big.outputs[0], ma.inputs["Value"]); mask = ma.outputs[0]
        ro = N("ShaderNodeMapRange"); ro.inputs["To Min"].default_value, ro.inputs["To Max"].default_value = rough, .05; L(mask, ro.inputs["Value"]); L(ro.outputs[0], p.inputs["Roughness"])
        st = N("ShaderNodeMapRange"); st.inputs["To Min"].default_value, st.inputs["To Max"].default_value = bump, bump * .10; L(mask, st.inputs["Value"]); L(st.outputs[0], bm.inputs["Strength"])
        rb.inputs["Strength"].default_value, rb.inputs["Distance"].default_value = .14, .2; L(rip.outputs[0], rb.inputs["Height"]); L(rb.outputs[0], p.inputs["Coat Normal"]); L(rb.outputs[0], bm.inputs["Normal"])
        cw = N("ShaderNodeMapRange"); cw.inputs["To Min"].default_value, cw.inputs["To Max"].default_value = .12, 1.0; L(mask, cw.inputs["Value"]); L(cw.outputs[0], p.inputs["Coat Weight"]); p.inputs["Coat Roughness"].default_value = .04
        dk = N("ShaderNodeMix"); dk.data_type, dk.blend_type = "RGBA", "MULTIPLY"; A, B = [x for x in dk.inputs if x.type == "RGBA"][:2]; B.default_value = (.42, .44, .48, 1); L(mask, dk.inputs[0]); L(out, A); out = [x for x in dk.outputs if x.type == "RGBA"][0]
    L(out, p.inputs["Base Color"])
    return m, clock


def rough_up(m, scale=6, strength=.25, dist=.05, detail=5):
    """Uneven surface (plaster, cloth, clay) on an existing material."""
    nt = m.node_tree; N, L = nt.nodes.new, nt.links.new; c, t, b = N("ShaderNodeTexCoord"), N("ShaderNodeTexNoise"), N("ShaderNodeBump"); t.inputs["Scale"].default_value, t.inputs["Detail"].default_value = scale, detail; b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = strength, dist
    L(c.outputs["Object"], t.inputs["Vector"]); L(t.outputs[0], b.inputs["Height"]); L(b.outputs[0], nt.nodes["Principled BSDF"].inputs["Normal"])
    return m


def tube_uv(o, n, along):
    """UV for a mesh made of rings of n points: u along (one value a ring), v around."""
    me = o.data; uv = me.uv_layers.new(name="UVMap"); d = np.zeros(len(me.loops) * 2); k = 0
    for f in me.polygons:
        V = [me.loops[i].vertex_index for i in f.loop_indices]; J = [v % n for v in V]; wrap = 0 in J and n - 1 in J
        for v, j in zip(V, J):
            d[k:k + 2] = along[min(v // n, len(along) - 1)], (n if wrap and j == 0 else j) / n; k += 2
    uv.data.foreach_set("uv", d.astype(np.float32))


# ------------------------------------------------------------------ things
def rocks(spots, m, seed=1, seg=12):
    """Pebbles in one mesh. spots: (x, y, radius)."""
    r = np.random.default_rng(seed); V, F = [], []; a = np.linspace(-math.pi / 2, math.pi / 2, seg // 2 + 1); q = np.linspace(0, 2 * math.pi, seg, endpoint=False)
    for x, y, s in spots:
        b = len(V); w = r.random(6) * 6.3; sq = (.8 + .5 * r.random(), .8 + .4 * r.random(), .45 + .3 * r.random())
        for u in a:
            for v in q:
                k = s * (1 + .13 * math.sin(2 * v + w[0]) + .10 * math.sin(3 * u + w[1]) + .06 * math.sin(5 * v + w[2]))
                V.append((x + k * sq[0] * math.cos(u) * math.cos(v), y + k * sq[1] * math.cos(u) * math.sin(v), k * sq[2] * (math.sin(u) + .55)))
        F += [(b + i * seg + j, b + i * seg + (j + 1) % seg, b + (i + 1) * seg + (j + 1) % seg, b + (i + 1) * seg + j) for i in range(len(a) - 1) for j in range(seg)]
    return mesh("rocks", V, F, m, True)


class Grass:
    """Blades that move in the wind. spots: (x, y, height, width)."""

    def __init__(self, spots, m, seed=2, curl=.5):
        r = np.random.default_rng(seed); S = np.array(spots, float); self.n = len(S); self.S = S; self.a, self.ph = r.random(self.n) * 6.3, r.random(self.n) * 6.3; self.c = curl * (.3 + r.random(self.n)); self.k = 6
        F = [(b * 12 + 2 * i, b * 12 + 2 * i + 1, b * 12 + 2 * i + 3, b * 12 + 2 * i + 2) for b in range(self.n) for i in range(5)]; self.o = mesh("grass", self.shape(0).reshape(-1, 3), F, m, True)

    def shape(self, t):
        u = np.linspace(0, 1, self.k)[None]; x, y, h, w = self.S.T[:, :, None]; bend = self.c[:, None] * h * u ** 2 + .07 * h * u ** 2 * np.sin(t * 1.5 + self.ph[:, None] + x * .5)
        cx, cy, cz = x + bend * np.cos(self.a)[:, None], y + bend * np.sin(self.a)[:, None] * .5, h * u * (1 - .18 * self.c[:, None] * u); hw = w * (1 - u ** 1.6) * .5 + .002
        return np.stack([np.stack([cx - hw, cy, cz], -1), np.stack([cx + hw, cy, cz], -1)], 2)

    def move(self, t):
        self.o.data.vertices.foreach_set("co", self.shape(t).astype(np.float32).ravel()); self.o.data.update()


class Dust:
    """Specks that float in the light."""

    def __init__(self, n, box_, m, size=.02, seed=4):
        r = np.random.default_rng(seed); self.lo, self.hi = np.array(box_[0], float), np.array(box_[1], float); self.p, self.v = r.random((n, 3)), (r.random((n, 3)) - .5) * (.05, .05, .03) + (0, 0, .006); self.s = size * (.4 + r.random(n) ** 2 * 1.4); self.f = r.random(n) * 6.3
        self.u = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float); T = [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]
        self.o = mesh("dust", self.shape(0), [tuple(6 * i + q for q in f) for i in range(n) for f in T], m, True)

    def shape(self, t):
        c = self.lo + (self.hi - self.lo) * ((self.p + self.v * t + .012 * np.sin(t * .7 + self.f)[:, None]) % 1); tw = self.s * (.75 + .25 * np.sin(t * 2.2 + self.f))
        return (c[:, None] + self.u[None] * tw[:, None, None]).reshape(-1, 3)

    def move(self, t):
        self.o.data.vertices.foreach_set("co", self.shape(t).astype(np.float32).ravel()); self.o.data.update()


def pot(loc, h=.55, r=.30, leaves=26, spread=.75, tall=1.15, clay="#B5562F", seed=0, parent=None):
    """Terracotta pot with a leafy plant."""
    e = empty(loc, parent); c = rough_up(mat("clay", clay, .55, coat=.15), 14, .2, .02)
    lathe([(.001, 0), (r * .68, 0), (r * .92, h * .80), (r * 1.06, h * .80), (r * 1.08, h), (r * .92, h), (r * .88, h * .9), (.001, h * .9)], c, 32, parent=e); q = np.random.default_rng(seed); V, F = [], []
    for i in range(leaves):
        a, up, L = q.random() * 6.3, .35 + .9 * q.random(), tall * (.55 + .5 * q.random()); d = np.array([math.cos(a), math.sin(a), 0]); s = np.array([-math.sin(a), math.cos(a), 0]); b = len(V)
        for k in range(7):
            u = k / 6; p = d * (spread * L * u * (1.25 - up * .6)) + np.array([0, 0, h * .9 + L * (up * u - .55 * u * u * (1.3 - up * .7))]); wd = .085 * L * math.sin(math.pi * min(1, u * .92 + .06)) + .004
            V += [tuple(p - s * wd), tuple(p + (0, 0, -.012 * L)), tuple(p + s * wd)]
        for k in range(6):
            for z in (0, 1):
                F.append((b + 3 * k + z, b + 3 * k + z + 1, b + 3 * k + z + 4, b + 3 * k + z + 3))
    mesh("leaves", V, F, mat("leaf", "#2F8F4E", .35, coat=.35), True, parent=e)
    return e


def lantern(loc, s=1.0, parent=None):
    """Brass lantern hanging from loc. Returns (hinge, glass emission socket)."""
    e = empty(loc, parent); e.scale = (s,) * 3; br, gl = mat("lbrass", "#C98B35", .22, metal=1), mat("lglass", "#FFB75A", .3, 5)
    lathe([(.012, 0), (.012, -.70)], br, 8, parent=e); lathe([(.001, -.66), (.05, -.70), (.09, -.80), (.24, -.92), (.25, -.95), (.001, -.95)], br, 12, parent=e); lathe([(.20, -.95), (.235, -1.10), (.235, -1.32), (.17, -1.48)], gl, 6, parent=e); lathe([(.18, -1.46), (.19, -1.52), (.10, -1.58), (.04, -1.68), (.001, -1.72)], br, 12, parent=e)
    for i in range(6):
        a = i * math.pi / 3; P = [(.20, -.95), (.24, -1.10), (.24, -1.32), (.175, -1.48)]; o = pipe([(x, 0, z) for x, z in P], .014, br, 8, parent=e); o.rotation_euler = (0, 0, a)
    for z, r in ((-1.10, .245), (-1.32, .245)):
        lathe([(r, z - .012), (r + .012, z), (r, z + .012)], br, 6, parent=e)
    return e, gl.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]


def cat(loc, turn=0, color="#E08A3A", s=1.0):
    """Sitting cat, .62 tall, seen from behind when turn = 0. Returns (root, tail, head)."""
    e = empty(loc); e.rotation_euler = (0, 0, turn); e.scale = (s,) * 3; f = mat("fur", color, .55, coat=.15); w = mat("fur2", BONE, .5); k = mat("catk", INK, .15, coat=1)
    lathe([(.001, 0), (.15, 0), (.175, .08), (.155, .22), (.105, .34), (.07, .40), (.001, .42)], f, 28, scale=(1, 1.1, 1), parent=e); h = empty((0, .03, .47), e); ball(.115, f, (0, 0, 0), (1.05, .95, .92), h, 24)
    for d in (-1, 1):
        lathe([(.045, 0), (.001, .10)], f, 10, loc=(d * .065, 0, .075), rot=(0, d * .28, 0), parent=h); ball(.018, k, (d * .042, .104, .015), parent=h, seg=10); ball(.045, w, (d * .06, .17, .02), (1, 1.4, .7), e, 12)
    ball(.035, w, (0, .10, -.03), (1.2, .8, .8), h, 12); ball(.012, mat("nose", "#E5698A", .4), (0, .132, -.018), parent=h, seg=8)
    a = np.linspace(0, 1, 16); t = empty((.05, -.12, .05), e); pipe(np.c_[.10 + .28 * a, 0 * a, .02 + .20 * a ** 2 * np.sin(a * 3)], .030, f, 10, parent=t)
    return e, t, h


def crate(loc, fruit, seed=0, turn=0, w=.62):
    e = empty(loc); e.rotation_euler = (0, 0, turn); c = textured("crate", "wood", 1.2, "xz", .6, bump=.3)[0]; q = np.random.default_rng(seed); f = mat("fruit", fruit, .32, coat=.5)
    for z in (.06, .17, .28):
        for y in (-.21, .21):
            box((w, .025, .085), c, .006, loc=(0, y, z), parent=e)
        for x in (-1, 1):
            box((.025, .42, .085), c, .006, loc=(x * w / 2, 0, z), parent=e)
    V = [(q.random() * (w - .16) - (w - .16) / 2, q.random() * .28 - .14, .28 + .10 * q.random()) for _ in range(16)]
    for i, p in enumerate(V):
        ball(.068, f, p, seg=14, parent=e)
    return e


def garland(a, b, sag, n, colors=("#FFC46B",), s=.055):
    """String of small bulbs between two points. Returns the emission sockets (one per colour)."""
    a, b = np.array(a, float), np.array(b, float); u = np.linspace(0, 1, 40); P = a + (b - a) * u[:, None]; P[:, 2] -= sag * 4 * u * (1 - u); w = pipe(P, .010, mat("cable", "#0B0C0E", .6), 6); M = [mat(f"bulb{i}", c, .3, 7) for i, c in enumerate(colors)]
    for i in range(n):
        q = (i + .5) / n; p = a + (b - a) * q; p[2] -= sag * 4 * q * (1 - q) + .07; ball(s, M[i % len(M)], tuple(p), (1, 1, 1.25), seg=12)
    return [m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"] for m in M]


def tree(loc, h=4.0, seed=0, m=None, lean=0.0):
    """Bare tree in one mesh, drawn in the x-z plane with a little depth."""
    r = np.random.default_rng(seed); V, F, n = [], [], 7

    def limb(p, a, L, w, d):
        P = [np.array(p, float)]; ang = a
        for _ in range(6):
            ang += (r.random() - .5) * .38; P.append(P[-1] + L / 6 * np.array([math.sin(ang), (r.random() - .5) * .25, math.cos(ang)]))
        b = len(V); q = np.linspace(0, 2 * math.pi, n, endpoint=False)
        for i, c in enumerate(P):
            k = w * (1 - .55 * i / 6); V.extend(tuple(c + k * np.array([math.cos(v), math.sin(v), 0])) for v in q)
        F.extend((b + i * n + j, b + i * n + (j + 1) % n, b + (i + 1) * n + (j + 1) % n, b + (i + 1) * n + j) for i in range(6) for j in range(n))
        if d > 0:
            for i in ((3, 4, 5, 6) if d > 1 else (4, 6)):
                limb(P[i], ang + (1 if r.random() > .5 else -1) * (.45 + .5 * r.random()), L * (.42 + .2 * r.random()), w * .48, d - 1)
    limb((0, 0, 0), lean, h * .62, h * .045, 3)
    return mesh("tree", V, F, m or mat("bark", "#17131F", .8), True, loc=loc)
