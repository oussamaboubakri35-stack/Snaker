#!/usr/bin/env python3
"""The sound of one video: a deep calm voice, real recordings (sound/sfx, CC0) and calm music on recorded instruments.

usage: mix.py SCENE out.wav [--no-voice]      SCENE = beb hnach hanout dhell achbe7. --no-voice: recordings and music only.   Needs: fluidsynth fluid-soundfont-gm ffmpeg, numpy scipy soundfile
"""
import os
import re
import struct
import subprocess
import sys
import tempfile

import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt

SR, DUR = 48000, 25.0
N = int(SR * DUR)
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sound")
BANK = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
VOICE = os.environ.get("VOICE", "voice")                                             # folder of the spoken lines: voice, or my_voice (see my_voice.py)
rng = np.random.default_rng(3)
db = lambda x: 10 ** (x / 20)


def filt(x, kind, f, n=2):
    return sosfilt(butter(n, f, kind, fs=SR, output="sos"), x, axis=0)


def room(d, dark=5000):
    """a stereo room: noise that dies away in d seconds"""
    t = np.arange(int(d * SR)) / SR
    r = filt(rng.standard_normal((len(t), 2)), "low", dark) * np.exp(-6.9 * t / d)[:, None]
    r[: int(.012 * SR)] = 0
    return r / np.sqrt((r ** 2).sum(0))


HALL, SMALL = room(2.8, 3800), room(.7, 6000)
wet = lambda x, r: np.stack([fftconvolve(x[:, k], r[:, k]) for k in (0, 1)], 1)


def load(name):
    x, sr = sf.read(os.path.join(HERE, name + ".flac"))
    return x if sr == SR else resample_poly(x, SR // np.gcd(SR, sr), sr // np.gcd(SR, sr))


class Track:
    def __init__(self):
        self.x = np.zeros((N + 4 * SR, 2))

    def add(self, x, t):
        i = int(t * SR)
        x = x[max(0, -i): len(self.x) - i]
        self.x[max(0, i): max(0, i) + len(x)] += x


def fit(v, room):
    """a voice line that is longer than its place: first shorter silences between words, then a little faster (15% at most, same pitch)"""
    if len(v) > room * SR:
        e = np.sqrt(np.convolve(v ** 2, np.ones(960) / 960, "same")); quiet = np.append(e < .03 * e.max(), False); a, runs = None, []
        for i in range(0, len(quiet), 48):
            if quiet[i] and a is None: a = i
            if not quiet[i] and a is not None: runs.append((a, i)); a = None
        for a, b in sorted(runs, key=lambda r: r[0] - r[1]):
            cut = min(b - a - int(.16 * SR), len(v) - int(room * SR))
            if cut > 0 and a > 0:
                m, k = (a + b) // 2, 240; w = np.linspace(0, 1, k); l, r = v[: m - cut // 2], v[m - cut // 2 + cut:]
                v = np.concatenate([l[:-k], l[-k:] * (1 - w) + r[:k] * w, r[k:]]); break
    if len(v) > room * SR:
        with tempfile.TemporaryDirectory() as d:
            sf.write(d + "/a.wav", v, SR, subtype="FLOAT"); subprocess.run(["ffmpeg", "-v", "error", "-i", d + "/a.wav", "-af", f"atempo={min(1.15, len(v) / SR / room):.4f}", "-c:a", "pcm_f32le", d + "/b.wav"], check=True); v = sf.read(d + "/b.wav")[0]
    return v


def sfx(tr, name, t, gain=0, pan=0, dur=None, at=0, fi=0, fo=.12, speed=1, low=None, high=None, hall=0):
    """one recording at time t. gain in dB, pan -1 to 1, at = where to start in the file, speed below 1 = slower and deeper"""
    x = load("sfx/" + name)[int(at * SR):]
    if speed != 1:
        x = np.interp(np.arange(0, len(x) - 1, speed), np.arange(len(x)), x)
    if dur:
        while len(x) < dur * SR:                                                     # long backgrounds: loop with a cross-fade
            k = int(.8 * SR); w = np.linspace(0, 1, k); x = np.concatenate([x[:-k], x[-k:] * (1 - w) + x[:k] * w, x[k:]])
        x = x[: int(dur * SR)].copy()
    else:
        x = x.copy()
    x = filt(x, "low", low) if low else x
    x = filt(x, "high", high) if high else x
    for k, e in ((int(fi * SR), 0), (int(min(fo * SR, len(x))), 1)):
        if k:
            r = .5 - .5 * np.cos(np.pi * np.linspace(0, 1, k))
            if e: x[-k:] *= r[::-1]
            else: x[:k] *= r
    x = x / (np.sqrt(np.convolve(x ** 2, np.ones(4800) / 4800, "same").max()) + 1e-9) * db(-18 + gain)     # same loudness for every recording
    s = np.stack([x * np.sqrt((1 - pan) / 2), x * np.sqrt((1 + pan) / 2)], 1) * 1.414
    tr.add(s, t)
    if hall:
        tr.add(wet(s, HALL) * hall, t)


# ---------------------------------------------------------------- music: a small score, played by the sound bank
PIANO, BOX, CELESTA, VIBES, GUITAR, BASS, CELLO, STRINGS, PIZZ, HARP, TIMP, CHOIR, PAD = 0, 10, 8, 11, 24, 32, 42, 49, 45, 46, 47, 52, 89


def midi(notes, path):
    """notes: (time, length, instrument, key, loudness 0-127, pan 0-127)"""
    chan, ev = {}, []
    for t, d, prog, key, vel, *pan in sorted(notes):
        c = chan.setdefault(prog, [i for i in range(16) if i != 9][len(chan)]) if prog != "drum" else 9
        ev += [(t, 1, bytes([0x90 | c, int(key), int(vel)])), (t + d, 0, bytes([0x80 | c, int(key), 0]))]
    head = [(0, -1, bytes([0xC0 | c, p])) for p, c in chan.items()] + [(0, -1, bytes([0xC9, 48]))]
    head += [(0, -1, bytes([0xB0 | c, 10, {PIANO: 58, CELLO: 80, STRINGS: 50, HARP: 84, GUITAR: 48, PIZZ: 76}.get(p, 64)])) for p, c in chan.items()]
    var = lambda n: bytes([n & 127]) if n < 128 else var(n >> 7)[:-1] + bytes([(n >> 7 & 127) | 128, n & 127]) if n < 16384 else bytes([(n >> 14) | 128, (n >> 7 & 127) | 128, n & 127])
    out, last = b"", 0
    for t, _, m in sorted(head + ev, key=lambda e: (e[0], e[1])):
        k = round(t * 960); out += var(k - last) + m; last = k                          # 480 ticks a beat, 120 beats a minute
    out += b"\x00\xff\x2f\x00"
    open(path, "wb").write(b"MThd" + struct.pack(">IHHH", 6, 0, 1, 480) + b"MTrk" + struct.pack(">I", len(out)) + out)


def play(notes):
    with tempfile.TemporaryDirectory() as d:
        midi(notes, d + "/m.mid")
        subprocess.run(["fluidsynth", "-ni", "-q", "-g", ".5", "-r", str(SR), "-R", "0", "-C", "0", "-F", d + "/m.wav", BANK, d + "/m.mid"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        x, _ = sf.read(d + "/m.wav", always_2d=True)
    x = filt(x, "low", 7500)                                                         # softer than the raw bank
    return x + wet(x, HALL)[: len(x)] * .5


K = {n: i for i, n in enumerate("C C# D D# E F F# G G# A A# B".split())}
key = lambda s: K[s[:-1]] + 12 * (int(s[-1]) + 1)


def chord(t, d, names, prog=STRINGS, vel=46):
    return [(t, d, prog, key(n), vel) for n in names.split()]


def line(t, step, names, prog=PIANO, vel=52, ring=2.4):
    """notes one after the other, '-' is a silence"""
    return [(t + i * step, ring, prog, key(n), vel - (i % 2) * 6) for i, n in enumerate(names.split()) if n != "-"]


def pulse(t, end, step, vel=50, k=36):
    """a soft big drum, like a slow heart"""
    return [(x, 1.5, "drum", k, vel) for x in np.arange(t, end - .01, step)]


# ---------------------------------------------------------------- the five videos: voice (line number: time), sounds, music
def beb(s):
    s("wind", 0, -17, dur=21.2, fi=1, low=900); s("crickets", 0, -25, dur=25, fi=1, fo=.8)
    s("hinge", .5, -9, pan=-.2, hall=.3)
    for i, t in enumerate((4.5, 5.6, 6.7, 7.8)):                                         # one push for each day
        s("creak", t - .28, -10 + i, at=.6 + i * 1.7, dur=.75, fi=.05, fo=.3, speed=.85, pan=-.25 + i * .15, hall=.3); s("thump", t, -4 + 1.5 * i, speed=.9, hall=.4)
    s("whoosh", 8.7, -13, hall=.3); s("cup", 10.2, -18); s("cup", 11.8, -17, speed=1.12); s("cup", 13.25, -22, speed=1.26)
    s("steps", 15.6, -13, dur=3.4, fo=.8, speed=.94, hall=.25); s("creak", 16.2, -9, at=1, dur=4.8, fi=.8, fo=.2, speed=.8, hall=.35)
    s("slam", 21, 5, speed=.8, hall=.6); s("impact", 21, 3, hall=.2); s("switch", 21.75, -14); s("bowl", 21.9, -17, speed=.75, hall=.4)
    m = chord(0, 4.6, "D2 A2", CELLO, 58) + chord(0, 9, "D3 A3 F4", STRINGS, 34) + line(.3, 1.05, "D5 - A4 F4", PIANO, 46)
    m += [n for i, t in enumerate((4.5, 5.6, 6.7, 7.8)) for n in [(t, 1.2, PIANO, key(("D3", "C3", "A#2", "A2")[i]), 60 + 4 * i), (t, 1.1, CELLO, key(("D2", "C2", "A#1", "A1")[i]) + 12, 60)]]
    m += chord(9, 3.2, "A#2 F3 D4 A4", STRINGS, 46) + chord(12.2, 3.3, "F2 C3 A3 G4", STRINGS, 48) + line(9.2, .8, "D5 F5 A5 F5 C5 F5 A5 G5", PIANO, 46)
    m += chord(15.5, 5.4, "D2 D3 G#3", STRINGS, 44) + chord(15.5, 5.3, "D2", CELLO, 60) + pulse(15.6, 18.6, .95, 54) + pulse(18.5, 20.8, .62, 62)
    m += chord(21.8, 3, "D2 A2 F3 E4", STRINGS, 42) + line(22, .62, "A4 D5 E5 A5", PIANO, 44, 3)
    return {1: .45, 2: 5.0, 3: 9.35, 4: 16.3, 5: 21.6}, m


def hnach(s):
    s("frogs", 0, -21, dur=25, fi=1.2, fo=.7); s("water", 0, -17, dur=13.8, fi=.6, low=2600); s("wind", 0, -20, dur=14, at=4, fi=1, low=500)
    s("rattle", .5, -15, dur=2, fi=.4, fo=.7, high=1500, pan=.35); s("hiss", 3, -13, dur=1, fi=.1, fo=.4, pan=.4, hall=.3)
    s("whoosh", 4.85, -13, speed=.8); s("hiss2", 5.35, -8, pan=.35, hall=.3); s("rattle", 7.5, -14, dur=1.6, at=2.4, fi=.3, fo=.5, high=1500); s("boom", 7.0, -9, speed=.8)
    s("water", 9, -10, at=6, dur=4.6, fi=.4, fo=.6); s("hiss", 12.3, -14, at=1, dur=1.2, fi=.3, fo=.5, pan=.3)
    s("switch", 13.86, -6); s("power", 13.9, -9, dur=3.5, fo=1.5, high=70); s("impact", 14, 1, hall=.3); s("bowl", 14.05, -12, hall=.5)
    for i, t in enumerate((18.2, 19.1, 20.0)):
        s("swish", t - .15, -14, pan=(i - 1) * .4); s("thump", t, -10, speed=1 + i * .12)
    s("whoosh", 21, -15); s("bowl", 22.4, -17, speed=1.12, hall=.4); s("hiss2", 24.2, -15, dur=.7, fo=.4)
    m = chord(0, 9, "D2", CELLO, 58) + chord(0, 5, "D3 D#3", STRINGS, 30) + chord(5, 4, "C#3 D3 A3", STRINGS, 34) + chord(9, 4.9, "C2 C3", CELLO, 60) + chord(9, 4.9, "C3 G3 D#4", STRINGS, 40)
    m += line(1.6, 1.7, "A4 G#4 - F4 - D4", PIANO, 38, 3) + pulse(5.9, 9, 1.0, 44) + pulse(9.4, 12, .8, 52) + pulse(12, 13.7, .55, 60)
    m += chord(14, 4.2, "D2 A2 F#3 D4 A4", STRINGS, 60) + chord(14, 4.1, "D2", CELLO, 62) + chord(18.2, 2.9, "B1 B2 F#3 D4", STRINGS, 54) + chord(21.1, 3.8, "G1 G2 D3 B3 F#4", STRINGS, 52)
    m += line(14.6, .45, "D5 A4 F#5 A4 E5 A4 F#5 D5", PIANO, 46) + line(18.2, .45, "B4 F#4 D5 F#4 C#5 F#4", PIANO, 46) + line(21.3, .45, "D5 B4 F#5 B4 A5 F#5 D5", PIANO, 44, 3)
    return {1: .7, 2: 5.35, 3: 9.5, 4: 11.75, 5: 14.9, 6: 18.1, 7: 21.2}, m


def hanout(s):
    s("murmur", 0, -19, dur=12, fi=.4, fo=1.4, low=2200); s("steps", 0, -12, dur=10.8, fi=.2, fo=1, pan=-.2); s("steps", .23, -15, at=2, dur=10.4, fi=.2, fo=1, speed=1.12, pan=.45)
    s("whoosh", 3.2, -16); s("whoosh", 7.45, -16, speed=.9)
    for t, d, g in ((10.68, .12, -11), (10.96, .11, -9), (11.26, .12, -8)):              # the sign tries three times
        s("switch", t, g, dur=.2, fo=.1); s("power", t, g, at=.3, dur=d + .15, fo=.08, high=90)
    s("switch", 11.58, -4); s("power", 11.6, -6, dur=5, fo=2.5, high=70); s("impact", 11.6, -1, hall=.25); s("bowl", 11.65, -14, hall=.4)
    s("woah", 14.9, -13, speed=.86, hall=.35); s("murmur", 12.4, -17, at=3, dur=12.2, fi=1.2, fo=.8, low=3500)
    for i, t in enumerate((13.1, 14.3, 15.2, 18.3, 19.1, 21.3, 22.7, 23.6)):
        s(("shutter", "shutter2")[i % 2], t, -17, pan=.6 * np.sin(t * 9))
    s("whoosh", 19.8, -15); s("bowl", 21.6, -18, speed=1.12, hall=.4)
    m = chord(0, 5.2, "A2 E3 C4", STRINGS, 36) + chord(5.2, 5.4, "F2 C3 A3", STRINGS, 36) + line(.2, .83, "E5 - C5 A4 - B4 C5 - A4 - F4 A4", PIANO, 44, 3)
    m += chord(11.6, 4.2, "C2 G2 E3 C4 G4", STRINGS, 56) + chord(15.8, 4.1, "A1 A2 E3 C4 G4", STRINGS, 52) + chord(19.9, 4.8, "F1 F2 C3 A3 E4", STRINGS, 52)
    m += line(12.1, .48, "G4 C5 E5 G5 E5 C5 D5 E5", PIANO, 46) + line(15.95, .48, "A4 C5 E5 G5 E5 C5 B4 C5", PIANO, 46) + line(20, .48, "F4 A4 C5 E5 C5 A4 G4 A4 C5", PIANO, 44, 3)
    m += [(t, .9, BASS, key(n), 56) for t, n in zip(np.arange(11.6, 24.3, 1.0), "C2 G1 C2 G1 A1 E2 A1 E2 F1 C2 F1 C2 F1".split())]
    return {1: .4, 2: 3.55, 3: 7.7, 4: 12.2, 5: 16.0, 6: 20.25}, m


def dhell(s):
    s("wind", 0, -25, dur=25, fi=.6, fo=.6, low=350); s("cup", .25, -12); s("switch", .02, -9)
    s("whoosh", 1.45, -13, speed=.85, hall=.3); s("boom", 1.84, -7, hall=.2)
    s("whoosh", 5.1, -14); s("thump", 5.4, -10, speed=1.2)
    for i in range(5):
        s("flap", 6.4 + i * .57, -11, speed=.62 + .05 * (i % 2), pan=-.35, hall=.25)
    s("whoosh", 8.9, -14); s("thump", 9.2, -10); s("stone", 10.05, -8, speed=.6, hall=.35); s("boom", 10.25, -9, speed=.9)
    s("switch", 13.02, -8, low=6000); s("drop", 13.05, -7, speed=.8); s("whistle", 13.1, -23, dur=1.6, fi=.4, fo=.5)
    s("switch", 14.5, -4); s("power", 14.5, -13, dur=1.4, fo=.7, high=80); s("impact", 14.55, -5, hall=.2)
    s("hiss", 17.1, -17, dur=1.1, fi=.2, fo=.5); s("impact", 18.4, 0, hall=.35); s("bowl", 18.4, -12, hall=.5); s("whoosh", 20.4, -14)
    for t, g in ((20.75, 1.0), (20.95, 1.15), (21.15, .9)):
        s("cup", t, -17, speed=g)
    low = lambda t0, ns: [(t0 + i * .95, .9, BASS, key(n), 58) for i, n in enumerate(ns.split())]
    m = low(0, "D2 A1 D2 A1 D2") + low(5.4, "A#1 F2 A#1 F2") + low(9.2, "G1 D2 G1 A1") + line(.1, .475, "D4 F4 A4 D5 - A4 F4 A4 - F4 D4", GUITAR, 58, 1.6) + line(5.5, .475, "D4 F4 A#4 D5 - A#4 F4", GUITAR, 58, 1.6) + line(9.3, .475, "D4 G4 A#4 D5 - C#5 A4", GUITAR, 58, 1.6)
    m += chord(1.84, 3.5, "D3 A3 F4", STRINGS, 40) + chord(5.4, 3.7, "A#2 F3 D4", STRINGS, 40) + chord(9.2, 3.7, "G2 D3 A#3 F4", STRINGS, 42)
    m += chord(14.55, 1.9, "D3 A3 F4", STRINGS, 38) + chord(16.4, 2, "A#2 F3 D4", STRINGS, 46) + chord(18.4, 2.2, "D2 A2 F#3 D4 A4", STRINGS, 60) + chord(20.6, 4.3, "G2 D3 B3 F#4", STRINGS, 46)
    m += line(16.5, .475, "D4 F4 A#4 D5 F5 A5", PIANO, 44) + line(18.45, .3, "D5 F#5 A5 D6", HARP, 58, 3) + line(20.7, .475, "D5 B4 G4 B4 F#5 D5 B4 D5", GUITAR, 54, 2.4)
    return {1: .6, 2: 5.75, 3: 9.6, 4: 13.35, 5: 16.65, 6: 20.8}, m


def achbe7(s):
    G, FIX = (3.4, 8.2, 13.0), 2.45
    s("wind", 0, -14, dur=18, fi=.5, fo=1, low=1200); s("whistle", .2, -20, dur=6.5, fi=1, fo=2, speed=.8, pan=.3); s("thunder", .1, -12, dur=5, at=.6, fi=.2, fo=2); s("crow", 2.5, -15, pan=-.5, hall=.4)
    s("boom", 1.0, -6, hall=.2); s("whistle", 8.3, -21, dur=5, fi=1, fo=2, speed=.7, pan=-.3); s("crow", 7.7, -18, pan=.6, hall=.5)
    for t in (3.45, 3.62, 3.8):
        s(("lego", "lego2")[int(t * 10) % 2], t, -11, pan=.2)
    s("lego2", G[0] + FIX, -7, speed=.8, hall=.2); s("swish", 8.45, -14); s("whistle", 13.1, -15, dur=2.3, fi=.4, fo=.6, speed=.6, hall=.4)
    for a in G:
        s("impact", a, -9, speed=.9); s("whoosh", a + FIX - .25, -13); s("switch", a + FIX, -9); s("bowl", a + FIX + .02, -14, speed=1.5, hall=.3)
    s("impact", 17.9, -3); s("hooray", 17.95, -12, hall=.3); s("murmur", 18.6, -20, dur=6.2, fi=.8, fo=.8, low=3500); s("whoosh", 21.4, -15); s("bowl", 23.1, -18, speed=1.12, hall=.4)
    dark = [("D3 F3 G#3", "D2"), ("C3 D#3 F#3", "C2"), ("A#2 C#3 E3", "A#1")]; light = ["F4 A4 C5 F5", "G4 A#4 D5 G5", "A4 C5 E5 A5"]
    m = chord(0, 3.3, "D2", CELLO, 60) + chord(0, 3.3, "D3 G#3", STRINGS, 34) + line(.2, .52, "D5 F5 G#5 F5 D5 G#4", BOX, 50, 2)
    for a, (h, b), l in zip(G, dark, light):
        m += chord(a, FIX, h, STRINGS, 38) + chord(a, FIX, b, CELLO, 58) + line(a + .2, .55, "D5 G#5 D5 F5", BOX, 40, 1.5)
        m += line(a + FIX, .2, l, HARP, 58, 2) + chord(a + FIX, 2.2, " ".join(l.split()[:3]), STRINGS, 40) + line(a + FIX + .05, .4, l + " " + l.split()[1], PIZZ, 60, .4)
    m += chord(17.9, 3.6, "F2 C3 A3 F4 C5", STRINGS, 58) + chord(21.5, 3.4, "A#1 F2 D3 A#3 F4", STRINGS, 50) + line(18.0, .4, "F5 A5 C6 A5 F5 C5 A5 F5", BOX, 56, 2) + line(21.6, .4, "D5 F5 A#5 F5 D5 F5 A5", BOX, 50, 2.5)
    m += [(t, .7, BASS, key(n), 60) for t, n in zip(np.arange(17.9, 24.4, .8), "F1 C2 F1 C2 A#1 F2 A#1 F2 A#1".split())]
    return {1: .2, 2: 3.42, 3: 6.05, 4: 8.35, 5: 10.75, 6: 13.15, 7: 15.55, 8: 18.15, 9: 21.75}, m


def loud(path):
    r = subprocess.run(["ffmpeg", "-nostats", "-i", path, "-af", "ebur128=framelog=quiet", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])


def main(scene, out, voice=True):
    fx, vo = Track(), Track()
    lines, notes = globals()[scene](lambda *a, **k: sfx(fx, *a, **k))
    music = Track(); music.add(play(notes), 0)
    lines = {n: t for n, t in lines.items() if voice and os.path.exists(os.path.join(HERE, f"{VOICE}/{scene}_{n}.flac"))}          # a line without a file is not spoken
    ends = {}
    for n, t in lines.items():
        v = fit(load(f"{VOICE}/{scene}_{n}"), min([x for x in lines.values() if x > t], default=24.7) - t - .12)
        v = filt(v, "high", 55); v = v + .35 * filt(v, "band", [80, 180]) + .25 * filt(v, "high", 3500)      # a little warmer and clearer
        v = v / (np.sqrt(np.mean(v[abs(v) > .05 * abs(v).max()] ** 2)) + 1e-9) * db(-19); v = np.tanh(v * 2.2) / 2.2                 # same loudness for every line
        s = np.stack([v, v], 1); vo.add(s, t); vo.add(wet(s, SMALL) * .10, t); vo.add(wet(s, HALL) * .05, t); ends[n] = (t, round(t + len(v) / SR, 2))
    order = sorted(ends)
    for a, b in zip(order, order[1:]):
        if ends[a][1] > ends[b][0]:
            print(f"{scene}: line {a} ends at {ends[a][1]} after line {b} starts", file=sys.stderr)
    if ends and ends[order[-1]][1] > DUR - .1:
        print(f"{scene}: last line ends at {ends[order[-1]][1]}", file=sys.stderr)
    env = np.zeros(len(vo.x)); fade = np.hanning(int(.5 * SR))                                 # 1 while a line is spoken, with soft edges
    for a, b in ends.values():
        env[max(0, int((a - .1) * SR)): int((b + .1) * SR)] = 1
    env = fftconvolve(env, fade / fade.sum(), "same").clip(0, 1)[:, None]
    level = np.sqrt(np.clip(filt(music.x.mean(1) ** 2, "low", .25), 0, None)); mu = music.x / np.maximum(level, .25 * level.max())[:, None] ** .6      # the quiet and loud parts closer together
    mu = mu / np.sqrt(np.mean(mu[:N] ** 2)) * db(-26 if voice else -21); mid = mu - filt(filt(mu, "low", 300) + filt(mu, "high", 4500), "low", 20000)
    mu = mu - .4 * env * mid                                                                 # and room for the words inside the music
    parts = {"voice": vo.x[:N], "fx": (fx.x * (1 - .55 * env) * db(-3 if scene == "beb" else 1))[:N], "music": (mu * (1 - .55 * env))[:N]}      # the rest steps back when the voice speaks
    mix = sum(parts.values())
    f = int(.35 * SR); mix[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5
    for _ in range(4):                                                                # -14 LUFS, the level Instagram plays at
        sf.write(out, mix, SR, subtype="FLOAT"); g = db(-14 - loud(out)); mix = mix * g
        pk = np.abs(mix).max(1); hold = np.maximum.reduce([np.roll(pk, k) for k in range(-96, 97, 8)]); red = np.minimum(1, .62 / np.maximum(hold, 1e-9)); w = np.hanning(385); mix = mix * np.convolve(red, w / w.sum(), "same")[:, None]
    mix = np.clip(mix, -.7, .7); sf.write(out, mix, SR, subtype="PCM_16")
    print(scene, round(loud(out), 1), "LUFS, peak", round(20 * np.log10(np.abs(mix).max()), 1), "dB, voice", ends)
    if os.environ.get("STEMS"):
        for n, x in parts.items():
            sf.write(f"{out[:-4]}_{n}.wav", x, SR, subtype="FLOAT")


if __name__ == "__main__":
    main(*sys.argv[1:3], voice="--no-voice" not in sys.argv)
