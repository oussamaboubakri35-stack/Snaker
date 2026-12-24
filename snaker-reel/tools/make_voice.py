"""AI voiceover with Kokoro-82M (Apache-2.0), run locally. One wav per line of VOICE in timeline.py.
Each line is read at a natural pace and only sped up when it would overrun its slot.
Usage: python3 make_voice.py MODEL_DIR OUT_DIR [VOICE_NAME]
MODEL_DIR holds model.onnx and <voice>.bin from huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX"""
import json
import os
import sys

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

from timeline import VOICE

BASE, FASTEST = 1.0, 1.45


def trim(x, sr, floor=.012, pad=.02):
    loud = np.flatnonzero(np.abs(x) > floor * np.abs(x).max())
    a, b = max(0, loud[0] - int(pad * sr)), min(len(x), loud[-1] + int(pad * 2 * sr))
    y = x[a:b].copy()
    n = int(.008 * sr)
    y[:n] *= np.linspace(0, 1, n)
    y[-n:] *= np.linspace(1, 0, n)
    return y


def main(models, out, name="am_puck"):
    os.makedirs(out, exist_ok=True)
    pack = os.path.join(out, "voices.npz")
    raw = np.fromfile(os.path.join(models, name + ".bin"), np.float32).reshape(-1, 1, 256)
    np.savez(pack, **{name: raw})
    tts = Kokoro(os.path.join(models, "model.onnx"), pack)
    timing = {}
    for i, (start, end, text) in enumerate(VOICE):
        speed, slot = BASE, end - start
        for _ in range(5):
            x, sr = tts.create(text, voice=name, speed=speed, lang="en-us")
            x = trim(np.asarray(x, float).squeeze(), sr)
            d = len(x) / sr
            if d <= slot or speed >= FASTEST:
                break
            speed = min(FASTEST, speed * max(1.03, d / slot * 1.01))
        x *= .1 / max(1e-6, np.sqrt(np.mean(x ** 2)))          # same loudness for every line
        sf.write(os.path.join(out, f"v{i:02d}.wav"), np.clip(x, -.98, .98), sr)
        timing[str(i)] = {"start": start, "end": round(start + d, 3)}
        print(f"{i:2d} slot {slot:.2f}s  line {d:.2f}s  speed {speed:.2f}  {'OK' if d <= slot else 'OVER'}  {text}", flush=True)
    json.dump(timing, open(os.path.join(out, "timing.json"), "w"), indent=1)


main(*sys.argv[1:])
