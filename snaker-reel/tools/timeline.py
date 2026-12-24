"""Shared timing for the reel. Everything is in seconds, so FPS can change freely."""
import math
import os

FPS = int(os.environ.get("REEL_FPS", 24))
DURATION = 30.4
NFRAMES = int(round(DURATION * FPS))

R = 0.155                                   # snake body radius
Z = {k: 2.4 + 1.5 * (k - 1) for k in range(1, 7)}   # ledge heights
Z[0], Z[7] = 0.0, 2.4 + 1.5 * 6             # ground, roof
D = {0: -1, 1: 1, 2: -1, 3: 1, 4: -1, 5: 1, 6: -1, 7: 1}   # travel direction per floor

# action beats (seconds)
SNAP, HIT = 0.50, 1.22                      # sign chain snaps, sign hits the ground
BONK = 5.05                                 # head hits the shelf, letters flip
SWEEP = 7.15                                # cans swept off
POPS = (9.12, 9.40, 9.70)                   # logo sizes: large, medium, small
TAG = 12.05                                 # price tag spun
CAP = (14.10, 14.42)                        # phone captions pop
SPIN = 16.45                                # turntable spun
GROW = (19.50, 19.92, 20.34)                # logo gets bigger
DEFLATE = 21.35
SIGN = 23.25                                # Snaker sign drops
S_LAND = 27.02                              # snake lands as the S
LETTERS = (27.17, 27.31, 27.45, 27.59)      # N A K E
SWITCH = 26.72                              # snake leaves the roof (off screen)

# voice slots: (start, latest end, text)
LANG = os.environ.get("REEL_LANG", "en")                     # en: English, tn: Tunisian Derja
VOICE = {"en": [
    (0.06, 2.75, "Snaker! I don't want my brand looking cheap."),
    (3.00, 3.90, "So, please:"),
    (4.20, 5.50, "Pick one font."),
    (6.32, 8.05, "Two colors. Not seven."),
    (8.72, 10.40, "Test your logo small."),
    (10.92, 12.90, "Never write \"DM for price\"."),
    (13.30, 15.05, "Put captions on every reel."),
    (15.50, 17.45, "And keep the same look, everywhere."),
    (17.85, 19.20, "And most importantly,"),
    (19.32, 20.95, "make the logo bigger."),
    (21.42, 22.75, "Kidding. Please don't."),
    (23.35, 24.10, "Snaker."),
    (24.18, 26.35, "Design and video, without the cheap look."),
    (26.80, 27.85, "Comment SNAKE,"),
    (27.95, 29.85, "and I'll send you the full checklist."),
], "tn": [
    (0.06, 2.80, "[excited] Snaker! ما نحبّش البراند متاعي يظهر رخيص!"),
    (3.00, 3.95, "يعيّشك…"),
    (4.20, 6.00, "اختار خطّ واحد…"),
    (6.32, 8.40, "زوز ألوان. موش سبعة…"),
    (8.72, 10.60, "جرّب اللوغو صغير…"),
    (10.92, 13.05, "عمرك ما تكتب: السوم في الـ DM…"),
    (13.30, 15.30, "حطّ الكابشن في كل ريل…"),
    (15.50, 17.65, "وخلّي نفس اللوك، في كل بلاصة…"),
    (17.85, 19.22, "وأهمّ حاجة…"),
    (19.32, 21.25, "كبّر اللوغو!"),
    (21.42, 23.20, "[chuckles] نفدلك. بربّي لا…"),
    (23.35, 24.12, "Snaker…"),
    (24.18, 26.60, "تصميم وفيديو، من غير اللوك الرخيص…"),
    (26.80, 27.90, "اكتب SNAKE…"),
    (27.95, 30.20, "في كومنتار، ونبعثلك الليستة كاملة!"),
]}[LANG]


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(u, kind="io"):
    u = clamp(u)
    if kind == "lin":
        return u
    if kind == "in":
        return u * u
    if kind == "out":
        return 1 - (1 - u) ** 3
    if kind == "back":
        c = 1.9
        return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2
    if kind == "hold":
        return 0.0 if u < 1 else 1.0
    return u * u * u * (u * (6 * u - 15) + 10)


def track(keys):
    """keys: [(t, value or tuple, ease)], ease applies to the segment that ends on the key."""
    def at(t):
        if t <= keys[0][0]:
            return keys[0][1]
        for a, b in zip(keys, keys[1:]):
            if t <= b[0]:
                k = ease((t - a[0]) / max(1e-6, b[0] - a[0]), b[2] if len(b) > 2 else "io")
                if isinstance(b[1], (tuple, list)):
                    return tuple(p + (q - p) * k for p, q in zip(a[1], b[1]))
                return a[1] + (b[1] - a[1]) * k
        return keys[-1][1]
    return at


def spring(t, t0, freq=3.2, damp=6.0):
    """0 before t0, then overshoots and settles on 1."""
    if t <= t0:
        return 0.0
    x = t - t0
    return 1 - math.exp(-damp * x) * math.cos(2 * math.pi * freq * x)


def ring(t, t0, freq=4.0, damp=5.0):
    """Decaying wobble that starts at t0."""
    if t <= t0:
        return 0.0
    x = t - t0
    return math.exp(-damp * x) * math.sin(2 * math.pi * freq * x)
