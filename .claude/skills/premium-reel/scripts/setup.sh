#!/bin/bash
# usage: setup.sh [--model]     Python tools and sound tools, once; --model also downloads the picture model (about 8 GB or more), only needed to invent pictures
set -e; V=${REEL_HOME:-$HOME/.cache/product-reel}; mkdir -p "$V"; [ -x "$V/venv/bin/python" ] || python3 -m venv "$V/venv"
"$V/venv/bin/pip" -q install torch --index-url https://download.pytorch.org/whl/cpu || "$V/venv/bin/pip" -q install torch
"$V/venv/bin/pip" -q install numpy scipy pillow mido soundfile "rembg[cpu]" transformers diffusers accelerate huggingface_hub
command -v ffmpeg fluidsynth >/dev/null && [ -f /usr/share/sounds/sf2/FluidR3_GM.sf2 ] || { apt-get update -q; apt-get install -y -q ffmpeg fluidsynth fluid-soundfont-gm; }
[ "$1" != --model ] || [ -f "$V/klein/model_index.json" ] || "$V/venv/bin/hf" download black-forest-labs/FLUX.2-klein-4B --exclude "flux-2-klein-4b.safetensors" "*.jpg" --local-dir "$V/klein"
echo "PY=$V/venv/bin/python   KLEIN=$V/klein"
