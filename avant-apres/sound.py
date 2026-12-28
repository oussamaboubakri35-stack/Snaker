#!/usr/bin/env python3
"""Step 5c: the sound of the film: real recordings (CC0) and our own music, a maqsum rhythm with a small Hijaz line. usage: sound.py OUT.wav"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/../ras-el-3am/tools"); sys.path.insert(0, HERE)
from mix import *  # noqa: E402,F403
from edit import BEAT, END, SHOTS  # noqa: E402

B, tr, notes, DULC = BEAT, Track(), [], 15
riff = {"harissa": "D5 - C5 A#4 A4 - F#4 A4", "manar": "G4 A4 A#4 - A4 G4", "boga": "F#4 G4 A4 - G4 F#4", "warda": "D#4 F#4 G4 - F#4 D#4", "oxo": "D4 F#4 A4 - D5 C5"}
root = {"harissa": "D2", "manar": "G2", "boga": "D2", "warda": "C2", "oxo": "D2"}; pad = {"harissa": "D3 A3 D4", "manar": "G3 A#3 D4", "boga": "D3 F#3 A3", "warda": "C3 G3 C4", "oxo": "D3 F#3 A3"}


up = lambda names: re.sub(r"\d", lambda q: str(int(q[0]) + 1), names)                                              # an octave higher


def rhythm(t0, eighths, v=1.):
    """D T - T D - T - with a tambourine"""
    for i in range(eighths):
        t = t0 + i * B / 2; k = "DT-TD-T-"[i % 8]; notes.append((t, .2, "drum", 54, int((34 if i % 2 else 46) * v)))
        if k == "D": notes.extend([(t, .4, "drum", 64, int(112 * v)), (t, .5, "drum", 36, int(84 * v))])
        if k == "T": notes.append((t, .3, "drum", 60, int(88 * v)))
        if i % 4 == 3: notes.append((t + B / 4, .2, "drum", 62, int(56 * v)))


for n, a, w, e in SHOTS:
    ta, tw, k = a * B, w * B, (e - w) * 2; names = riff[n]
    notes += line(tw, B / 2, names, GUITAR, 92, .5) + line(tw, B / 2, up(names), DULC, 58, .6) + line(tw, B / 2, names, PIZZ, 60, .3)
    notes += [(tw + q * B, B * .9, BASS, key(root[n]) + 12 * (q % 2 == 1 and q > 1), 92) for q in range(e - w)] + chord(tw, (e - w) * B * .96, pad[n], STRINGS, 44); rhythm(tw, k)
    notes += [(ta + q * B / 2, .3, PIZZ, key("A4") + (1 if q % 2 else 0), 46) for q in range((w - a) * 2)]                        # waiting, on the phone photo
t = SHOTS[-1][3] * B
notes += line(t, B / 2, "D5 - A#4 A4 G4 F#4 D#4 - D4", GUITAR, 96, .7) + line(t, B / 2, "D6 - A#5 A5 G5 F#5 D#5 - D5", DULC, 60, .8) + [(t + 4 * B, 2.2, STRINGS, key(x), 54) for x in "D3 F#3 A3 D4".split()] + [(t + q * B, B, BASS, key(x), 94) for q, x in enumerate("D2 D2 G2 C2 D2".split())] + [(t + 4 * B, 2, TIMP, key("D2"), 84)]; rhythm(t, 8)
m = sum(np.pad(q, ((0, 40 * SR - len(q)), (0, 0))) for q in (play([x for x in notes if x[2] != "drum"]), play([x for x in notes if x[2] == "drum"]))); tr.add(m / np.abs(m).max() * db(-7), 0)

for i, (n, a, w, e) in enumerate(SHOTS):
    ta, tw, d = a * B, w * B, (e - w) * B
    sfx(tr, "switch", ta, -10, dur=.3); sfx(tr, "shutter" if i % 2 == 0 else "shutter2", tw - .16, 3); sfx(tr, "whoosh", tw - .10, -1, dur=.7, at=.45, fo=.3); sfx(tr, "boom", tw, -5, dur=1.3, fo=.8, low=220)
    if n in ("harissa", "manar"): sfx(tr, "water", tw, -7, dur=d, at=2 + 3 * i, fi=.15, fo=.12)
    if n == "harissa": sfx(tr, "power", tw + .25, -9, dur=1.2, fo=.5)
    if n == "boga": sfx(tr, "hiss2", tw + .10, -2, dur=.9, fo=.5); [sfx(tr, "cup", tw + q, -9 - 2 * j, pan=(-.4, .5, -.1)[j], speed=(1.25, 1.45, 1.1)[j]) for j, q in enumerate((.42, .66, 1.05))]
    if n == "warda": sfx(tr, "wind", tw, -9, dur=d, at=4, fi=.2, fo=.15); sfx(tr, "rattle", tw + .3, -12, dur=.8, fo=.4, high=1500)
    if n == "oxo": [sfx(tr, "lego" if j % 2 else "lego2", tw + .20 + .055 * j, -9, pan=-.6 + .17 * j, speed=.9 + .06 * j) for j in range(8)]; sfx(tr, "stone", tw + .75, -6, speed=1.4, dur=.5)
sfx(tr, "impact", t + .40, -5, dur=1.6, fo=.9); sfx(tr, "bowl", t + .75, -9, dur=2.6, fo=1.2)
x = tr.x[: int(END * B * SR)]; x[-int(.35 * SR):] *= np.linspace(1, 0, int(.35 * SR))[:, None] ** 1.5; x = filt(x, "high", 30)
o = os.path.abspath(sys.argv[1])
for _ in range(3):                                                                                                         # -14 LUFS, peaks held softly
    g = np.abs(x).max(1); env = np.sqrt(np.convolve(np.maximum(g, .62) ** 2, np.hanning(960) / np.hanning(960).sum(), "same")); x = x * (.62 / np.maximum(env, .62))[:, None] ** .85; sf.write(o, x, SR, subtype="FLOAT"); x = x * db(-14 - loud(o))
x = np.tanh(x / .66) * .66 * 1.04; sf.write(o, x, SR, subtype="PCM_16"); print("LUFS", round(loud(o), 1), "peak dB", round(20 * np.log10(np.abs(x).max()), 1), "seconds", len(x) / SR)
