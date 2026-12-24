#!/usr/bin/env python3
"""Put a rendered day on the Snaker site: 720p copies + one project entry per reel (shown in the site's Reels section).

usage: python3 reels-studio/to_site.py reels-studio/days/2026-12-24.json [reel_id ...]
Only reels with a "site" block are added. Running it twice updates the entries instead of duplicating them.
"""
import datetime
import hashlib
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
day = json.loads(pathlib.Path(sys.argv[1]).read_text())
pick = set(sys.argv[2:])
out, site = ROOT / "reels-studio/out" / day["date"], ROOT / "snaker/public/work/reels"
db_file = ROOT / "snaker/data/db.json"
db = json.loads(db_file.read_text())
jobs, new = [], []
for n, it in enumerate(i for i in day["reels"] if "site" in i and (not pick or i["id"] in pick)):
    name = f'{day["date"]}_{it["id"]}'
    jobs.append(subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-i", out / f'{it["id"]}.mp4', "-vf", "scale=720:1280:flags=lanczos", "-c:v", "libx264",
                                  "-preset", "slow", "-crf", "25", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "112k", "-movflags", "+faststart", site / f"{name}.mp4"]))
    jobs.append(subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-i", out / f'{it["id"]}_cover.jpg', "-vf", "scale=720:-1", "-q:v", "4", site / f"{name}.jpg"]))
    s = it["site"]
    new.append({"id": hashlib.sha1(name.encode()).hexdigest()[:12], "title": s["title"], "category": s["category"], "year": int(day["date"][:4]), "description": s["description"],
                "tags": s["tags"], "cover": f"/work/reels/{name}.jpg", "video": f"/work/reels/{name}.mp4", "embed": "", "client": s["client"], "concept": s.get("concept", True), "gallery": [],
                "createdAt": (datetime.datetime.fromisoformat(day["date"]) + datetime.timedelta(hours=12, seconds=-n)).isoformat() + ".000Z"})
assert all(j.wait() == 0 for j in jobs), "ffmpeg failed"
ids = {p["id"] for p in new}
db["projects"] = new + [p for p in db["projects"] if p["id"] not in ids]
db_file.write_text(json.dumps(db, ensure_ascii=False, indent=2) + ("\n" if db_file.read_text().endswith("\n") else ""))
print(f"{len(new)} reels on the site: " + ", ".join(p["title"] for p in new))
