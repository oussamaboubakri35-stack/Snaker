#!/usr/bin/env python3
"""Puts a real voice, recorded on a phone, on one video.

usage: my_voice.py SCENE RECORDING [--deep]      SCENE = beb hnach hanout dhell achbe7. RECORDING = any audio or video file of a phone
The person reads all the lines of the scene (sound/voice/lines.txt) in order in ONE recording, about 2 seconds of silence between the lines.
The program cuts it at the longest silences, takes the noise of the room away and writes sound/my_voice/SCENE_N.flac.
That folder stays on this machine (the repository is public). Then:  VOICE=my_voice node tools/render.mjs films.json --only ID --audio
--deep: half a tone to one tone lower, the same person.      Needs: ffmpeg (with rubberband), numpy scipy soundfile
"""
import os
import subprocess
import sys
import tempfile

import numpy as np
import soundfile as sf

SR = 48000
SOUND = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sound")
scene, src = sys.argv[1:3]
want = [l.strip().split("|")[2] for l in open(os.path.join(SOUND, "voice", "lines.txt"), encoding="utf8") if l.startswith(scene + "|")]
deep = ",rubberband=pitch=0.92:formant=preserved" if "--deep" in sys.argv else ""

with tempfile.TemporaryDirectory() as d:
    subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vn", "-ac", "1", "-ar", str(SR), "-af", "highpass=f=70,afftdn=nr=14:nf=-38:tn=1" + deep, "-c:a", "pcm_f32le", d + "/a.wav"], check=True)
    x = sf.read(d + "/a.wav")[0]

level = np.sqrt(np.convolve(x ** 2, np.ones(1440) / 1440, "same"))[::480]                        # 100 values a second
loud, floor = np.percentile(level, 95), np.percentile(level, 10)
talk = level > max(.07 * loud, min(3 * floor, .2 * loud))
runs, a = [], None                                                                                 # pieces of speech: (start, end)
for i, t in enumerate(np.append(talk, False)):
    if t and a is None:
        a = i
    if not t and a is not None:
        if i - a >= 8 and level[a:i].max() > .25 * loud:                                           # shorter or much quieter: a click, a breath, the phone being put down
            runs.append((a, i))
        a = None
gaps = sorted(range(len(runs) - 1), key=lambda i: runs[i][1] - runs[i + 1][0])[: len(want) - 1]    # the longest silences are the ones between the lines
if len(runs) < len(want):
    sys.exit(f"{scene}: {len(want)} lines wanted, only {len(runs)} pieces of speech found. Leave 2 seconds of silence between the lines.")
cuts = [-1] + sorted(gaps) + [len(runs) - 1]
inside = max([runs[i + 1][0] - runs[i][1] for i in range(len(runs) - 1) if i not in gaps], default=0) / 100
between = min([runs[i + 1][0] - runs[i][1] for i in gaps], default=999) / 100

out = os.path.join(SOUND, "my_voice")
os.makedirs(out, exist_ok=True)
for n, (p, q) in enumerate(zip(cuts, cuts[1:]), 1):
    s, e = max(0, runs[p + 1][0] - 6), runs[q][1] + 14
    y = x[s * 480: e * 480].copy()
    y[:480] *= np.linspace(0, 1, 480); y[-4800:] *= np.linspace(1, 0, min(4800, len(y)))
    sf.write(os.path.join(out, f"{scene}_{n}.flac"), y / abs(y).max() * .9, SR)
    print(f"{scene}_{n}: from {s / 100:.1f} s, {len(y) / SR:.1f} s long   {want[n - 1]}")
print(f"shortest silence between lines {between:.2f} s, longest inside a line {inside:.2f} s" + ("   CHECK: too close, a line may be cut in the wrong place" if between < inside + .25 else ""))
