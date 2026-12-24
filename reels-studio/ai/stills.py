"""Draw a story's key pictures with FLUX.2 klein 4B (Apache 2.0) on the CPU, about 2 minutes each.

usage: python ai/stills.py story/<name> shot[:seed] ...      prompts live in story/<name>/shots.json, pictures go to $STORY_WORK/<name>/img
"""
import gc, json, os, sys, time, torch
from PIL import Image
from diffusers import Flux2KleinPipeline
torch.set_num_threads(4); torch.set_grad_enabled(False)
NAME = os.path.basename(sys.argv[1].rstrip('/')); WORK = os.environ.get('STORY_WORK', os.path.expanduser('~/.cache/snaker-story'))
K = os.environ.get('KLEIN', f'{WORK}/models/klein'); D = f'{WORK}/{NAME}'
cfg = json.load(open(f'{sys.argv[1]}/shots.json')); os.makedirs(f'{D}/img', exist_ok=True); os.makedirs(f'{D}/emb', exist_ok=True)
jobs = [(a.split(':')[0], int(a.split(':')[1]) if ':' in a else 7) for a in sys.argv[2:]]
import hashlib
def text(n):
    s = cfg['shots'][n]; t = s['p']
    for k, v in cfg['who'].items(): t = t.replace('{' + k + '}', v)
    return t + ' ' + cfg['style']
key = lambda t: f'{D}/emb/{hashlib.md5(t.encode()).hexdigest()}.pt'
need = [text(n) for n, _ in jobs if not os.path.exists(key(text(n)))]
if need:
    t0 = time.time()
    p = Flux2KleinPipeline.from_pretrained(K, transformer=None, vae=None, torch_dtype=torch.bfloat16)
    for t in dict.fromkeys(need): torch.save(p.encode_prompt(prompt=t)[0].clone(), key(t))
    del p; gc.collect(); print('text', round(time.time() - t0), 's', flush=True)
p = Flux2KleinPipeline.from_pretrained(K, text_encoder=None, tokenizer=None, torch_dtype=torch.bfloat16)
p.set_progress_bar_config(disable=True)
p.vae.to(dtype=torch.bfloat16, memory_format=torch.channels_last)
T=[0]
def cb(pp,i,t,k):
    print(f'  step {i} {time.time()-T[0]:.0f}s', flush=True); return {}
for n, seed in jobs:
    s = cfg['shots'][n]; t0 = time.time()
    T[0] = t0; refs = []
    for r in s.get('ref', []):
        im = Image.open(r if r.startswith('/') else f'{D}/img/{r}.png').convert('RGB'); im.thumbnail((448, 608)); refs.append(im)
    w, h = s.get('size', [608, 1072])
    out = p(prompt_embeds=torch.load(key(text(n))), image=refs or None, width=w, height=h, num_inference_steps=4,
            guidance_scale=1.0, callback_on_step_end=cb, generator=torch.Generator().manual_seed(seed)).images[0]
    out.save(f'{D}/img/{n}.png'); out.save(f'{D}/img/{n}_{seed}.png'); print(n, seed, round(time.time() - t0), 's', flush=True)
