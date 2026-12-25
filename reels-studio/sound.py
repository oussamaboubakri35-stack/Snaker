#!/usr/bin/env python3
"""Mix a reel's soundtrack from the scene's cue list. Everything is synthesised: no third-party audio.

usage: sound.py cues.json out.wav      cues.json = {"duration": s, "cues": [{"t": s, "type": "...", ...}]}
"""
import json
import sys
import wave

import numpy as np
from scipy.signal import butter, lfilter, sosfilt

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


# ---- the story kit: a small Tunisian band and the sounds of the street -------------------------
def oud(c):
    """plucked string (Karplus-Strong): a noise burst going round a delay line that loses its highs"""
    f, d = c["f"], c.get("dur", 1.4)
    n = int(SR / f - .5)
    x = np.zeros(int(d * SR))
    burst = filt(rng.uniform(-1, 1, n + 200), "low", 3200)[200:200 + n]
    x[:n] = burst - burst.mean()          # a constant part would never die out on the string
    a = np.zeros(n + 2)
    a[0], a[n], a[n + 1] = 1, -.498, -.498
    s = filt(lfilter([1], a, x), "high", 80)
    body = filt(s, "band", [140, 420]) * .7
    return (s + body) * np.minimum(1, (d - T(d)[:len(s)]) / .08) * .8


def piano(c):
    f, d = c["f"], c.get("dur", 2.6)
    t = T(d)
    return sum(a * np.sin(2 * np.pi * f * m * (1 + 3e-4 * m * m) * t) * np.exp(-t / (1.1 / m ** .7)) for m, a in ((1, .6), (2, .25), (3, .12), (4, .05))) * np.minimum(1, t / .006) * .6


def dum(c):
    t = T(.34)
    return sweep(150, 78, .34, .025) * np.exp(-t / .11) + .18 * filt(noise(.34), "band", [300, 1200]) * np.exp(-t / .01)


def tek(c):
    t = T(.12)
    return (filt(noise(.12), "band", [1600, 6500]) * np.exp(-t / .012) + .5 * np.sin(2 * np.pi * 620 * t) * np.exp(-t / .02)) * .55


def sizzle(c):
    """hot oil: hiss plus random small bubbles"""
    d = c.get("dur", 2.5)
    out = filt(noise(d), "band", [2500, 8500]) * .09 * (1 + .4 * filt(noise(d), "low", 6) * 30)
    for i in rng.integers(0, int((d - .05) * SR), int(70 * d)):
        t = T(.03)
        s = np.sin(2 * np.pi * rng.uniform(500, 2600) * t * (1 + 6 * t)) * np.exp(-t / .006) * rng.uniform(.03, .2)
        out[i:i + len(s)] += s
    return out * np.minimum(1, T(d)[:len(out)] / .05) * np.minimum(1, (d - T(d)) / .3)


def street(c):
    """a lane far away: soft low air"""
    d = c["dur"]
    return filt(filt(noise(d), "low", 500), "high", 90) * .16 * np.minimum(1, T(d) / .3) * np.minimum(1, (d - T(d)) / .3)


def creak(c):
    """a wooden shutter turning on its hinge"""
    d = c.get("dur", 1.1)
    t = T(d)
    f = 210 + 90 * np.sin(2 * np.pi * .9 * t) + 25 * np.sin(2 * np.pi * 7 * t)
    pulse = (np.sin(2 * np.pi * np.cumsum(f * .22) / SR) > .93).astype(float)
    return filt(pulse * rng.uniform(.6, 1, len(t)), "band", [350, 2400]) * np.sin(np.pi * t / d) * 1.1


def slam(c):
    t = T(.5)
    return sweep(190, 70, .5, .03) * np.exp(-t / .07) + .9 * filt(noise(.5), "band", [250, 2600]) * np.exp(-t / .03)


def shutter(c):
    """camera click"""
    out = np.zeros(int(.2 * SR))
    for o, g in ((0, 1), (.075, .7)):
        t = T(.05)
        s = filt(noise(.05), "band", [1500, 8000]) * np.exp(-t / .006) * g
        i = int(o * SR)
        out[i:i + len(s)] += s
    return out * .9


def crowd(c):
    """happy murmur: many slow voices, no words"""
    d = c["dur"]
    t, out = T(d), 0
    for k in range(22):
        f = rng.uniform(110, 280) * (1 + .05 * np.sin(2 * np.pi * rng.uniform(.4, 1.6) * t + k))
        syl = np.clip(np.sin(2 * np.pi * rng.uniform(2.2, 4.6) * t + rng.uniform(0, 6)), 0, 1) ** .7
        ph = 2 * np.pi * np.cumsum(f) / SR
        out = out + sum(np.sin(ph * m) / m for m in range(1, 9)) * syl
    return filt(filt(out, "band", [350, 1900]), "low", 2600) * .05 * np.minimum(1, t / .25) * np.minimum(1, (d - t) / .4)


# ---- the trap kit: a long tuned bass drum with overtones a phone can play, and the snake ---------------
def e808(c):
    d, f = c.get("dur", .5), c["f"]
    t = T(d)
    g = f * 2 ** (c.get("slide", 0) / 12 * np.clip((t - d * .45) / (d * .25), 0, 1))
    s = np.sin(2 * np.pi * np.cumsum(g + 130 * np.exp(-t / .016)) / SR)
    return (np.tanh(3.2 * s) * .62 + .3 * s) * np.exp(-t / (d * .9)) * np.minimum(1, (d - t) / .02) * np.minimum(1, t / .002)


def hiss(c):
    d = c.get("dur", .7)
    t = T(d)
    n = noise(d)
    return (filt(n, "band", [5200, 11000]) * .5 + filt(n, "band", [2600, 4600]) * .18) * np.sin(np.pi * np.clip(t / d, 0, 1) ** .6) * (1 + .25 * np.sin(2 * np.pi * 31 * t))


def rattle(c):
    """a rattlesnake: about 24 dry clicks a second, slightly uneven"""
    d = c.get("dur", .9)
    out, t0 = np.zeros(int((d + .05) * SR)), 0.0
    while t0 < d:
        t = T(.03)
        s = filt(noise(.03), "band", [3200, 9500]) * np.exp(-t / .005) * rng.uniform(.5, 1) * np.sin(np.pi * min(1, t0 / d + .08)) ** .7
        i = int(t0 * SR)
        out[i:i + len(s)] += s
        t0 += rng.uniform(.034, .046)
    return out * .7


def tapestop(c):
    """the music dies like a record being stopped"""
    t = T(.42)
    f = 220 * (1 - t / .43) ** 1.6
    ph = 2 * np.pi * np.cumsum(f) / SR
    return (sum(np.sin(ph * m) / m for m in (1, 2, 3, 5)) * .4 + filt(noise(.42), "low", 900) * .25) * (1 - t / .42)


def heart(c):
    out = np.zeros(int(.5 * SR))
    for o, g in ((0, 1), (.17, .7)):
        t = T(.22)
        i = int(o * SR)
        out[i:i + len(t)] += np.tanh(2 * sweep(95, 52, .22, .03)) * np.exp(-t / .06) * g
    return out


SHOTS = {f.__name__: f for f in (kick, clap, hat, hit, whoosh, pop, key, tick, ding, crumble, riser, sad, pluck, bass, pad,
                              oud, piano, dum, tek, sizzle, street, creak, slam, shutter, crowd, e808, hiss, rattle, tapestop, heart)}
A = 440.0


def note(semi):
    return A * 2 ** (semi / 12)


# D Hijaz, the scale of a lot of Tunisian popular music, counted in semitones from A4
HIJAZ = [-19, -18, -15, -14, -12, -11, -9, -7]


def maqsum(c):
    """the darbuka pattern dum tek . tek dum . tek .  with an oud riff over it (our own melody)"""
    e, t, out, i = 30 / c["bpm"], c["t"], [], 0          # e = one eighth
    riff = c.get("riff", [0, None, 1, 2, 3, None, 2, 1, 4, None, 3, 2, 1, 2, 0, None])
    while t < c["end"] - 1e-6:
        k = "DT.TD.T."[i % 8]
        if k == "D":
            out += [dict(type="dum", t=t, gain=.95), dict(type="bass", t=t, f=note(HIJAZ[0] - 12 + (0, 0, 5, 0)[(i // 8) % 4]), dur=e * 1.8, gain=.4)]
        if k == "T":
            out.append(dict(type="tek", t=t, gain=.6, pan=.15))
        out.append(dict(type="hat", t=t, gain=.16 if i % 2 else .1, pan=-.25))
        if i % 8 in (3, 7):
            out.append(dict(type="tek", t=t + e / 2, gain=.28, pan=.25))
        n = riff[i % len(riff)]
        if n is not None:
            out.append(dict(type="oud", t=t, f=note(HIJAZ[n]), gain=.5, pan=-.12))
            if i % 4 == 0:
                out.append(dict(type="oud", t=t + .012, f=note(HIJAZ[n] - 12), gain=.3, pan=.12))
        t += e
        i += 1
    return [o for o in out if o["t"] < c["end"] - .01]


def trap(c):
    """half-time trap with a darbuka and an oud riff in D Hijaz; c["parts"] says which players are in. 16 steps to the bar, counted from the start of the film"""
    s, out = 15 / c["bpm"], []
    on = set(c["parts"].split())
    for i in range(round(c["t"] / s), round(c["end"] / s)):
        k, bar, t = i % 16, i // 16, i * s
        root = HIJAZ[0] - 12 + (0, 0, 1, -2)[bar % 4]
        if "kick" in on and k in ((0, 6, 10), (0, 3, 10, 14))[bar % 2]:
            out.append(dict(type="kick", t=t, gain=.95))
        if "bass" in on and k in ((0, 6, 10), (0, 3, 10, 14))[bar % 2]:
            out.append(dict(type="e808", t=t, f=note(root + (12 if k == 14 else 0)), dur=s * (5.4 if k in (0, 10) else 3), slide=(0, 0, 0, 5)[bar % 4] if k == 10 else 0, gain=.62))
        if "clap" in on and k == 8:
            out += [dict(type="clap", t=t, gain=1.0), dict(type="tek", t=t, gain=.6)]
        if "hat" in on:
            if k % 2 == 0:
                out.append(dict(type="hat", t=t, gain=.42 if k % 4 else .6, pan=.2, open=k == 14 and bar % 2 == 0))
            if (bar % 2 and k in (12, 13)) or (bar % 4 == 2 and k == 7):
                out += [dict(type="hat", t=t + s * j / 3, gain=.26 + .07 * j, pan=.2) for j in range(3)]
        if "perc" in on and k in (0, 3, 6, 7, 11, 13):
            out.append(dict(type="dum" if k in (0, 6) else "tek", t=t, gain={0: .7, 6: .55, 7: .3, 13: .35}.get(k, .55), pan=-.3))
        riff = (0, None, 1, None, 2, None, 1, 0, None, None, 3, None, 2, 1, None, None, 0, None, 1, None, 2, None, 4, None, 3, 2, None, 1, 2, None, 0, None)
        n = riff[i % 32]
        if "oud" in on and n is not None:
            out += [dict(type="oud", t=t, f=note(HIJAZ[n] + (12 if "high" in on else 0)), gain=.62, pan=-.12, dur=.9), dict(type="oud", t=t + .01, f=note(HIJAZ[n]), gain=.34, pan=.14, dur=.9)]
    return [o for o in out if c["t"] - .001 <= o["t"] < c["end"] - .01]


def groove(c):
    """expand {"type":"groove","t":a,"end":b,"bpm":120,"feel":"house|funny|deep|maqsum"} into one-shots"""
    if c["feel"] == "trap":
        return trap(c)
    if c["feel"] == "maqsum":
        return maqsum(c)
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
        cues += [{**x, "gain": x.get("gain", 1.0) * c.get("gain", 1.0)} for x in groove(c)] if c["type"] == "groove" else [c]
    for c in cues:
        s, i, pan = SHOTS[c["type"]](c) * c.get("gain", 1.0), int(c["t"] * SR), c.get("pan", 0.0)
        if i < 0 or i >= n:
            continue
        s = s[:n - i]
        buf[i:i + len(s), 0] += s * (1 - pan)
        buf[i:i + len(s), 1] += s * (1 + pan)
    buf = np.tanh(1.5 * buf / (np.percentile(np.abs(buf), 99.7) * 1.6 + 1e-9)) * .82
    if spec.get("low"):                                    # less bass: phone speakers cannot play it, it only eats the loudness
        buf -= (1 - 10 ** (spec["low"] / 20)) * np.stack([filt(buf[:, k], "low", 160) for k in (0, 1)], 1)
    if spec.get("voice"):
        with wave.open(spec["voice"]["file"]) as w:       # 48 kHz mono 16 bit
            v = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768
        v = np.pad(v, (int(spec["voice"].get("at", 0) * SR), n))[:n]
        env = np.sqrt(filt(np.pad(v, (0, 0)) ** 2, "low", 4).clip(0))
        duck = 1 - .62 * np.clip(env / (env.max() * .25 + 1e-9), 0, 1)
        buf = buf * duck[:, None] * .7 + (v / (abs(v).max() + 1e-9) * spec["voice"].get("gain", .9))[:, None]
        buf /= max(1, abs(buf).max() / .95)
    f = int(.03 * SR)
    buf[-f:] *= np.linspace(1, 0, f)[:, None]
    with wave.open(sys.argv[2], "wb") as w:
        w.setnchannels(2), w.setsampwidth(2), w.setframerate(SR)
        w.writeframes((buf * 32767).astype(np.int16).tobytes())


if __name__ == "__main__":
    main()
