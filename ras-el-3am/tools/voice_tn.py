#!/usr/bin/env python3
"""The Tunisian voice of the videos: an open model trained on Tunisian speech, run on this machine, free and allowed in ads (MIT).

    voice_tn.py say  WORK MODEL [KEY ...] [--takes 1,2,3]     several takes of the sentences of sound/voice/spoken.txt -> WORK/KEY_TAKE.wav
    voice_tn.py hear WORK ASR                                 cuts the takes into lines and writes down what a listening model hears -> WORK/lines.jsonl
    voice_tn.py pick WORK [LINE=TAKE ...]                     the best take of every line -> sound/voice/SCENE_N.flac

MODEL: the files of huggingface.co/oddadmix/lahgtna-chatterbox-v1, with t3_mtl23ls_v2.safetensors of bahaov11/tunisian-derja-tts-v3 in place of its own.
ASR: a faster-whisper model, best one trained on Tunisian. Needs: pip install chatterbox-tts faster-whisper librosa soundfile; ffmpeg with rubberband.
The voice itself was invented (sound/voice/reference.flac, see voice.py): nobody was cloned. Say in the post that the voice is made with AI.

What was learned:
- Sentences of 3 to 7 seconds. A line of two words alone comes out as nonsense, so two lines are said together ("...") and cut afterwards.
- French words in Latin letters (logo, video, posts), numbers in words.
- One take in three or four is right. The listening model finds it: 0 = every word heard as written.
"""
import collections
import glob
import json
import math
import os
import re
import subprocess
import sys

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
V = os.path.join(HERE, "..", "sound", "voice")
SAID = dict(l.strip().split("|") for l in open(os.path.join(V, "spoken.txt"), encoding="utf8") if l.strip())
MOODS = (("mid", .35, .9, .8), ("calm", .5, .6, .7), ("soul", .3, 1.1, .85))                      # cfg, exaggeration, temperature
FR = {"logo": "لوغو", "posts": "بوست", "بوستات": "بوست", "bio": "بيو", "video": "فيديو", "motion": "موشن", "snaker": "سنيكر", "message": "مساج", "branding": "براندينغ", "pack": "باك"}
NUM = {"2027": "الفين وسبعه وعشرين", "2026": "الفين وسته وعشرين", "31": "واحد وثلاثين", "3": "ثلاثه", "7": "سبعه", "2": "زوز"}


def norm(s):
    s = s.lower()
    for a, b in FR.items(): s = s.replace(a, b)
    for a, b in NUM.items(): s = re.sub(rf"(?<!\d){a}(?!\d)", b, s)
    s = re.sub("[أإآٱ]", "ا", re.sub("[ًٌٍَُِّْـ]", "", s)).replace("ة", "ه").replace("ى", "ي").replace("ؤ", "و").replace("ئ", "ي").replace("ڨ", "ق")
    return re.sub("[^ء-ي]", "", s)


def wrong(a, b):
    """share of the letters of a that were not heard in b"""
    d = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        p, d[0] = d[0], i
        for j, y in enumerate(b, 1): p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (x != y))
    return d[-1] / max(1, len(a))


def say(work, model, keys, takes):
    import torch
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    m = ChatterboxMultilingualTTS.from_local(model, "cpu"); sound = m.s3gen.inference
    m.s3gen.inference = lambda speech_tokens, **k: sound(speech_tokens=speech_tokens[speech_tokens < 6561].reshape(-1), **k)      # higher codes are not sound and stop the program
    for take in takes:
        _, cfg, ex, temp = MOODS[(take - 1) % 3]; m.prepare_conditionals(os.path.join(V, "reference.flac"), exaggeration=ex)
        for k in keys or SAID:
            f = f"{work}/{k}_{take}.wav"
            if os.path.exists(f): continue
            torch.manual_seed(take * 1000 + len(SAID[k]))
            w = m.generate(SAID[k], language_id="da", exaggeration=ex, cfg_weight=cfg, temperature=temp, repetition_penalty=2.0)      # "da" is the place this model uses for Tunisian
            sf.write(f, w.squeeze().numpy(), m.sr); print(f, flush=True)


def hear(work, asr):
    import librosa
    from faster_whisper import WhisperModel
    A = WhisperModel(asr, device="cpu", compute_type="int8"); os.makedirs(work + "/lines", exist_ok=True); log = work + "/lines.jsonl"
    done = {json.loads(l)["take"] for l in open(log)} if os.path.exists(log) else set()
    listen = lambda x, **k: A.transcribe(x.astype(np.float32), language="ar", beam_size=3, condition_on_previous_text=False, temperature=0, **k)[0]
    for f in sorted(glob.glob(work + "/*_[0-9]*.wav")):
        take = f.split("/")[-1][:-4]; key = take.rsplit("_", 1)[0]; scene, *ids = key.split("-")
        if take in done or key not in SAID: continue
        parts = [p.strip() for p in SAID[key].split("...")]; x, sr = sf.read(f); h = sr // 100
        e = np.sqrt(np.convolve(x ** 2, np.ones(3 * h) / (3 * h), "same"))[::h]; on = np.flatnonzero(e > .03 * e.max()); edges = [max(0, on[0] - 3), min(len(e), on[-1] + 10)]
        if len(parts) == 2:                                                          # the words that were heard say between which two words the first line ends
            W = [w for s in listen(librosa.resample(x, orig_sr=sr, target_sr=16000), word_timestamps=True) for w in s.words]
            if len(W) < 2: continue
            j = lambda a, b: norm("".join(w.word for w in W[a:b])); mid = lambda w: int(50 * (w.start + w.end))
            i = min(range(1, len(W)), key=lambda i: wrong(norm(parts[0]), j(0, i)) * len(parts[0]) + wrong(norm(parts[1]), j(i, len(W))) * len(parts[1]))
            lo = max(edges[0] + 5, mid(W[i - 1])); hi = min(edges[1] - 5, max(mid(W[i]), lo + 4))
            if hi - lo < 4: continue                                                 # words heard where there is no sound: a bad take
            c = u = v = lo + int(np.argmin(np.convolve(e[lo:hi], np.ones(5) / 5, "same")))
            while u > lo and e[u - 1] < .06 * e.max(): u -= 1
            while v < hi and e[v + 1] < .06 * e.max(): v += 1
            edges[1:1] = [min(u + 8, c), max(v - 3, c)]
        for n, a, b, text in zip(ids, edges[::2], edges[1::2], parts):
            y = x[a * h: b * h].copy(); k = int(.006 * sr); y[:k] *= np.linspace(0, 1, k); k = int(.05 * sr); y[-k:] *= np.linspace(1, 0, k)
            y = y / abs(y).max() * .9; name = f"{work}/lines/{scene}_{n}~{take}.wav"; sf.write(name, y, sr)
            z = np.concatenate([np.zeros(4000), librosa.resample(y, orig_sr=sr, target_sr=16000), np.zeros(6000)]); heard = " ".join(s.text for s in listen(z)).strip()
            p = librosa.yin(z, fmin=50, fmax=350, sr=16000, frame_length=1024); q = librosa.feature.rms(y=z, frame_length=1024, hop_length=256)[0]; m = min(len(p), len(q)); hz = float(np.median(p[:m][q[:m] > .3 * q.max()]))
            r = dict(take=take, file=name, line=f"{scene}_{int(re.match('[0-9]+', n)[0])}", sec=round(len(y) / sr, 2), hz=round(hz), bad=round(wrong(norm(text), norm(heard)), 2), text=text, heard=heard)
            open(log, "a").write(json.dumps(r, ensure_ascii=False) + "\n"); print(r["bad"], name, "|", text, "|", heard, flush=True)


def pick(work, force):
    src = open(os.path.join(HERE, "mix.py"), encoding="utf8").read(); R = collections.defaultdict(list)
    for l in open(work + "/lines.jsonl"): r = json.loads(l); R[r["line"]].append(r)
    for scene in ("beb", "achbe7", "hnach", "hanout", "dhell"):
        at = eval(re.search(r"return (\{.*?\}), m", src[src.index(f"def {scene}(s)"):])[1]); order = sorted(at)
        for i, n in enumerate(order):
            k = f"{scene}_{n}"; room = (at[order[i + 1]] if i + 1 < len(order) else 24.7) - at[n] - .12
            c = [r for r in R[k] if force.get(k, r["take"]) == r["take"]]
            if not c: print(k, "no take, the old file stays"); continue
            r = min(c, key=lambda r: r["bad"] + .25 * max(0, r["sec"] - room) + .004 * max(0, r["hz"] - 95))         # the words first, then: fits its place, deep
            semi = max(-3, min(1.5, 7.2 * math.log2(86 / r["hz"]))); slow = max(.92, min(1, r["sec"] / room * 1.02))   # all the lines near the same pitch, a little slower where there is room
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", r["file"], "-af", f"aresample=48000,rubberband=pitch={2 ** (semi / 12):.4f}:tempo={slow:.3f}:formant=preserved:pitchq=quality:transients=smooth", f"{V}/{k}.flac"], check=True)
            print(k, r["bad"], r["take"], f"{r['sec']} s in {room:.2f}, {r['hz']} Hz {semi:+.1f} |", r["heard"])


if __name__ == "__main__":
    what, work, *rest = sys.argv[1:]; os.makedirs(work, exist_ok=True)
    if what == "say":
        takes = [int(t) for t in rest[rest.index("--takes") + 1].split(",")] if "--takes" in rest else [1, 2, 3]
        say(work, rest[0], [k for k in rest[1:] if k in SAID], takes)
    elif what == "hear": hear(work, rest[0])
    else: pick(work, dict(a.split("=") for a in rest))
