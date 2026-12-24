"""Bring the stills to life with LTX-Video 2B 0.9.8 distilled, on the CPU, 4 to 7 minutes per shot.

usage: python ai/motion.py story/<name> shot[:seed[:frames]] ...      frames = 8k+1 at 24 per second (65 = 2.7 s)
The clips land in story/<name>/<shot>.mp4. Then run story/prep.py and render.mjs.
"""
import gc, hashlib, json, os, subprocess, sys, time, torch
from PIL import Image
from transformers import T5EncoderModel, T5TokenizerFast
from diffusers import AutoencoderKLLTXVideo, FlowMatchEulerDiscreteScheduler, LTXConditionPipeline, LTXVideoTransformer3DModel
from diffusers.pipelines.ltx.pipeline_ltx_condition import LTXVideoCondition
torch.set_num_threads(4); torch.set_grad_enabled(False)
NAME = os.path.basename(sys.argv[1].rstrip('/')); WORK = os.environ.get('STORY_WORK', os.path.expanduser('~/.cache/snaker-story')); M = os.environ.get('STORY_MODELS', f'{WORK}/models')
D = f'{WORK}/{NAME}'; CK = f'{M}/ltx/ltxv-2b-0.9.8-distilled.safetensors'; CFG = f'{M}/ltx-config'; T5 = f'{M}/t5'; dt = torch.bfloat16
cfg = json.load(open(f'{sys.argv[1]}/shots.json')); W, H = cfg.get('video', [576, 1024]); os.makedirs(f'{D}/vid', exist_ok=True); os.makedirs(f'{D}/emb', exist_ok=True)
jobs = []
for a in sys.argv[2:]:
    q = a.split(':'); jobs.append((q[0], int(q[1]) if len(q) > 1 and q[1] else 3, int(q[2]) if len(q) > 2 else cfg['shots'][q[0]].get('frames', 65)))
text = lambda n: cfg['shots'][n]['m'] + ' ' + cfg['mstyle']
key = lambda t: f'{D}/emb/v{hashlib.md5(t.encode()).hexdigest()}.pt'
tok = T5TokenizerFast.from_pretrained(T5)
need = [t for t in dict.fromkeys(text(n) for n, *_ in jobs) if not os.path.exists(key(t))]
if need:
    t0 = time.time(); te = T5EncoderModel.from_pretrained(T5, dtype=dt)
    for t in need:
        i = tok(t, padding='max_length', max_length=256, truncation=True, return_tensors='pt')
        torch.save((te(i.input_ids, attention_mask=i.attention_mask)[0].clone(), i.attention_mask), key(t))
    del te; gc.collect(); print('text', round(time.time() - t0), 's', flush=True)
tr = LTXVideoTransformer3DModel.from_single_file(CK, config=CFG, subfolder='transformer', torch_dtype=dt)
vae = AutoencoderKLLTXVideo.from_single_file(CK, config=CFG, subfolder='vae', torch_dtype=dt)
sch = FlowMatchEulerDiscreteScheduler.from_pretrained(CFG, subfolder='scheduler')
p = LTXConditionPipeline(scheduler=sch, vae=vae, text_encoder=None, tokenizer=None, transformer=tr); p.set_progress_bar_config(disable=True)
STEPS = [1000, 993.7, 987.5, 981.2, 975, 909.4, 725, 421.9]
for n, seed, nf in jobs:
    t0 = time.time(); e, m = torch.load(key(text(n)))
    im = Image.open(f'{D}/img/{n}.png').convert('RGB'); s = max(W / im.width, H / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 2; im = im.crop((x, y, x + W, y + H))
    conds = [LTXVideoCondition(image=im, frame_index=0)]
    if cfg['shots'][n].get('end'):
        z = Image.open(f"{D}/img/{cfg['shots'][n]['end']}.png").convert('RGB').resize((W, round(W * 1360 / 768)), Image.LANCZOS); y = (z.height - H) // 2
        conds.append(LTXVideoCondition(image=z.crop((0, y, W, y + H)), frame_index=nf - 1))
    f = p(conditions=conds, prompt_embeds=e, prompt_attention_mask=m, width=W, height=H, num_frames=nf, frame_rate=24, timesteps=STEPS, guidance_scale=1.0,
          decode_timestep=0.05, decode_noise_scale=0.025, image_cond_noise_scale=0.0, generator=torch.Generator().manual_seed(seed),
          callback_on_step_end=lambda *a: (print('.', end='', flush=True), {})[1]).frames[0]
    d = f'{D}/vid/{n}_{seed}'; os.makedirs(d, exist_ok=True)
    for i, q in enumerate(f): q.save(f'{d}/{i:03d}.png')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '24', '-i', f'{d}/%03d.png', '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', f'{sys.argv[1]}/{n}.mp4'])
    print(n, seed, nf, round(time.time() - t0), 's', flush=True)
