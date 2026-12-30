#!/bin/bash
# usage: setup.sh PROJECT_DIR     tools, fonts and the picture model (about 16 GB, only once), then an empty project
set -e; P=$(realpath -m "$1"); S=$(cd "$(dirname "$0")/.." && pwd); V=${REEL_HOME:-$HOME/.cache/product-reel}; mkdir -p "$V" "$P"/{f,p,L,out,me,sfx}
[ -x "$V/venv/bin/python" ] || python3 -m venv "$V/venv"
"$V/venv/bin/pip" -q install torch --index-url https://download.pytorch.org/whl/cpu || "$V/venv/bin/pip" -q install torch
"$V/venv/bin/pip" -q install numpy scipy pillow mido soundfile "rembg[cpu]" transformers diffusers accelerate huggingface_hub
command -v ffmpeg fluidsynth >/dev/null && [ -f /usr/share/sounds/sf2/FluidR3_GM.sf2 ] || { apt-get update -q; apt-get install -y -q ffmpeg fluidsynth fluid-soundfont-gm; }
[ -f "$V/klein/model_index.json" ] || "$V/venv/bin/hf" download black-forest-labs/FLUX.2-klein-4B --exclude "flux-2-klein-4b.safetensors" "*.jpg" --local-dir "$V/klein"
G=https://raw.githubusercontent.com/google/fonts/main/ofl; get(){ [ -s "$P/f/$1" ] || curl -sfL -o "$P/f/$1" "$G/$2"; }
get BigS.ttf "bigshouldersdisplay/BigShouldersDisplay%5Bwght%5D.ttf"; get Anton.ttf anton/Anton-Regular.ttf; get Montserrat.ttf "montserrat/Montserrat%5Bwght%5D.ttf"; get mono.ttf ibmplexmono/IBMPlexMono-Regular.ttf; get Kaushan.ttf kaushanscript/KaushanScript-Regular.ttf; get Lob.ttf lobster/Lobster-Regular.ttf; get Titan.ttf titanone/TitanOne-Regular.ttf; get Brush.ttf protestrevolution/ProtestRevolution-Regular.ttf; get SerifI.ttf instrumentserif/InstrumentSerif-Italic.ttf; get Inter.ttf "inter/Inter%5Bopsz,wght%5D.ttf"
cp -n "$S"/assets/sfx/*.flac "$P/sfx/"; cp -n "$S"/assets/example/* "$P/"; cp -n "$S"/scripts/{film.html,subs.html} "$P/"
echo "ready: $P   python: $V/venv/bin/python   KLEIN=$V/klein"
