#!/usr/bin/env python3
"""Reel, step 3: vapour, dust and light that really move, with LTX-Video 2B 0.9.8 distilled on the processor (4 to 7 minutes per picture, no credits).

usage: MODELS=DIR move.py WORK_DIR jobs_reel.json words              reads the prompts once (T5, 9.5 GB, can be deleted after)
       MODELS=DIR move.py WORK_DIR jobs_reel.json NAME[:SEED] ...     writes WORK_DIR/move/NAME/000.png ... (24 images a second)
DIR holds t5 (city96/t5-v1_1-xxl-encoder-bf16), ltx (ltxv-2b-0.9.8-distilled.safetensors), ltx-config (from Lightricks/LTX-Video-0.9.5).
Only what changes from the first image is used by reel.py, on top of the sharp photo: so letters and products never melt.
"""
import gc
import glob
import json
import os
import sys
import time

import torch

torch.set_num_threads(4); torch.set_grad_enabled(False)
work, J, M, dt = sys.argv[1], json.load(open(sys.argv[2]))["move"], os.environ["MODELS"], torch.bfloat16; os.makedirs(work + "/move", exist_ok=True); key = lambda n: f"{work}/move/{n}.pt"
if sys.argv[3] == "words":
    from transformers import T5EncoderModel, T5TokenizerFast
    tok, te = T5TokenizerFast.from_pretrained(M + "/t5"), T5EncoderModel.from_pretrained(M + "/t5", dtype=dt)
    for n, s in J.items():
        if n != "size": i = tok(s["p"], padding="max_length", max_length=256, truncation=True, return_tensors="pt"); torch.save((te(i.input_ids, attention_mask=i.attention_mask)[0].clone(), i.attention_mask), key(n)); print(n, "words", flush=True)
    sys.exit()
from diffusers import AutoencoderKLLTXVideo, FlowMatchEulerDiscreteScheduler, LTXConditionPipeline, LTXVideoTransformer3DModel
from diffusers.pipelines.ltx.pipeline_ltx_condition import LTXVideoCondition
from PIL import Image
CK, CFG = glob.glob(M + "/ltx/*.safetensors")[0], M + "/ltx-config"; W, H = J["size"]
p = LTXConditionPipeline(scheduler=FlowMatchEulerDiscreteScheduler.from_pretrained(CFG, subfolder="scheduler"), vae=AutoencoderKLLTXVideo.from_single_file(CK, config=CFG, subfolder="vae", torch_dtype=dt), text_encoder=None, tokenizer=None, transformer=LTXVideoTransformer3DModel.from_single_file(CK, config=CFG, subfolder="transformer", torch_dtype=dt)); p.set_progress_bar_config(disable=True)
for a in sys.argv[3:]:
    n, seed = (a.split(":") + ["3"])[:2]; t0 = time.time(); e, m = torch.load(key(n)); im = Image.open(f"{work}/tall/{n}{J[n].get('from', '')}.png").convert("RGB").resize((W, H), Image.LANCZOS)
    f = p(conditions=[LTXVideoCondition(image=im, frame_index=0)], prompt_embeds=e, prompt_attention_mask=m, width=W, height=H, num_frames=J[n].get("frames", 65), frame_rate=24, timesteps=[1000, 993.7, 987.5, 981.2, 975, 909.4, 725, 421.9], guidance_scale=1.0, decode_timestep=.05, decode_noise_scale=.025, image_cond_noise_scale=0.0, generator=torch.Generator().manual_seed(int(seed)), callback_on_step_end=lambda *a: (print(".", end="", flush=True), {})[1]).frames[0]
    os.makedirs(f"{work}/move/{n}", exist_ok=True); [os.remove(q) for q in glob.glob(f"{work}/move/{n}/*.png")]; [q.save(f"{work}/move/{n}/{i:03d}.png") for i, q in enumerate(f)]; gc.collect(); print(n, seed, len(f), round(time.time() - t0), "s", flush=True)
