#!/usr/bin/env python3
"""Builds the "3am Salah" reel around its recorded voice and writes it into the day file.

usage: python3 story/3am_salah/make.py days/2026-12-24.json      then: story/prep.py, render.mjs
voice_raw.wav (48 kHz mono) is cut in its own pauses and given a little more air (GAPS); every cut, caption and sound is placed on the
word times (W, seconds in the raw file). Copy this file for the next episode and change the words, the times and the shots.
"""
import json, pathlib, sys, wave
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
SR = 48000
OFF = .1                                                                # silence before the first word
GAPS = [(4.8, .25), (9.45, .15), (11.62, .2), (13.95, .3), (17.0, .35), (18.65, .25), (20.61, .9), (22.36, .5), (24.0, .45), (27.5, .45)]
m = lambda t: round(t + OFF + sum(g for s, g in GAPS if s < t), 3)      # time in the raw voice -> time in the reel

with wave.open(str(HERE / "voice_raw.wav")) as w:
    raw = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float)
parts, a = [np.zeros(int(OFF * SR))], 0
for s, g in GAPS + [(len(raw) / SR, 0)]:
    seg = raw[a:int(s * SR)].copy()
    f = 240                                                             # 5 ms fades so a cut never clicks
    seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
    parts += [seg, np.zeros(int(g * SR))]
    a = int(s * SR)
voice = np.concatenate(parts).astype(np.int16)
with wave.open(str(HERE / "voice.wav"), "wb") as w:
    w.setnchannels(1), w.setsampwidth(2), w.setframerate(SR), w.writeframes(voice.tobytes())

# caption words with the time each one is spoken
W = dict(
    s1=[[(.12, "3AM"), (.36, "SALAH"), (.64, "YA3MEL"), (1.12, "ATYAB"), (1.48, "BAMBALOUNI"), (1.96, "FEL 7OUMA")]],
    s3=[[(5.04, "30"), (5.55, "SNA"), (5.84, "FI NAFS"), (6.24, "EL BLASA...")], [(7.04, "W EL 3BED"), (7.48, "TET3ADDA,"), (8.2, "3INEHA"), (8.6, "FEL TÉLÉPHONE")]],
    s4=[[(9.74, "CHADD"), (10.0, "EL BAB"), (10.32, "BECH"), (10.48, "YSAKKER"), (10.88, "LEL E5ER"), (11.2, "MARRA...")]],
    s5=[[(11.95, "W9EF"), (12.16, "3LIH"), (12.4, "WA7ED,"), (12.88, "9ALLOU :"), (13.42, "STANNA !")]],
    s6=[[(14.12, "SAWWARLOU"), (14.56, "BAMBALOUNIYA"), (15.1, "WA7DA.")], [(15.65, "10"), (16.06, "SWANI,"), (16.55, "AKAHAW !")]],
    s7=[[(17.2, "EL SBA7,"), (17.9, "7ALL"), (18.16, "EL BAB...")]],
    s8=[[(18.9, "EL SAFF"), (19.34, "WSEL"), (19.74, "L5ER"), (20.14, "EL CHERI3 !")]],
    s9=[[(20.72, "W M3A"), (20.98, "EL 3ACHRA...")]],
    s10=[[(22.62, "5ATER"), (22.95, "KOL"), (23.18, "CHAY"), (23.42, "TBE3 !")]],
    s11=[[(24.26, "EL CLIENT"), (24.8, "MA YA3RAFCH"), (25.32, "CHKOUN"), (25.55, "EL A7SEN...")], [(26.22, "YA3RAF"), (26.62, "KEN"), (26.8, "LI"), (26.95, "YCHOUFOU.")]],
)
START = dict(s1=0, s2=m(2.94) - .1, s3=m(5.02) - .12, s4=m(9.72) - .1, s5=m(11.9) - .1, s6=m(14.1) - .08, s7=m(17.16) - .16, s8=m(18.82) - .1, s9=m(20.68) - .08, s10=m(22.5) - .14, s11=m(24.2) - .12, end=m(27.66) - .14)
START = {k: round(v * 30) / 30 for k, v in START.items()}               # cuts fall on frames
T = round((m(29.12) + 1.15) * 30) / 30
Z = dict(s1=[1.0, 1.08], s2=[1.02, 1.12], s3=[1.06, 1.0], s4=[1.0, 1.06], s5=[1.06, 1.0], s6=[1.13, 1.19], s7=[1.0, 1.03], s8=[1.0, 1.08], s9=[1.05, 1.05], s10=[1.0, 1.07], s11=[1.0, 1.05])
PAN = dict(s6=[None, [-120, -170]])                                      # picture moved up, so the caption stays off the camera's screen
TAKE = json.load(open(HERE / "take.json"))                              # the good seconds of each clip

keys, at, shots = list(START), START, []
for k, nxt in zip(keys, keys[1:]):
    d = at[nxt] - at[k]
    s = dict(clip=f"story/3am_salah/frames/{k}", n=round(d * 30), d=round(d, 4), z=Z[k])
    if k in PAN:
        s["pan"] = PAN[k]
    if k in TAKE:
        s["take"] = TAKE[k]
    if k in W:
        s["lines"] = [dict(words=[[round(max(0, m(t) - at[k]), 3), w] for t, w in line]) for line in W[k]]
    shots.append(s)
dur = lambda k: at[keys[keys.index(k) + 1]] - at[k]
end = at["end"]

c = lambda t, type, **o: dict(t=round(t, 3), type=type, **o)
N = lambda s: round(440 * 2 ** (s / 12), 2)
HZ = [-19, -18, -15, -14, -12, -11, -9, -7]                              # hijaz on D
cues = [c(0, "sizzle", dur=2.8, gain=1.0), c(0, "street", dur=at["s5"], gain=.5)]
for t, n in [(0, 0), (.36, 2), (.72, 3), (1.08, 4), (1.62, 3), (1.98, 2), (2.3, 1)]:
    cues += [c(t, "oud", f=N(HZ[n]), gain=.7, pan=-.1), c(t + .01, "oud", f=N(HZ[n] - 12), gain=.35, pan=.12)]
cues += [c(at["s2"], "hit", gain=.8), c(m(4.0), "hit", gain=.9), c(at["s2"], "pad", dur=at["s5"] - at["s2"] + .2, notes=[N(-19), N(-12), N(-7)], gain=.22)]
for t, n in [(.9, -7), (2.0, -12), (2.8, -9), (3.6, -11), (4.4, -12), (5.2, -14), (6.1, -12), (7.0, -14), (7.9, -18), (8.8, -19)]:
    cues.append(c(at["s2"] + t, "piano", f=N(n + 12), gain=.6))
cues += [
    c(at["s3"] + 2.0, "whoosh", dur=.5, gain=.3), c(at["s3"] + 2.8, "whoosh", dur=.5, gain=.3, pan=.4), c(at["s4"] + .2, "creak", dur=1.9, gain=.8),
    c(at["s5"], "slam", gain=1.2), c(m(13.42), "hit", gain=.7), c(at["s6"] - 1.6, "riser", dur=1.6, gain=.9),
    *[c(at["s6"] + x * dur("s6"), "shutter", gain=.8) for x in (.02, .36, .62, .88)], c(at["s6"], "hit", gain=.7),
    c(at["s6"], "groove", end=at["s7"], bpm=112, feel="maqsum", gain=1.7), c(m(16.9), "ding", gain=.45, f=1174.7),
    c(at["s7"], "creak", dur=.6, gain=1.1), c(at["s7"] + .4, "slam", gain=.8), c(at["s7"] + .6 * dur("s7"), "hit", gain=.55), c(at["s7"] + .767 * dur("s7"), "hit", gain=.85), c(at["s8"] - 1.2, "riser", dur=1.2, gain=.9),
    c(at["s8"], "hit", gain=1.0), c(at["s8"], "crowd", dur=dur("s8"), gain=1.2), c(at["s8"], "groove", end=at["s9"], bpm=112, feel="maqsum", gain=1.9),
    c(m(21.66), "slam", gain=1.3), c(m(21.66), "hit", gain=.7), c(m(22.2), "sad", gain=.6),
    c(at["s10"], "ding", gain=.7, f=1174.7), c(at["s10"] + .12, "ding", gain=.5, f=1568), c(at["s10"], "crowd", dur=dur("s10"), gain=.7),
    c(at["s10"], "groove", end=T - .5, bpm=112, feel="maqsum", gain=1.8), c(end, "hit", gain=.8), c(end + .05, "pop", gain=.6), c(T - .9, "sizzle", dur=.9, gain=.8)]

h2, h9 = at["s2"] + .06, m(21.66)
over = [
    dict(type="hook", t=round(h2, 3), d=round(at["s3"] - h2, 3), small="W GHODWA...", big="YSAKKER ?!", y=1070, lag=round(m(3.98) - h2, 3)),
    dict(type="arrow", t=round(at["s3"] + .3, 3), d=1.5, x=540, y=560, rot=0),
    dict(type="x", t=m(8.6), d=round(at["s4"] - m(8.6), 3), x=560, y=880),
    dict(type="flash", t=at["s6"], d=.18), dict(type="flash", t=round(at["s6"] + .36 * dur("s6"), 3), d=.15),
    dict(type="rec", t=round(at["s6"] + .1, 3), d=round(dur("s6") - .15, 3), x=96, y=300, count=10),
    dict(type="hook", t=h9, d=round(at["s10"] - h9, 3), small="", big="SAKKER ?!", y=330, lag=0)]
day = json.load(open(sys.argv[1]))
old = next(r for r in day["reels"] if r["id"] == "5_3am_salah")
item = dict(id="5_3am_salah", scene="story", coverAt=round(m(4.5), 2), workers=4, low=-9, voice=dict(file="story/3am_salah/voice.wav", gain=.9), shots=shots, over=over,
            end=dict(d=round(T - end, 4), small="Écris", big="VIDEO", after="en DM"), cues=cues, caption=old["caption"], **{k: old[k] for k in ("site", "site_on_hold") if k in old})
day["reels"] = [item if r["id"] == item["id"] else r for r in day["reels"]]
json.dump(day, open(sys.argv[1], "w"), indent=1, ensure_ascii=False)
print({k: round(v, 2) for k, v in at.items()}, "total", round(T, 2))
