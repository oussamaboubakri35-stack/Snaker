"""Cut one long voiceover take into v00.wav ... v14.wav, one per line of VOICE, and fit each line to its slot.
The take must have a clear pause between lines: the 14 longest pauses are used as the cuts.
Usage: REEL_LANG=tn python3 split_voice.py TAKE.mp3 OUT_DIR [ASR_MODEL_DIR]
With a faster-whisper model folder it also prints what is heard in each line, to check the cuts and the words."""
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf

from timeline import VOICE

SR, HOP, FASTEST = 48000, 480, 1.30


def load(path, tempo=1.0, sr=SR):
    cmd = ["ffmpeg", "-v", "error", "-i", path, "-af", f"atempo={tempo:.4f}", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, check=True, capture_output=True).stdout, np.float32).astype(float)


def pauses(x):
    e = np.sqrt(np.convolve(x ** 2, np.ones(HOP * 2) / (HOP * 2), "same"))[::HOP]
    on = np.flatnonzero(e > .035 * np.percentile(e, 97))
    gaps = [(b - a, a + 1, b) for a, b in zip(on, on[1:]) if b - a > 6]
    return on[0], on[-1], sorted(gaps, reverse=True)


def main(take, out, asr=None):
    os.makedirs(out, exist_ok=True)
    x = load(take)
    first, last, gaps = pauses(x)
    need = len(VOICE) - 1
    print("longest pauses (s):", [round(g[0] * HOP / SR, 2) for g in gaps[:need + 4]])
    if len(gaps) < need:
        sys.exit(f"only {len(gaps)} pauses found, {need} needed")
    if len(gaps) > need and gaps[need - 1][0] < 1.15 * gaps[need][0]:
        print("WARNING: the cuts are not clear-cut, check every line")
    cuts = sorted(gaps[:need], key=lambda g: g[1])
    a = [first] + [g[2] for g in cuts]
    b = [g[1] for g in cuts] + [last + 1]
    model = None
    if asr:
        from faster_whisper import WhisperModel
        model = WhisperModel(asr, device="cpu", compute_type="int8", cpu_threads=os.cpu_count())
    timing = {}
    for i, ((start, end, text), p, q) in enumerate(zip(VOICE, a, b)):
        y = x[max(0, p * HOP - int(.03 * SR)):q * HOP + int(.06 * SR)].copy()
        path, slot = os.path.join(out, f"v{i:02d}.wav"), end - start
        raw = len(y) / SR
        sf.write(path, y, SR)
        tempo = min(FASTEST, max(1.0, raw / slot))
        if tempo > 1:
            y = load(path, tempo)
        n = int(.008 * SR)
        y[:n] *= np.linspace(0, 1, n)
        y[-n:] *= np.linspace(1, 0, n)
        y *= .1 / np.sqrt(np.mean(y ** 2))
        sf.write(path, np.clip(y, -.98, .98), SR)
        d = len(y) / SR
        timing[str(i)] = {"start": start, "end": round(start + d, 3)}
        heard = ""
        if model:
            heard = " ".join(s.text.strip() for s in model.transcribe(load(path, sr=16000).astype(np.float32), language="ar" if os.environ.get("REEL_LANG") == "tn" else "en", beam_size=3)[0])
        print(f"{i:2d} slot {slot:.2f}  raw {raw:.2f}  tempo {tempo:.2f}  {'OK  ' if d <= slot + .02 else 'OVER'}  {text}  | {heard}", flush=True)
    json.dump(timing, open(os.path.join(out, "timing.json"), "w"), indent=1)


main(*sys.argv[1:])
