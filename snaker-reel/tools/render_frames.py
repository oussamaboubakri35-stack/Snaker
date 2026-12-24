"""Render frames. Usage: render_frames.py SCENE.blend OUTDIR PERCENT SAMPLES frame,frame,... | start-end[/step]
Skips frames that already exist, so a stopped render can simply be started again."""
import os
import sys
import time

import bpy

blend, out, pct, smp, spec = sys.argv[1:6]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend))
s = bpy.context.scene
s.render.resolution_percentage = int(pct)
s.cycles.samples = int(smp)
if len(sys.argv) > 6:
    s.render.threads_mode, s.render.threads = "FIXED", int(sys.argv[6])
if "-" in spec:
    a, _, b = spec.partition("-")
    b, _, st = b.partition("/")
    frames = range(int(a), int(b) + 1, int(st or 1))
else:
    frames = [int(x) for x in spec.split(",")]
for f in frames:
    p = os.path.join(os.path.abspath(out), f"f_{f:04d}.jpg")
    if os.path.exists(p):
        continue
    t = time.time()
    s.frame_set(f)
    s.render.filepath = p[:-4] + ".part.jpg"
    bpy.ops.render.render(write_still=True)
    os.replace(p[:-4] + ".part.jpg", p)
    print("FRAME", f, round(time.time() - t, 2), flush=True)
