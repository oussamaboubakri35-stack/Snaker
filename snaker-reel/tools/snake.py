"""The snake: a fully procedural character. Computes every vertex for every frame with
numpy and stores it in a PC2 point cache, so Blender plays it back with real motion blur."""
import math
import struct

import numpy as np

from timeline import (BONK, CAP, D, DEFLATE, FPS, GROW, HIT, NFRAMES, POPS, R, S_LAND, SNAP,
                      SPIN, SWEEP, SWITCH, TAG, Z, ring, track)

LANE = -0.42            # y of the body on a ledge
BODY, NECK = 3.3, 0.95  # lengths
NB, NN, M = 120, 44, 24 # rings on body, rings on neck, points around


def unit(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


# --------------------------------------------------------------------------- path
def catmull(P, n=26):
    P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]
        for u in np.linspace(0, 1, n, endpoint=False):
            out.append(.5 * ((2 * b) + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u
                             + (3 * b - a - 3 * c + d) * u ** 3))
    out.append(P[-2])
    return np.array(out)


def build_path():
    pts, ups = [], []

    def add(x, y, z, up):
        pts.append((x, y, z)); ups.append(up)
    up = (0, 0, 1)
    for x, y in ((4.4, -1.5), (3.4, -1.1), (2.5, -1.2), (1.65, -.80), (.85, -1.08), (.1, -.80), (-.6, -1.02), (-1.15, -.85)):
        add(x, y, R, up)
    side = -1
    add(-1.5, -.45, R + .08, (-.6, 0, .8))
    for k in range(1, 8):
        z0, z1, sx = Z[k - 1], Z[k], side
        for f in ((.35, .75) if k > 1 else (.3, .55, .8)):
            add(1.52 * sx, -.3, z0 + (z1 - z0) * f, (sx, 0, 0))
        add(1.47 * sx, -.34, z1 + .02, (sx * .8, 0, .6))
        for x, y in ((1.15, .02), (.6, -.05), (0, .04), (-.6, -.05), (-1.15, .02)):
            add(x * sx, LANE + y, z1 + R, up)
        if k < 7:
            add(-1.47 * sx, -.34, z1 + .3, (-sx * .8, 0, .6))
        side = -side
    P = catmull(np.array(pts))
    U = catmull(np.array(ups, float))
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    return s, P, unit(U)


S_, P_, U_ = build_path()


def on_path(s):
    s = np.clip(np.atleast_1d(s), 0, S_[-1])
    p = np.stack([np.interp(s, S_, P_[:, i]) for i in range(3)], 1)
    u = np.stack([np.interp(s, S_, U_[:, i]) for i in range(3)], 1)
    q = np.stack([np.interp(np.clip(s + .03, 0, S_[-1]), S_, P_[:, i]) for i in range(3)], 1)
    o = np.stack([np.interp(np.clip(s - .03, 0, S_[-1]), S_, P_[:, i]) for i in range(3)], 1)
    return p, unit(q - o), unit(u)


def station(k, x):
    """Arc length where the path crosses x (in travel units) on floor k."""
    ok = np.abs(P_[:, 2] - (Z[k] + R)) < .06
    if k == 0:
        ok &= S_ < 9
    i = np.where(ok)[0]
    return S_[i[np.argmin(np.abs(P_[i, 0] - x * D[k]))]]


# --------------------------------------------------------------------------- performance
st = {0: station(0, .52), **{k: station(k, -.66) for k in range(1, 8)}}
sb = track([
    (0, st[0]), (3.70, st[0]), (4.55, st[1]),
    (5.95, st[1]), (6.70, st[2]), (SWEEP - .05, st[2]), (SWEEP + .42, st[2] + 1.0, "out"),
    (8.32, st[2] + 1.0), (9.02, st[3]),
    (10.52, st[3]), (11.22, st[4]),
    (12.95, st[4]), (13.62, st[5]),
    (15.18, st[5]), (15.90, st[6]),
    (17.52, st[6]), (18.30, st[7]), (30, st[7]),
])
# 1 = neck raised, facing the action; 0 = head follows the path
_moves = [(3.70, 4.55), (5.95, 6.70), (8.32, 9.02), (10.52, 11.22), (12.95, 13.62), (15.18, 15.90), (17.52, 18.30)]
_r = [(0, 1.0)]
for a, b in _moves:
    _r += [(a, 1.0), (a + .22, 0.0), (b - .28, 0.0), (b + .10, 1.0, "back")]
rise = track(_r)

# head: floor, then (x toward the props, y, height above floor), yaw toward the props, pitch, roll
HOME = (-.70, -.62, .92)
_h = [
    (0.00, 0, (0.74, -1.28, .98), .30, .12, .05),
    (SNAP, 0, (0.74, -1.28, .98), .55, .22, .05),
    (SNAP + .14, 0, (0.78, -1.26, 1.16), .75, .34, .0),
    (HIT, 0, (0.72, -1.28, 1.0), .75, -.12, .0),
    (HIT + .12, 0, (0.94, -1.26, 1.18), .62, -.22, -.10),
    (1.90, 0, (0.84, -1.28, 1.02), .62, -.20, -.12),
    (2.20, 0, (0.77, -1.32, 1.02), -.05, .02, .10),
    (3.00, 0, (0.77, -1.32, 1.02), -.05, .02, .10),
    (3.18, 0, (0.77, -1.40, .88), -.05, -.12, .0),
    (3.40, 0, (0.77, -1.32, 1.06), -.05, .08, .0),
    (3.75, 0, (0.77, -1.32, 1.02), -.05, .05, .0),
    # 1 one font
    (4.45, 1, HOME, .55, -.05, .08),
    (4.80, 1, (-.68, -.62, 1.10), .45, .05, .05),
    (BONK, 1, (-.42, -.66, .36), .60, -.45, .0, "in"),
    (BONK + .14, 1, (-.48, -.66, .62), .60, -.2, .0),
    (5.55, 1, (-.70, -.62, .96), .55, -.02, -.10),
    (5.95, 1, (-.70, -.66, .92), .05, .05, .12),
    # 2 two colors
    (6.62, 2, HOME, .55, -.12, .10),
    (SWEEP - .18, 2, (-.62, -.60, 1.02), .75, -.1, .05),
    (SWEEP, 2, (.02, -.46, 1.02), 1.10, -.35, .0),
    (SWEEP + .10, 2, (.16, -.24, .52), 1.35, -.1, .0, "lin"),
    (SWEEP + .36, 2, (1.16, -.32, .52), 1.35, .0, .0, "lin"),
    (SWEEP + .75, 2, (.62, -.66, .98), -.35, .05, -.12),
    (8.32, 2, (.62, -.68, .94), -.20, .08, -.12),
    # 3 logo small
    (8.95, 3, HOME, .55, .02, .08),
    (POPS[1], 3, (-.74, -.60, .98), .60, .05, .05),
    (POPS[2], 3, (-.74, -.60, .92), .60, -.10, .05),
    (POPS[2] + .30, 3, (-.60, -.62, .56), .85, -.42, .16),
    (10.30, 3, (-.60, -.62, .56), .85, -.42, .16),
    (10.55, 3, (-.68, -.64, .90), .10, .05, .0),
    # 4 price
    (11.15, 4, HOME, .60, .05, .08),
    (11.72, 4, (-.78, -.60, .92), .70, .08, .12),
    (TAG - .02, 4, (-.36, -.52, .92), .95, .02, .0, "in"),
    (TAG + .22, 4, (-.74, -.62, .96), .70, .10, .0),
    (12.72, 4, (-.72, -.62, .98), .60, .10, -.10),
    (13.00, 4, (-.70, -.66, .94), .05, .05, .0),
    # 5 captions
    (13.55, 5, HOME, .60, .0, .08),
    (13.88, 5, (-.74, -.60, .84), .70, .0, .10),
    (CAP[0], 5, (-.26, -.56, .70), .95, .0, .0, "in"),
    (CAP[0] + .20, 5, (-.70, -.62, .92), .65, .02, .0),
    (14.85, 5, (-.72, -.62, .98), .55, .05, -.12),
    (15.22, 5, (-.70, -.66, .94), .05, .05, .0),
    # 6 same look
    (15.85, 6, HOME, .55, -.10, .08),
    (SPIN - .22, 6, (-.80, -.58, .74), .75, -.15, .08),
    (SPIN, 6, (-.34, -.66, .34), .95, -.05, .0, "in"),
    (SPIN + .25, 6, (-.72, -.62, .92), .65, -.08, .0),
    (17.20, 6, (-.70, -.64, .98), .50, .0, -.10),
    (17.55, 6, (-.70, -.66, .94), .05, .05, .0),
    # roof: bigger logo pushes the snake off
    (18.25, 7, (-.62, -.62, .92), .0, .05, .06),
    (19.20, 7, (-.62, -.64, .94), .10, .05, -.06),
    (GROW[0], 7, (-.62, -.62, .94), .60, .05, .0),
    (GROW[0] + .16, 7, (-.80, -.66, .92), .60, .10, .10),
    (GROW[1], 7, (-.80, -.66, .92), .65, .15, .05),
    (GROW[1] + .16, 7, (-1.08, -.72, .90), .70, .22, .20),
    (GROW[2], 7, (-1.08, -.72, .90), .60, .22, .20),
    (GROW[2] + .18, 7, (-1.52, -.84, .74), .25, .10, .55),
    (DEFLATE - .05, 7, (-1.50, -.86, .72), -.10, .05, .50),
    (DEFLATE + .28, 7, (-.60, -.64, .98), .0, .05, .0, "back"),
    (22.85, 7, (-.60, -.66, .94), .0, .0, .06),
    (SIGN_ := 23.45, 7, (-.60, -.62, .98), .10, .30, .0),
    (24.4, 7, (-.60, -.64, .94), .0, .08, -.05),
    (26.6, 7, (-.60, -.64, .96), .0, .05, .05),
]


def _world(k, p):
    if k == 0:                                   # ground pose is given in world space, mirrored x
        return (-p[0] + .0, p[1], p[2])
    return (p[0] * D[k], p[1], p[2] + Z[k])


def _hk(i):
    out = []
    for key in _h:
        t, k, p, yaw, pit, rol = key[:6]
        d = 1 if k == 0 else D[k]
        v = _world(k, p) if i == 0 else (yaw * d, pit, rol * d)
        out.append((t, v, key[6] if len(key) > 6 else "io"))
    return track(out)


head_pos, head_rot = _hk(0), _hk(1)

lid = track([      # 0 open, 1 closed
    (0, 0.0), (2.55, 0.0), (2.62, 1.0), (2.72, 0.0),
    (4.62, 0.0), (4.70, 1.0), (4.80, 0.0), (BONK - .05, 0), (BONK, 1.0), (BONK + .10, 1.0), (BONK + .22, 0.0),
    (7.60, 0.0), (7.70, .38), (8.25, .38), (8.35, 0.0),
    (POPS[2] + .05, 0.0), (POPS[2] + .25, .52), (10.28, .52), (10.42, 0.0),
    (11.45, 0.0), (11.60, .42), (TAG - .05, .42), (TAG + .05, 0.0),
    (13.72, 0), (13.80, 1), (13.90, 0), (15.0, 0), (15.08, 1), (15.18, 0),
    (17.28, 0), (17.36, 1), (17.46, 0), (18.75, 0), (18.83, 1), (18.93, 0),
    (DEFLATE + .20, 0.0), (DEFLATE + .45, .50), (22.70, .50), (22.85, 0.0),
    (24.7, 0), (24.78, 1), (24.88, 0), (25.9, 0), (25.98, 1), (26.08, 0),
    (28.2, 0), (28.28, 1), (28.38, 0), (29.3, 0), (29.38, 1), (29.48, 0),
])
smile = track([    # -1 worried, 1 happy
    (0, .1), (SNAP, .1), (SNAP + .1, -1), (3.0, -.8), (3.3, .5), (5.2, .2), (5.6, 1), (6.6, -.2), (SWEEP + .7, 1),
    (8.9, .3), (10.0, .3), (10.4, 1), (11.3, -.8), (TAG, -.6), (TAG + .5, 1), (13.4, .2), (14.4, 1), (15.6, -.3),
    (17.0, 1), (GROW[0], .4), (GROW[0] + .2, -.8), (DEFLATE, -1), (DEFLATE + .4, -.35), (22.8, -.3), (23.6, 1), (30, 1)])
mouth_open = track([   # startled "o"
    (0, 0), (SNAP + .04, 0), (SNAP + .14, 1), (2.0, .8), (2.2, 0), (GROW[1], 0), (GROW[1] + .15, .8),
    (DEFLATE, .8), (DEFLATE + .1, 0), (S_LAND - .1, 0), (S_LAND + .08, .9), (S_LAND + .5, 0), (30, 0)])
_flicks = (2.35, 3.52, 5.72, 8.05, 11.3, 13.1, 15.3, 18.6, 23.9, 28.6, 29.55)


def tongue(t):
    v = 0.0
    for f in _flicks:
        if f < t < f + .42:
            v = max(v, math.sin(math.pi * (t - f) / .42) * (1 + .15 * math.sin(60 * (t - f))))
    return v


eye_big = track([(0, 1), (SNAP + .02, 1), (SNAP + .12, 1.18), (2.2, 1.1), (2.6, 1), (GROW[0], 1), (GROW[0] + .15, 1.15),
                 (DEFLATE, 1.2), (DEFLATE + .2, 1), (30, 1)])


# --------------------------------------------------------------------------- the letter S
CTA_X0 = 14.0                             # the ending plays on open ground, away from the tower
CTA_Y, CTA_X, CTA_S = -3.4, CTA_X0 - 2.46, 1.22
_sx = np.array([(-.50, .40), (-.40, .16), (-.08, .03), (.28, .10), (.47, .38), (.36, .68), (.0, .84),
                (-.35, 1.02), (-.47, 1.32), (-.28, 1.60), (.02, 1.68)], float)


def s_pose(t):
    c = catmull(np.c_[_sx[:, 0], np.zeros(len(_sx)), _sx[:, 1]], 20)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    q = np.linspace(0, s[-1], NB + NN)
    c = np.stack([np.interp(q, s, c[:, i]) for i in range(3)], 1)
    head = np.array([.36, -.05, 1.60])
    fall = max(0.0, (S_LAND - t) / .30)
    drop = 4.5 * fall ** 1.6
    sq = 1 - .22 * ring(t, S_LAND, 3.4, 6.5)
    wob = .05 * math.sin(2 * math.pi * .55 * t) if t > S_LAND + .5 else 0
    hop = sum(.16 * math.sin(math.pi * (t - a) / .28) for a in (28.55, 29.35) if a < t < a + .28)

    def tf(p):
        p = np.array(p, float) * CTA_S
        p[..., 0] = p[..., 0] * (1 + (1 - sq) * .6) + wob * p[..., 2] * .35
        p[..., 2] = p[..., 2] * sq + R * CTA_S + drop + hop
        return p + np.array([CTA_X, CTA_Y, 0])
    c = tf(c)
    tan = unit(np.gradient(c, axis=0))
    up = np.tile(np.array([0, 1.0, 0]), (len(c), 1))     # belly toward the camera would hide the pattern:
    up = -up                                             # show the patterned back instead
    yaw, pit = .10 * math.sin(1.7 * t), .02 + .06 * math.sin(2.3 * t)
    return c, tan, up, tf(head), (yaw, pit, -.10 + wob)


# --------------------------------------------------------------------------- pose at time t
def frame_from(rot):
    y, p, r = rot
    f = np.array([math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p)])
    u = np.array([0, 0, 1.0])
    side = unit(np.cross(f, u))
    u = np.cross(side, f)
    u, side = u * math.cos(r) + side * math.sin(r), side * math.cos(r) - u * math.sin(r)
    return f, u


def pose(t):
    if t >= SWITCH:
        c, tan, up, H, rot = s_pose(t)
        f, u = frame_from(rot)
        # last rings run into the back of the head
        back = H - f * .10
        k = np.linspace(0, 1, 14)[:, None] ** 1.5
        c[-14:] = c[-14:] * (1 - k) + back * k
        return c, unit(np.gradient(c, axis=0)), up, H, f, u, CTA_S
    s0, r = sb(t), rise(t)
    body, tb, ub = on_path(np.linspace(s0 - BODY, s0, NB))
    pn, tn, un = on_path(np.linspace(s0, s0 + NECK, NN + 1)[1:])
    hp, ht, hu = on_path(s0 + NECK + .12)
    # raised neck
    H1 = np.array(head_pos(t))
    H1 = H1 + np.array([.012 * math.sin(2.1 * t), .0, .018 * math.sin(3.3 * t)])
    f1, u1 = frame_from(head_rot(t))
    end = H1 - f1 * .10 - u1 * .10
    B, T0 = body[-1], tb[-1]
    span = np.linalg.norm(end - B)
    m0 = T0 * (1.35 * min(1.0, span)) + np.array([0, -.35, 0])
    m1 = unit(np.array([0, 0, 1.0]) + f1 * .55) * 1.15 * min(1.1, span)
    w = np.linspace(0, 1, NN + 1)[1:, None]
    h = ((2 * w ** 3 - 3 * w ** 2 + 1) * B + (w ** 3 - 2 * w ** 2 + w) * m0
         + (-2 * w ** 3 + 3 * w ** 2) * end + (w ** 3 - w ** 2) * m1)
    k = np.clip(r, 0, 1.12)
    neck = pn * (1 - k) + h * k
    back = np.array([0, 1.0, 0])
    uh = (1 - w) * ub[-1] + w * back
    un2 = un * (1 - k) + uh * k
    c = np.vstack([body, neck])
    up = np.vstack([ub, un2])
    for _ in range(4):                       # soften the join between body and neck
        a, b = NB - 12, NB + 12
        c[a:b] = .25 * c[a - 1:b - 1] + .5 * c[a:b] + .25 * c[a + 1:b + 1]
    H = hp[0] * (1 - k) + H1 * k
    f = unit(ht[0] * (1 - k) + f1 * k + 1e-6)
    u = hu[0] * (1 - k) + u1 * k
    u = unit(u - f * np.dot(u, f))
    return c, unit(np.gradient(c, axis=0)), up, H, f, u, 1.0


# --------------------------------------------------------------------------- mesh
HW, HL, HH = .285, .315, .235          # head half width, length, height


def head_surf(az, el, out=0.0):
    """Point on the head surface. az: 0 = straight ahead, el: up. Returns (right, forward, up)."""
    a, b, c = np.sin(az) * np.cos(el), np.cos(az) * np.cos(el), np.sin(el)
    w = 1 - .16 * np.clip(b, 0, 1) ** 2 + .05 * np.exp(-((np.abs(az) - 1.0) / .5) ** 2)
    x = HW * a * w
    y = HL * b
    z = HH * np.where(c < 0, c * .86, c * (1 + .06 * np.clip(-b, 0, 1)))
    n = np.stack([a / HW, b / HL, c / HH], -1)
    n = n / np.linalg.norm(n, axis=-1, keepdims=True)
    return np.stack([x, y, z], -1) + n * out, n


def grid_faces(nu, nv, off, wrap=True):
    F = []
    for i in range(nu - 1):
        for j in range(nv if wrap else nv - 1):
            j2 = (j + 1) % nv
            F.append((off + i * nv + j, off + i * nv + j2, off + (i + 1) * nv + j2, off + (i + 1) * nv + j))
    return F


def ellipsoid(center, normal, upv, rad, nu=12, nv=20, theta=math.pi, tilt0=0.0):
    """Ellipsoid with radii (side, normal, up). theta < pi gives an open cap from the top (eyelid)."""
    side = np.cross(normal, upv)
    th = np.linspace(tilt0, theta, nu)[:, None]
    ph = np.linspace(0, 2 * math.pi, nv, endpoint=False)[None]
    a = np.sin(th) * np.cos(ph) * rad[0]
    b = np.sin(th) * np.sin(ph) * rad[1]
    c = np.cos(th) * np.ones_like(ph) * rad[2]
    return (center + a[..., None] * side + b[..., None] * normal + c[..., None] * upv).reshape(-1, 3)


MATS = ["skin", "head", "eye", "white", "lid", "mouth", "tongue", "blush"]


def verts(t):
    """All vertices at time t, in a fixed order. Also returns (faces, material, uv) once."""
    c, tan, up, H, f, u, sc = pose(t)
    n = len(c)
    side = unit(np.cross(tan, up))
    up = np.cross(side, tan)
    q = np.linspace(0, 1, n)
    rad = R * sc * np.where(q < .42, .10 + .90 * np.sin(np.clip(q / .42, 0, 1) * math.pi / 2) ** .9, 1.0)
    rad *= 1 - .12 * np.clip((q - .72) / .28, 0, 1)
    ang = np.linspace(0, 2 * math.pi, M, endpoint=False)
    ring_ = (np.sin(ang)[None, :, None] * side[:, None] * 1.04 - np.cos(ang)[None, :, None] * up[:, None] * .97)
    V = [(c[:, None] + ring_ * rad[:, None, None]).reshape(-1, 3), c[:1], c[-1:]]
    right = np.cross(f, u)
    B = np.stack([right, f, u])                     # head basis

    def W(p):
        return H + (np.asarray(p) * sc) @ B

    # head
    el = np.linspace(-math.pi / 2, math.pi / 2, 26)[:, None] * np.ones((1, 40))
    az = np.ones((26, 1)) * np.linspace(-math.pi, math.pi, 40, endpoint=False)[None]
    V.append(W(head_surf(az, el)[0].reshape(-1, 3)))
    eb, l = eye_big(t), lid(t)
    for sgn in (-1, 1):
        p, nn = head_surf(np.array(sgn * .60), np.array(.20), -.012)
        upv = np.array([0, 0, 1.0]); upv = unit(upv - nn * upv.dot(nn))
        sd = np.cross(nn, upv)
        V.append(W(ellipsoid(p, nn, upv, (.064 * eb, .034, .098 * eb))))
        hl = p + nn * .030 + upv * .040 * eb - sd * .018
        V.append(W(ellipsoid(hl, nn, upv, (.016, .010, .020), 7, 10)))
        hl2 = p + nn * .031 - upv * .034 * eb + sd * .016
        V.append(W(ellipsoid(hl2, nn, upv, (.009, .006, .010), 5, 8)))
        g = 1.05 if l > .01 else .5
        V.append(W(ellipsoid(p, nn, upv, (.064 * eb * g, .040 * g, .098 * eb * g), 12, 20, max(.03, l) * math.pi)))
        bp, bn = head_surf(np.array(sgn * .98), np.array(-.16), -.004)
        bu = unit(np.array([0, 0, 1.0]) - bn * bn[2])
        V.append(W(ellipsoid(bp, bn, bu, (.044, .010, .028), 7, 14)))
        np_, nn_ = head_surf(np.array(sgn * .13), np.array(.16), .000)
        V.append(W(ellipsoid(np_, nn_, unit(np.array([0, 0, 1.0]) - nn_ * nn_[2]), (.011, .005, .008), 5, 8)))
    # mouth line
    sm, op = smile(t), mouth_open(t)
    aa = np.linspace(-.30, .30, 18)
    mc, mn = head_surf(aa, -.24 + sm * .11 * ((aa / .30) ** 2 - .5), .002)
    k = (1 - op)
    tt = unit(np.gradient(mc, axis=0)); bb = np.cross(tt, mn)
    a8 = np.linspace(0, 2 * math.pi, 8, endpoint=False)
    rr = .0085 * (k * .999 + .001)
    V.append(W((mc[:, None] + rr * (np.cos(a8)[None, :, None] * mn[:, None] + np.sin(a8)[None, :, None] * bb[:, None])).reshape(-1, 3)))
    mp, mn1 = head_surf(np.array(0.0), np.array(-.27), -.004)
    mu = unit(np.array([0, 0, 1.0]) - mn1 * mn1[2])
    o = max(op, .02)
    V.append(W(ellipsoid(mp, mn1, mu, (.040 * o, .014 * o, .050 * o), 10, 16)))
    # tongue: ribbon plus two tips
    tg = tongue(t)
    ln = .02 + .20 * tg
    for branch in (0, -1, 1):
        x = np.linspace(0, 1, 7)
        if branch == 0:
            px, py = np.zeros(7), .27 + ln * .68 * x
        else:
            px, py = branch * .045 * tg * x, .27 + ln * (.66 + .34 * x)
        pz = -.075 - .06 * tg * ((py - .27) / .2) ** 2 + .03 * tg * math.sin(40 * t) * (py - .27) / .2
        cen = np.stack([px, py, pz], 1)
        wid = .013 if branch == 0 else .009
        a6 = np.linspace(0, 2 * math.pi, 6, endpoint=False)
        V.append(W((cen[:, None] + np.stack([np.cos(a6) * wid, 0 * a6, np.sin(a6) * wid * .5], 1)[None]).reshape(-1, 3)))
    return V


def topology():
    n = NB + NN
    F, mat, uv = [], [], {}
    sizes = [len(v) for v in verts(0.0)]
    off = np.r_[0, np.cumsum(sizes)]

    def add(faces, m):
        F.extend(faces); mat.extend([m] * len(faces))
    add(grid_faces(n, M, 0), 0)
    add([(off[1], (j + 1) % M, j) for j in range(M)], 0)
    b = (n - 1) * M
    add([(off[2], b + j, b + (j + 1) % M) for j in range(M)], 0)
    i = 3
    add(grid_faces(26, 40, off[i]), 1); i += 1
    for _ in range(2):
        for (nu, nv, m) in ((12, 20, 2), (7, 10, 3), (5, 8, 3), (12, 20, 4), (7, 14, 7), (5, 8, 5)):
            add(grid_faces(nu, nv, off[i]), m); i += 1
    add(grid_faces(18, 8, off[i]), 5); i += 1
    add(grid_faces(10, 16, off[i]), 5); i += 1
    for _ in range(3):
        add(grid_faces(7, 6, off[i]), 6); i += 1
    return F, mat, int(off[-1])


def write_cache(path):
    _, _, nv = topology()
    with open(path, "wb") as fh:
        fh.write(struct.pack("<12siiffi", b"POINTCACHE2\0", 1, nv, 0.0, 1.0, NFRAMES + 1))
        for i in range(NFRAMES + 1):
            fh.write(np.vstack(verts(i / FPS)).astype("<f4").tobytes())
    return nv


if __name__ == "__main__":
    import sys
    print(write_cache(sys.argv[1]), "vertices,", NFRAMES, "frames; path length", round(S_[-1], 2), st)
