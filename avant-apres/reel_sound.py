#!/usr/bin/env python3
"""Reel, step 5: the sound. While we see the phone photo the music is far away, like through a wall. When the line passes it opens. "BLA BIH?" = silence, then the bottle lands on the beat.

Our own music (maqsum, a small Hijaz line, drum and bass made here) and real recordings (CC0, ras-el-3am/sound).    usage: reel_sound.py WORK_DIR OUT.wav
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/../ras-el-3am/tools"); sys.path.insert(0, HERE); out = os.path.abspath(sys.argv[2])
from mix import *  # noqa: E402,F403
from reel import BEAT as B, END, LIFT, SHOTS, SLAM  # noqa: E402

DULC, LEN = 15, int((END * B + .02) * SR); T = lambda b: b * B; rng = np.random.default_rng(7); tt = lambda d: np.arange(int(d * SR)) / SR; two = lambda x, p=0.: np.stack([x * np.sqrt((1 - p) / 2), x * np.sqrt((1 + p) / 2)], 1) * 1.414


def kick():
    t = tt(.42); return np.tanh(2.2 * np.sin(2 * np.pi * (46 * t + 15.5 * (1 - np.exp(-t * 30)) / 3.2)) * np.exp(-t * 8.5)) * .9 + filt(rng.standard_normal(len(t)), "high", 3000) * np.exp(-t * 420) * .22


def clap():
    t = tt(.30); n = filt(filt(rng.standard_normal(len(t)), "high", 900), "low", 7500); return n * (sum(np.exp(-np.maximum(t - o, 0) * 160) * (t >= o) for o in (0, .011, .023)) * .5 + np.exp(-np.maximum(t - .032, 0) * 17) * (t >= .032)) * .5


def hat(o=0): t = tt(.24 if o else .07); return filt(rng.standard_normal(len(t)), "high", 7800, 4) * np.exp(-t * (13 if o else 62)) * .32
def bass(k, d): t = tt(d); f = 440 * 2 ** ((k - 69) / 12); return np.tanh(1.9 * np.sin(2 * np.pi * f * t + .7 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 6))) * np.minimum(1, t / .006) * np.minimum(1, (d - t) / .03) * np.exp(-t * 1.0) * .62
def fizz(d): t = tt(d); c = (rng.random(len(t)) < 260 / SR) * rng.uniform(.3, 1, len(t)); c = fftconvolve(c, np.exp(-tt(.004) * 1800))[: len(t)]; return (filt(rng.standard_normal(len(t)), "high", 5200) * .06 + filt(c * rng.standard_normal(len(t)), "high", 3500) * .8) * np.exp(-t * 1.5) * np.minimum(1, t / .01)
def beep(f, d=.055): t = tt(d); return np.sin(2 * np.pi * f * t) * np.sin(np.pi * t / d) ** .5 * .22


# ---------------------------------------------------------------- music
drum, tone, notes, silent = Track(), Track(), [], lambda b: LIFT - .01 <= b < SLAM - .01
ROOT = [(0, "D"), (4, "D"), (8, "G"), (11, "G"), (14, "D#"), (18, "D#"), (21, "C"), (25, "C"), (27, "D"), (32, "D"), (36, "D"), (40, "D")]
root = lambda b: [n for s, n in ROOT if s <= b + .01][-1]; low = {"D": 38, "G": 43, "D#": 39, "C": 36}; mel = {"D": "D4 - F#4 G4 - A4 - F#4 G4 - F#4 D#4 - D4 - -", "G": "G4 - A4 A#4 - A4 - G4 A4 - G4 F#4 - D#4 - -", "D#": "D#4 - G4 A4 - A#4 - G4 A4 - G4 F#4 - D#4 - -", "C": "C4 - D#4 G4 - A4 - G4 F#4 - D#4 F#4 - G4 - -"}; pad = {"D": "D3 A3 F#4", "G": "G3 A#3 D4", "D#": "D#3 G3 A#3", "C": "C3 G3 D#4"}
K_, C_, H_, O_ = kick(), clap(), hat(), hat(1)
for i in range(END * 4):                                                              # quarters of a beat
    b = i / 4; t = T(b); e = b * 2                                                    # e counts half beats
    if silent(b) or b >= END - 1: continue
    if i % 4 == 0: drum.add(two(K_), t)
    if i % 16 == 14: drum.add(two(K_ * .6), t)
    if i % 8 == 4: drum.add(two(C_ * .8), t)
    drum.add(two(H_ * (.9 if i % 4 == 2 else .4), .25), t)
    if i % 8 == 6: drum.add(two(O_ * .5, -.2), t)
    if i % 2 == 0:
        k = "DT-TD-T-"[int(e) % 8]
        if k == "D": notes.append((t, .4, "drum", 64, 108))
        if k == "T": notes.append((t, .3, "drum", 60, 92))
        if k == "-": notes.append((t, .2, "drum", 62, 40)); notes.append((t + B / 4, .2, "drum", 62, 52))
        if int(e) % 2 == 1: tone.add(two(bass(low[root(b)] - (12 if low[root(b)] > 40 else 0), B * .46)), t)
for (s, n), (z, _) in zip(ROOT, ROOT[1:] + [(END - 1, "")]):
    M = mel[n].split()
    for i in range(int(round((z - s) * 2))):
        b = s + i / 2
        if silent(b) or M[i % 16] == "-": continue
        for q, v, up in ((GUITAR, 96, 0), (DULC, 62, 12), (PIZZ, 58, 12)): notes.append((T(b), .5, q, key(M[i % 16]) + up, v - 10 * (i % 2)))
    notes += [(T(s), T(min(z, LIFT if s < LIFT else 99) - s) * .97, STRINGS, key(x), 46) for x in pad[n].split()]
notes += [(T(END - 1), 1.4, q, key(x), v) for q, x, v in ((GUITAR, "D4", 100), (DULC, "D5", 70), (GUITAR, "A3", 90), (STRINGS, "D3", 50), (TIMP, "D2", 80))]; drum.add(two(K_), T(END - 1))
P = play([x for x in notes if x[2] != "drum"]); R = play([x for x in notes if x[2] == "drum"]); n = max(LEN, 1); cut = lambda x: np.pad(x, ((0, max(0, n - len(x))), (0, 0)))[:n]; one = lambda x: x / (np.abs(x).max() + 1e-9)
duck = np.ones(n); t = tt(.26)
for b in range(END):
    if not silent(b): i = int(T(b) * SR); duck[i: i + len(t)] = np.minimum(duck[i: i + len(t)], (.38 + .62 * np.clip(t / .24, 0, 1) ** 1.4)[: max(0, n - i)])   # everything breathes with the drum
P = cut(P); P[int(T(LIFT) * SR): int(T(SLAM) * SR)] *= np.concatenate([np.linspace(1, 0, 4800), np.zeros(int(T(SLAM) * SR) - int(T(LIFT) * SR) - 4800)])[:, None]                       # the music stops dead
R = cut(R); R[int(T(LIFT) * SR): int(T(SLAM) * SR)] *= np.concatenate([np.linspace(1, 0, 4800), np.zeros(int(T(SLAM) * SR) - int(T(LIFT) * SR) - 4800)])[:, None]
music = one(cut(drum.x)) * db(-6.5) + (one(cut(tone.x)) * db(-11) + one(cut(P)) * db(-6)) * duck[:, None] + one(R) * db(-9)
far = np.zeros(n); g = int(.10 * SR)
for i, (_, a, w, e) in enumerate(SHOTS): far[int(T(a) * SR): int(T(w - .15) * SR)] = 1
far[int(T(SHOTS[-1][3]) * SR): int(T(SHOTS[-1][3] + 1.0) * SR)] = 1; far = np.clip(np.convolve(far, np.hanning(g) / np.hanning(g).sum(), "same"), 0, 1)[:, None]; dull = filt(filt(music, "low", 480), "high", 130) * 1.15; music = music * (1 - far) + dull * far

# ---------------------------------------------------------------- recordings
tr = Track()
for i, (nm, a, w, e) in enumerate(SHOTS):
    ta, tw = T(a), T(w); hold = (w - a) * B - (.85 if nm == "nike" else .22)
    if i: sfx(tr, "switch", ta, -12, dur=.25)
    sfx(tr, "shutter" if i % 2 == 0 else "shutter2", ta + hold - .02, 2)
    if nm == "nike": sfx(tr, "swish", tw - 1.75 * B, -9, dur=.4, pan=.5); sfx(tr, "swish", tw - .95 * B, -13, dur=.3, pan=.3, speed=1.25)
    sfx(tr, "whoosh", tw - .24, 0, dur=.75, at=.42, fo=.35, pan=.1); sfx(tr, "boom", tw + .02, -5, dur=1.2, fo=.8, low=200)
t = T(3); sfx(tr, "wind", t, -9, dur=T(5), at=3, fi=.2, fo=.3); sfx(tr, "stone", t + .08, -7, speed=1.5, dur=.5); sfx(tr, "rattle", t + .10, -13, dur=.9, fo=.6, high=900, speed=.7); sfx(tr, "whoosh", t + .3, -11, speed=.7)
t = T(10); sfx(tr, "lego", t - .06, -4, speed=1.7); tr.add(two(fizz(1.7) * .55, -.1), t); sfx(tr, "hiss2", t - .01, -2, dur=.35, fo=.28, speed=1.15); [sfx(tr, "cup", t + q, -9 - j, pan=p, speed=v) for j, (q, p, v) in enumerate(((.42, -.5, 1.7), (.55, -.35, 2.0), (.95, .5, 1.8), (1.15, .3, 2.15)))]
t = T(16); [sfx(tr, "flap", t + q, g, pan=p, speed=v, hall=.25) for q, g, p, v in ((.40, 2, -.3, .62), (.56, 0, .4, .70), (1.18, 1, .35, .66), (1.36, 1, .45, .60))]; sfx(tr, "wind", t + .3, -11, dur=1.7, at=9, fi=.3, fo=.4, high=300)
t = T(23); sfx(tr, "bowl", t + .05, -10, dur=2.2, fo=1.4, speed=1.25, hall=.3); sfx(tr, "cup", t + .42, -9, speed=1.35, pan=.4); sfx(tr, "cup", t + 1.0, -12, speed=1.5, pan=.3)
t = T(LIFT); sfx(tr, "lego2", t - .11, -3, speed=1.1); sfx(tr, "whoosh", t - .08, -2, dur=.6, at=.40, fo=.35, speed=1.35)
t = T(SLAM); sfx(tr, "whoosh", t - .30, -5, dur=.34, at=.30, fo=.04, speed=1.5); sfx(tr, "thump", t, 6, dur=.9, fo=.5); sfx(tr, "slam", t, 1, dur=.7, fo=.45, speed=1.25); sfx(tr, "impact", t, 0, dur=1.4, fo=.9); [sfx(tr, "lego" if j % 2 else "lego2", t + .015 + .035 * j, -8 - j, pan=-.6 + .24 * j, speed=1.3 + .1 * j) for j in range(6)]; sfx(tr, "rattle", t + .12, -9, dur=1.0, fo=.8, high=3200)
t = T(SHOTS[-1][3]); sfx(tr, "switch", t, -10, dur=.25); [tr.add(two(beep(2100)), t + q) for q in (.10, .20)]; sfx(tr, "thump", t + .38, -3, dur=.6, fo=.4); sfx(tr, "thump", t + .38 + B / 2, -1, dur=.6, fo=.4); sfx(tr, "bowl", T(SHOTS[-1][3] + 2), -8, dur=2., fo=1.2, speed=1.12); sfx(tr, "shutter", T(END) - .09, 2)
room_ = np.zeros(n)
for _, a, w, e in SHOTS: room_[int(T(a) * SR): int(T(w) * SR)] = 1
x = music * db(-1) + cut(tr.x) * db(2.5) + cut(two(filt(rng.standard_normal(n), "low", 700) * .010 * room_)); x = filt(x, "high", 28); f = int(.012 * SR); x[-f:] *= np.linspace(1, 0, f)[:, None]
for _ in range(3):                                                                    # -14 LUFS, peaks held softly
    g = np.abs(x).max(1); env = np.sqrt(np.convolve(np.maximum(g, .60) ** 2, np.hanning(960) / np.hanning(960).sum(), "same")); x = x * (.60 / np.maximum(env, .60))[:, None] ** .85; sf.write(out, x, SR, subtype="FLOAT"); x = x * db(-14 - loud(out))
x = np.tanh(x / .72) * .72 * 1.04; sf.write(out, x, SR, subtype="PCM_16"); print("LUFS", round(loud(out), 1), "peak dB", round(20 * np.log10(np.abs(x).max()), 1), "seconds", round(len(x) / SR, 2))
