"""The deep calm voice of the videos: VoxCPM2 (Apache-2.0), run on this machine. One FLAC per line of sound/voice/lines.txt.

usage: voice.py MODEL_DIR [SCENE ...] [--seed N]      MODEL_DIR = the files of huggingface.co/openbmb/VoxCPM2
Lines that exist are kept: delete a file to say it again. Needs: pip install voxcpm (with the MKL version of PyTorch, 10 times faster on a processor).
The voice was invented from words, nobody was cloned: "A deep, low-pitched, calm Tunisian man in his fifties, slow and warm, close to the microphone,
cinematic narrator". That first recording is sound/voice/reference.flac: every line follows it, so the voice stays the same.
"""
import os
import sys

import numpy as np
import soundfile as sf
import torch
from voxcpm import VoxCPM

V = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sound", "voice")
SAID = "يتعدّاو كل يوم، وما يراوش. حد ما يعرف إلّي إنت هوني. توّا الضوء يشعل، والناس الكل توقف."


def trim(x, sr):
    e = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, "same"))
    k = np.flatnonzero(e > .02 * e.max())
    y = x[max(0, k[0] - int(.03 * sr)): k[-1] + int(.12 * sr)].copy()
    a, b = int(.01 * sr), int(.08 * sr)
    y[:a] *= np.linspace(0, 1, a); y[-b:] *= np.linspace(1, 0, b)
    return y * .9 / abs(y).max()


args = sys.argv[1:]
seed = int(args.pop(args.index("--seed") + 1)) if "--seed" in args else 1
model, scenes = args[0], [a for a in args[1:] if a != "--seed"]
torch.set_num_threads(os.cpu_count())
tts = VoxCPM.from_pretrained(model, load_denoiser=False, optimize=False)
ref = os.path.join(V, "reference.flac")
for row in open(os.path.join(V, "lines.txt"), encoding="utf-8"):
    scene, n, text = row.strip().split("|")
    out = os.path.join(V, f"{scene}_{n}.flac")
    if os.path.exists(out) or (scenes and scene not in scenes):
        continue
    torch.manual_seed(seed * 100 + int(n))
    x = tts.generate(text=text, prompt_wav_path=ref, prompt_text=SAID, reference_wav_path=ref, cfg_value=2.0, inference_timesteps=10)
    sr = tts.tts_model.sample_rate
    y = trim(np.asarray(x, float), sr)
    sf.write(out, y, sr, subtype="PCM_16")
    print(scene, n, round(len(y) / sr, 2), "s", flush=True)
