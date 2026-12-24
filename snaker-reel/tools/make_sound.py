"""Original sound design, synthesized with numpy: every effect is timed to the action in timeline.py.
Like the reference there is no music bed, only the voice and object sounds.
Usage: python3 make_sound.py OUT.wav [VOICE_DIR]"""
import math
import os
import sys

import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt

from timeline import (BONK, CAP, DEFLATE, DURATION, GROW, HIT, LETTERS, POPS, S_LAND, SIGN, SNAP, SPIN,
                      SWEEP, TAG, VOICE)

SR = 48000
N = int(DURATION * SR)
rng = np.random.default_rng(11)
fx = np.zeros((N + SR * 3, 2))


def band(x, lo, hi, order=2):
    lo, hi = max(20, lo), min(SR / 2 - 200, hi)
    return sosfilt(butter(order, [lo, hi], "band", fs=SR, output="sos"), x)


def put(t, x, g=1.0, pan=0.0):
    i = int(t * SR)
    if i < 0:
        x, i = x[-i:], 0
    x = x[: len(fx) - i]
    a = (pan + 1) * math.pi / 4
    fx[i:i + len(x), 0] += x * g * math.cos(a) * 1.2
    fx[i:i + len(x), 1] += x * g * math.sin(a) * 1.2


def T(d):
    return np.arange(int(d * SR)) / SR


def modal(freqs, decays, amps, d=.6, click=.3):
    """Struck object: a few decaying resonances plus a contact click."""
    t = T(d)
    x = sum(a * np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * np.exp(-t / k) for f, k, a in zip(freqs, decays, amps))
    x += click * band(rng.standard_normal(len(t)), 900, 9000) * np.exp(-t / .004)
    return x * np.minimum(1, t / .0008)


def thud(f=70, d=.35, hard=.5):
    t = T(d)
    s = np.sin(2 * np.pi * (f * t + f * .9 * .03 * (1 - np.exp(-t / .03)))) * np.exp(-t / (d * .28))
    return s + hard * band(rng.standard_normal(len(t)), 120, 1400) * np.exp(-t / .028)


def wood(f=420, g=1.0):
    return g * (modal([f, f * 2.42, f * 4.1], [.045, .025, .012], [1, .5, .25], .22, .5) + .5 * thud(f * .3, .22, .3))


def tin(f=900):
    r = [1, 1.52, 2.31, 3.17, 4.43, 5.9]
    return modal([f * k * rng.uniform(.98, 1.02) for k in r], [.16, .12, .10, .07, .05, .03], [.7, .6, .5, .4, .3, .2], .5, .6)


def chainy(n=5, spread=.12):
    out = np.zeros(int((spread + .4) * SR))
    for _ in range(n):
        x = modal([rng.uniform(2300, 5200) for _ in range(4)], [.05, .04, .03, .02], [.5, .4, .3, .2], .25, .25)
        i = int(rng.uniform(0, spread) * SR)
        out[i:i + len(x)] += x * rng.uniform(.4, 1)
    return out


def whoosh(d=.4, lo=300, hi=2600, peak=.55):
    t = T(d)
    n = rng.standard_normal(len(t))
    u = t / d
    env = np.where(u < peak, (u / peak) ** 2, ((1 - u) / (1 - peak)) ** 1.6)
    k = 8
    out = np.zeros(len(t))
    for i in range(k):                                    # crude moving band-pass
        c = lo * (hi / lo) ** (i / (k - 1))
        w = np.exp(-((env * (k - 1) - i) / 1.3) ** 2)
        out += band(n, c * .7, c * 1.4) * w
    return out * env


def pop(f=520, up=1.8, d=.11):
    t = T(d)
    ph = 2 * np.pi * np.cumsum(f * (1 + (up - 1) * (1 - np.exp(-t / .018)))) / SR
    return np.sin(ph) * np.exp(-t / .028) * np.minimum(1, t / .0015)


def slither(d=.8):
    t = T(d)
    n = band(rng.standard_normal(len(t)), 1800, 7500)
    am = .45 + .55 * np.sin(2 * np.pi * 9.5 * t) ** 2
    return n * am * np.sin(np.pi * t / d) ** .8


def boing(f=160, d=.5, depth=.35, rate=13):
    t = T(d)
    ph = 2 * np.pi * np.cumsum(f * (1 + depth * np.exp(-t / .16) * np.sin(2 * np.pi * rate * t))) / SR
    return (np.sin(ph) + .35 * np.sin(2 * ph) + .15 * np.sin(3 * ph)) * np.exp(-t / (d * .33)) * np.minimum(1, t / .004)


def stretch(f0, f1, d):
    """Rubber balloon being inflated."""
    t = T(d)
    f = f0 * (f1 / f0) ** (t / d)
    ph = 2 * np.pi * np.cumsum(f * (1 + .02 * np.sin(2 * np.pi * 31 * t))) / SR
    x = np.tanh(2.2 * (np.sin(ph) + .5 * np.sin(2.01 * ph) + .3 * np.sin(3.02 * ph)))
    return (.6 * x + .5 * band(rng.standard_normal(len(t)), 700, 3500)) * np.sin(np.pi * np.minimum(1, t / d)) ** .5


def creak(d=.45, f=310):
    t = T(d)
    rate = 34 + 26 * np.sin(2 * np.pi * 1.4 * t)
    saw = (np.cumsum(rate) / SR) % 1.0
    imp = (np.diff(saw, prepend=0) < -.5).astype(float)
    body = modal([f, f * 2.7, f * 4.9], [.014, .010, .006], [1, .6, .4], .08, 0)
    return fftconvolve(imp, body)[: len(t)] * np.sin(np.pi * t / d) ** .7


def bell(f=1568, d=1.1):
    return modal([f, f * 2.0, f * 2.98, f * 4.1], [.35, .25, .16, .09], [1, .5, .35, .2], d, .1)


# ------------------------------------------------------------------ cue sheet
put(.02, creak(.42, 330), .30, .25)
put(SNAP - .02, modal([1850, 3120, 4700, 6900], [.09, .07, .05, .03], [1, .8, .6, .4], .4, 1.0), .42, .4)
put(SNAP + .02, whoosh(.42, 250, 1500), .55, .2)
put(SNAP + .40, chainy(5, .10), .30, -.1)
put(HIT, wood(210, 1.2), .75, .2); put(HIT, thud(62, .4, .8), .80, .1)
put(HIT + .20, whoosh(.24, 250, 1100), .30, .2)
put(HIT + .42, wood(165, 1.3), .85, .2); put(HIT + .42, thud(52, .45, 1.0), .85); put(HIT + .47, wood(260, .5), .4, .3)
put(HIT + .60, chainy(3, .2), .12, .4)
for a, d in ((3.70, .85), (5.95, .78), (8.32, .74), (10.52, .74), (12.95, .70), (15.18, .74), (17.52, .80)):
    put(a, slither(d), .16, .0)
    put(a + .06, whoosh(d * .85, 200, 1300), .30)
put(3.40, pop(300, 1.4), .16)
# 1 letter blocks
for i in range(5):
    put(4.07 + .05 * i, pop(420 + 60 * i, 1.6), .22, -.3 + .2 * i)
put(BONK, wood(190, 1.0), .85, -.3); put(BONK, thud(74, .3, .6), .8, -.2)
put(BONK + .03, whoosh(.42, 500, 2600, .4), .25)
for i in range(5):
    put(BONK + .48 + .055 * i, wood(560 + 45 * i, 1.0), .52, -.1 + .18 * i)
# 2 paint cans
for i in range(7):
    put(6.33 + .04 * i, tin(1500 + 90 * i), .10, .5 - .15 * i)
put(SWEEP - .10, whoosh(.55, 300, 2800, .5), .62, -.1)
for i in range(5):
    put(SWEEP + .09 + .065 * i, tin(720 + 110 * ((i * 3) % 5)), .42, .2 - .2 * i)
for i, a in enumerate((.72, .84, .93, 1.05, 1.16)):
    put(SWEEP + a, tin(560 + 70 * i), .11 * (1 - i * .12), -.6)
put(SWEEP + .87, tin(1240), .22, .3); put(SWEEP + .99, tin(1480), .22, .4)
# 3 logo sizes
for a, f in zip(POPS, (240, 420, 860)):
    put(a, pop(f, 1.9, .16), .55, .3 if f < 300 else 0)
put(POPS[0], thud(90, .2, .3), .35, .3)
# 4 price tag
put(10.84, pop(380, 1.5), .22, -.2)
put(TAG, wood(700, .8), .45, -.1)
u = 0.0
for i in range(7):                                        # flutter slows down with the spin
    u += .045 + .020 * i
    put(TAG + u - .06, whoosh(.11, 700, 2600, .5), .34 * (1 - i * .10), -.2)
put(TAG + .84, bell(1568), .20, -.1); put(TAG + .92, bell(2093), .22, -.1)
# 5 captions
put(13.29, pop(360, 1.5), .22, .2)
put(CAP[0], thud(120, .16, .5), .45, .1)
put(CAP[0] + .03, pop(560, 1.9), .50, .1); put(CAP[1] + .03, pop(750, 1.9), .50, .1)
# 6 turntable
put(15.54, pop(400, 1.5), .22, -.2)
put(SPIN, wood(300, .8), .50, 0); put(SPIN + .02, whoosh(.55, 300, 2200, .3), .45)
u = 0.0
for i in range(15):
    u += .022 + .0055 * i
    put(SPIN + u, modal([2600, 4100], [.012, .008], [1, .6], .05, .8), .16 * (1 - i * .035))
for i, f in enumerate((1047, 1319, 1568, 2093)):
    put(SPIN + .62 + .07 * i, bell(f, .8), .13, -.3 + .2 * i)
# roof: bigger, bigger, bigger
for i, (a, f0, f1, d) in enumerate(((GROW[0], 95, 150, .30), (GROW[1], 120, 215, .32), (GROW[2], 150, 330, .42))):
    put(a, stretch(f0, f1, d), .20 + .06 * i, .2)
    put(a, boing(110 - 18 * i, .5, .3, 9), .34 + .08 * i, .2)
    put(a + .02, thud(60 - 6 * i, .4, .4), .45 + .1 * i)
put(GROW[2] + .38, creak(.62, 210), .34, .1)
put(DEFLATE, pop(900, .35, .2), .60, .1)
t = T(.36)
raspb = band(rng.standard_normal(len(t)), 350, 2800) * (.5 + .5 * np.sign(np.sin(2 * np.pi * np.cumsum(70 - 90 * t) / SR))) * (1 - t / .36) ** 1.2
put(DEFLATE + .02, raspb, .34, .2)
put(DEFLATE + .30, boing(240, .4, .25, 11), .20, -.1)
# the Snaker sign
put(22.85, whoosh(.9, 180, 1500, .5), .55)
put(SIGN + .02, whoosh(.34, 250, 1700, .8), .55)
put(SIGN + .30, modal([146, 233, 391, 622, 1010], [.42, .34, .26, .18, .10], [1, .8, .6, .4, .3], 1.2, .8), .40)
put(SIGN + .30, thud(48, .55, .7), .75); put(SIGN + .33, chainy(9, .28), .22, .2)
put(SIGN + .95, creak(.4, 420), .08, .3)
# ending
put(26.28, whoosh(.72, 200, 2600, .6), .85)
put(S_LAND, boing(130, .5, .4, 10), .42, -.6); put(S_LAND, thud(64, .35, .8), .75, -.5)
for i, a in enumerate(LETTERS):
    put(a, thud(58 - 3 * i, .42, 1.1), .85, -.3 + .27 * i); put(a, wood(170 + 12 * i, 1.0), .55, -.3 + .27 * i)
for a in (28.55, 29.35):
    put(a + .27, thud(95, .15, .3), .20, -.6)
    for i in range(4):
        put(a + .06 * (1.24 + 1.26 * i) + .29, wood(230 + 18 * i, .5), .18, -.3 + .27 * i)
put(29.35, pop(620, 1.6), .15)

fx = fx[:N]
ir = rng.standard_normal((int(.32 * SR), 2)) * np.exp(-np.arange(int(.32 * SR)) / SR / .07)[:, None]
ir = np.stack([band(ir[:, c], 250, 6500) for c in (0, 1)], 1)
ir /= np.sqrt((ir ** 2).sum(0))
fx = fx + .16 * np.stack([fftconvolve(fx[:, c], ir[:, c])[:N] for c in (0, 1)], 1)
air = np.stack([band(rng.standard_normal(N), 90, 700) for _ in (0, 1)], 1)      # quiet evening air, so gaps are not dead
fx += air / np.abs(air).max() * .010
fx *= .72 / np.abs(fx).max()

# ------------------------------------------------------------------ voice
vdir = sys.argv[2] if len(sys.argv) > 2 else None
mix = fx
if vdir and os.path.isdir(vdir):
    v = np.zeros((N, 2))
    for i, (a, b, _) in enumerate(VOICE):
        x, sr = sf.read(os.path.join(vdir, f"v{i:02d}.wav"))
        x = x if x.ndim == 1 else x.mean(1)
        x = resample_poly(x, SR, sr) if sr != SR else x
        j = int(a * SR)
        x = x[: N - j]
        v[j:j + len(x)] += x[:, None]
    v /= np.abs(v).max()
    w = int(.05 * SR)
    env = np.sqrt(np.convolve(v[:, 0] ** 2, np.ones(w) / w, "same"))
    env = np.convolve(np.clip(env / .06, 0, 1), np.ones(int(.12 * SR)) / int(.12 * SR), "same")
    mix = fx * (1 - .50 * env)[:, None] * .80 + v * .80       # effects dip under the voice
mix = np.tanh(mix * 1.15)
fade = np.minimum(1, np.arange(N)[::-1] / (.12 * SR))
sf.write(sys.argv[1], (mix * fade[:, None]).astype(np.float32), SR, subtype="PCM_16")
print("wrote", sys.argv[1], "peak", round(float(np.abs(mix).max()), 3), "voice" if mix is not fx and vdir else "effects only")
