#!/usr/bin/env python3
"""Mix a reel's soundtrack from the scene's cue list. Everything is synthesised: no third-party audio.

usage: sound.py cues.json out.wav      cues.json = {"duration": s, "cues": [{"t": s, "type": "...", ...}]}
"""
import json
import sys
import wave

import numpy as np
from scipy.signal import butter, sosfilt

SR = 48000
rng = np.random.default_rng(7)


def T(d):
    return np.arange(int(d * SR)) / SR


def filt(x, kind, f):
    return sosfilt(butter(2, f, kind, fs=SR, output="sos"), x)


def noise(d):
    return rng.standard_normal(int(d * SR))


def sweep(f0, f1, d, k=0.05):
    t = T(d)
    return np.sin(2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-t / k)) / SR)


# ---- one-shots ------------------------------------------------------------------------------
def kick(c):
    t = T(0.42)
    return sweep(165, 47, 0.42, 0.032) * np.exp(-t / 0.15) + 0.12 * filt(noise(0.42), "high", 3000) * np.exp(-t / 0.004)


def clap(c):
    t = T(0.25)
    e = np.exp(-t / 0.055)
    for d in (0.0, 0.011, 0.022):
        e += 0.6 * np.exp(-np.clip(t - d, 0, None) / 0.008) * (t >= d)
    return filt(noise(0.25), "band", [900, 6500]) * e * 0.45


def hat(c):
    d = 0.2 if c.get("open") else 0.06
    return filt(noise(d), "high", 7500) * np.exp(-T(d) / (0.06 if c.get("open") else 0.013)) * 0.3


def hit(c):
    t = T(1.4)
    return sweep(110, 38, 1.4, 0.06) * np.exp(-t / 0.42) + 0.5 * filt(noise(1.4), "low", 1800) * np.exp(-t / 0.09)


def whoosh(c):
    d = c.get("dur", 0.45)
    n, out = noise(d), np.zeros(int(d * SR))
    k = np.linspace(0, 1, len(n))
    for f0, w0 in ((500, 0.25), (1300, 0.5), (3200, 0.75)):   # energy moves up through three bands
        out += filt(n, "band", [f0 * 0.7, f0 * 1.5]) * np.exp(-((k - w0) / 0.2) ** 2)
    return out * np.sin(np.pi * k) * 0.75


def pop(c):
    f = 420 * 2 ** (c.get("pitch", 0) / 12)
    t = T(0.13)
    return sweep(f, f * 1.9, 0.13, 0.03) * np.exp(-t / 0.035) * np.minimum(1, t / 0.002) * 0.8


def key(c):
    t = T(0.05)
    return (filt(noise(0.05), "band", [1800, 7000]) * np.exp(-t / 0.004) + 0.35 * np.sin(2 * np.pi * 240 * t) * np.exp(-t / 0.01)) * 0.5


def tick(c):
    t = T(0.16)
    f = c.get("f", 2200)
    return (0.3 * filt(noise(0.16), "high", 4000) * np.exp(-t / 0.002) + 0.4 * np.sin(2 * np.pi * f * t) * np.exp(-t / 0.016)
            + 0.7 * np.sin(2 * np.pi * 160 * t) * np.exp(-t / 0.045))


def ding(c):
    f = c.get("f", 1046.5)
    t = T(1.3)
    return sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t / d) for m, a, d in ((1, .5, .38), (2.01, .2, .22), (3.0, .1, .12))) * np.minimum(1, t / .003)


def crumble(c):
    """many small blocks falling: dense short knocks that thin out"""
    d = c.get("dur", 1.4)
    out = np.zeros(int((d + .2) * SR))
    for _ in range(int(130 * d)):
        i = int(min(1, rng.beta(1.1, 2.2)) * d * SR)
        f, l = rng.uniform(320, 1500), 0.05
        t = T(l)
        s = np.sin(2 * np.pi * f * t) * np.exp(-t / rng.uniform(.004, .013)) * rng.uniform(.05, .28)
        out[i:i + len(s)] += s
    return out + 0.25 * np.pad(filt(noise(d), "low", 260) * np.exp(-T(d) / .4), (0, len(out) - int(d * SR)))


def riser(c):
    d = c.get("dur", 1.5)
    n, k = noise(d), np.linspace(0, 1, int(d * SR))
    return sum(filt(n, "band", [f, f * 1.8]) * np.clip(1 - abs(k * 3 - i), 0, 1) for i, f in enumerate((300, 800, 2000, 4500))) * k ** 1.6 * 0.6


def sad(c):
    """two falling notes: the comedy 'oh no'"""
    out = np.zeros(int(1.6 * SR))
    for i, (f, d) in enumerate(((233.1, .38), (174.6, .95))):
        t = T(d)
        vib = 1 + (.012 * np.sin(2 * np.pi * 5.5 * t) * (t > .25))
        ph = 2 * np.pi * np.cumsum(f * (1 - .05 * t / d) * vib) / SR
        s = sum(np.sin(ph * m) / m ** 1.3 for m in range(1, 7)) * np.minimum(1, t / .02) * np.minimum(1, (d - t) / .08) * .4
        i0 = int(i * .40 * SR)
        out[i0:i0 + len(s)] += filt(s, "low", 1500)
    return out


def pluck(c):
    f = c["f"]
    t = T(.5)
    return (np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t) + .12 * np.sin(6 * np.pi * f * t)) * np.exp(-t / .13) * np.minimum(1, t / .003) * .4


def bass(c):
    d = c.get("dur", .4)
    t = T(d)
    f = c["f"]
    s = .9 * np.sin(2 * np.pi * f * t) + .3 * filt(2 * ((f * t) % 1) - 1, "low", 700)
    return s * np.minimum(1, t / .005) * np.exp(-t / (d * .8)) * .7


def pad(c):
    d = c["dur"]
    t = T(d)
    s = sum(np.sin(2 * np.pi * f * x * t + p) for f in c["notes"] for x, p in ((1, 0), (1.004, 1.1), (.997, 2.3)))
    return filt(s, "low", 1400) * np.minimum(1, t / min(.6, d / 3)) * np.minimum(1, (d - t) / min(.6, d / 3)) * .09


SHOTS = {f.__name__: f for f in (kick, clap, hat, hit, whoosh, pop, key, tick, ding, crumble, riser, sad, pluck, bass, pad)}
A = 440.0


def note(semi):
    return A * 2 ** (semi / 12)


def groove(c):
    """expand {"type":"groove","t":a,"end":b,"bpm":120,"feel":"house|funny|deep"} into one-shots"""
    spb, t, out, b = 60 / c["bpm"], c["t"], [], 0
    roots = {"house": (-36, -40, -33, -38), "funny": (-33, -33, -28, -31), "deep": (-38, -38, -34, -36)}[c["feel"]]
    while t < c["end"] - 1e-6:
        r = roots[(b // 4) % 4]
        if c["feel"] == "funny":       # off-beat plucks, light percussion
            out += [dict(type="bass", t=t, f=note(r + (7 if b % 2 else 0)), dur=spb * .7, gain=.55)]
            out += [dict(type="pluck", t=t + spb / 2, f=note(r + 24 + x), gain=.28, pan=.2) for x in (0, 4, 7)]
            out += [dict(type="hat", t=t + spb / 2, gain=.4)] + ([dict(type="clap", t=t, gain=.3)] if b % 2 else [dict(type="kick", t=t, gain=.6)])
        elif c["feel"] == "house":
            out += [dict(type="kick", t=t, gain=.9), dict(type="hat", t=t + spb / 2, gain=.55, open=b % 4 == 3), dict(type="hat", t=t, gain=.3)]
            out += [dict(type="bass", t=t + o * spb, f=note(r), dur=spb * .42, gain=.5) for o in (.25, .5, .75)]
            out += [dict(type="clap", t=t, gain=.5)] if b % 2 else []
        else:
            out += [dict(type="kick", t=t, gain=.6)] if b % 2 == 0 else [dict(type="hat", t=t, gain=.3)]
            out += [dict(type="bass", t=t, f=note(r), dur=spb * 1.8, gain=.4)] if b % 2 == 0 else []
            out += [dict(type="pluck", t=t + spb / 2, f=note(r + 36 + (0, 7, 3, 10)[b % 4]), gain=.16, pan=(-.4, .4)[b % 2])]
        t += spb
        b += 1
    return [o for o in out if o["t"] < c["end"] - .01]


def main():
    spec = json.load(open(sys.argv[1]))
    n = int(spec["duration"] * SR)
    buf = np.zeros((n, 2))
    cues = []
    for c in spec["cues"]:
        cues += groove(c) if c["type"] == "groove" else [c]
    for c in cues:
        s, i, pan = SHOTS[c["type"]](c) * c.get("gain", 1.0), int(c["t"] * SR), c.get("pan", 0.0)
        if i < 0 or i >= n:
            continue
        s = s[:n - i]
        buf[i:i + len(s), 0] += s * (1 - pan)
        buf[i:i + len(s), 1] += s * (1 + pan)
    buf = np.tanh(1.5 * buf / (np.percentile(np.abs(buf), 99.7) * 1.6 + 1e-9)) * .82
    f = int(.03 * SR)
    buf[-f:] *= np.linspace(1, 0, f)[:, None]
    with wave.open(sys.argv[2], "wb") as w:
        w.setnchannels(2), w.setsampwidth(2), w.setframerate(SR)
        w.writeframes((buf * 32767).astype(np.int16).tobytes())


if __name__ == "__main__":
    main()
