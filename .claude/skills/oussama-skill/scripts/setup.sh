#!/bin/bash
# usage: setup.sh      once per machine: Python tools, ffmpeg and the 3D library (about 300 MB). Node with Playwright and Chromium must already be there.
set -e; V=${REEL_HOME:-$HOME/.cache/oussama-skill}; mkdir -p "$V/lib/three"; [ -x "$V/venv/bin/python" ] || python3 -m venv "$V/venv"
"$V/venv/bin/pip" -q install numpy scipy pillow fonttools
command -v ffmpeg >/dev/null || { apt-get update -q; apt-get install -y -q ffmpeg; }
[ -s "$V/lib/three/build/three.module.js" ] || curl -sfL https://registry.npmjs.org/three/-/three-0.180.0.tgz | tar xz -C "$V/lib/three" --strip 1
node -e "require('playwright')" || echo "Playwright is missing: npm i -g playwright && npx playwright install chromium"
echo "PY=$V/venv/bin/python"
