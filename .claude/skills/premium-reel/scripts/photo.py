#!/usr/bin/env python3
"""Photo set: a photo that looks real around the product, with FLUX.2 klein 4B (Apache 2.0, runs on the processor, no credits).

usage: KLEIN=MODEL_DIR photo.py jobs.json NAME[:SEED] ...
jobs.json = {"size": [w, h], "NAME": {"p": prompt, "ref": [pictures], "size": [w, h], "steps": 4, "from": picture, "strength": .6}}
Without "from": a new picture. With "from": the picture is kept and made again with more detail (strength: how much may change, 0 to 1).
Writes out/NAME_SEED.png beside jobs.json. The words of each prompt are read once and kept in emb/.
"""
import gc
import hashlib
import json
import os
import sys
import time

import numpy as np
import torch
from diffusers import Flux2KleinPipeline
from diffusers.pipelines.flux2.pipeline_flux2_klein import compute_empirical_mu
from PIL import Image

torch.set_num_threads(4); torch.set_grad_enabled(False)
J, W, K = json.load(open(sys.argv[1])), os.path.dirname(os.path.abspath(sys.argv[1])), os.environ["KLEIN"]; os.makedirs(W + "/emb", exist_ok=True); os.makedirs(W + "/out", exist_ok=True)
key = lambda t: f"{W}/emb/{hashlib.md5(t.encode()).hexdigest()}.pt"; pic = lambda f, *s: (lambda i: i.resize(s, Image.LANCZOS) if s else i)(Image.open(f if os.path.isabs(f) else f"{W}/{f}").convert("RGB"))
jobs = [(a.split(":")[0], int(a.split(":")[1]) if ":" in a else 7) for a in sys.argv[2:]]; need = [J[n]["p"] for n, _ in jobs if not os.path.exists(key(J[n]["p"]))]
if need:
    p = Flux2KleinPipeline.from_pretrained(K, transformer=None, vae=None, torch_dtype=torch.bfloat16)
    for t in dict.fromkeys(need):
        torch.save(p.encode_prompt(prompt=t)[0].clone(), key(t))
    del p; gc.collect(); print("prompts read", flush=True)
p = Flux2KleinPipeline.from_pretrained(K, text_encoder=None, tokenizer=None, torch_dtype=torch.bfloat16); p.set_progress_bar_config(disable=True); p.vae.to(dtype=torch.bfloat16, memory_format=torch.channels_last)
for n, seed in jobs:
    s, t0, G = J[n], time.time(), torch.Generator().manual_seed(seed); w, h = s.get("size", J["size"]); refs = [pic(r, *((w, h) if i == 0 else ())) for i, r in enumerate(s.get("ref", []))]; steps, more = s.get("steps", 4), {}
    if "from" in s:                                                         # start from the picture itself plus a part of noise
        a, mu = s["strength"], compute_empirical_mu(image_seq_len=w * h // 256, num_steps=4); un = 1 / (1 + np.exp(mu) * (1 / a - 1)); sig = np.linspace(un, un / steps, steps); p.scheduler.set_timesteps(sigmas=list(sig), mu=mu); a = float(p.scheduler.sigmas[0])
        x = p._encode_vae_image(image=p.image_processor.preprocess(pic(s["from"], w, h), height=h, width=w).to(torch.bfloat16), generator=G); more = {"sigmas": list(sig), "latents": (1 - a) * x.float() + a * torch.randn(x.shape, generator=G)}
    im = p(prompt_embeds=torch.load(key(s["p"])), image=refs or None, width=w, height=h, num_inference_steps=steps, guidance_scale=1.0, generator=G, callback_on_step_end=lambda pp, i, t, k: (print(f"  {n} step {i} {time.time() - t0:.0f}s", flush=True), {})[1], **more).images[0]
    im.save(f"{W}/out/{n}_{seed}.png"); print(n, seed, im.size, round(time.time() - t0), "s", flush=True)
