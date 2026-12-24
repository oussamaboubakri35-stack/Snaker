#!/usr/bin/env python3
"""Turn the story's short clips into 1080x1920 frames at 30 fps, stretched to the length of each shot.

usage: prep.py days/<date>.json <item id> [shot ...]     reads story/<name>/<shot>.mp4, writes story/<name>/frames/<shot>/000.jpg ...

A shot may name the good parts of its clip in seconds: "take": [[0, 0.75], [1.4, 2.0]]. Two parts make a jump cut. Fast moves and
the last frames of a clip can melt, so look at them before you choose.
"""
import json, pathlib, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = pathlib.Path(__file__).resolve().parent.parent
day = json.load(open(sys.argv[1]))
item = next(r for r in day["reels"] if r["id"] == sys.argv[2])


def one(s):
    out = HERE / s["clip"]
    src = out.parent.parent / f"{out.name}.mp4"
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src]))
    take = s.get("take", [[0, dur]])
    good = sum(b - a for a, b in take)
    slow = max(1.0, (s["n"] / 30 + .05) / good)                      # never play faster than filmed
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    k, done = 0, 0.0
    for a, b in take:                                                # each part on its own, so a cut stays a cut
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-threads", "2", "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", src, "-vf",
                            f"setpts={slow:.4f}*(PTS-STARTPTS),minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,"
                            "scale=1080:1920:flags=lanczos,cas=0.45", "-q:v", "2", f"{tmp}/%03d.jpg"], check=True)
            for f in sorted(pathlib.Path(tmp).glob("*.jpg")):
                if k < s["n"]:
                    shutil.move(f, out / f"{k:03d}.jpg")
                    k += 1
        done += (b - a) * slow * 30
        while k < min(s["n"], round(done)):                          # the interpolation drops a few frames per part: hold the last one, so cuts stay on time
            shutil.copy(out / f"{k - 1:03d}.jpg", out / f"{k:03d}.jpg")
            k += 1
    for i in range(k, s["n"]):                                       # hold the last frame if the clip ends a little early
        shutil.copy(out / f"{k - 1:03d}.jpg", out / f"{i:03d}.jpg")
    return f"{out.name}: {good:.2f} s x{slow:.2f}, {k} frames of {s['n']}"


want = sys.argv[3:]
with ThreadPoolExecutor(2) as ex:
    for r in ex.map(one, [s for s in item["shots"] if not want or s["clip"].split("/")[-1] in want]):
        print(r)
