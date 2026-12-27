#!/bin/bash
# Render the Blender frames of a video: plates.sh NAME [PCT] [SAMPLES]. Four workers, frames that exist are kept.
cd "$(dirname "$0")/.." || exit 1
mkdir -p "out/plates/$1"
for k in 0 1 2 3; do THREADS=1 python3 "tools/$1_scene.py" "out/plates/$1" "${2:-50}" "${3:-8}" $k 600 4 > "out/plates/$1.$k.log" 2>&1 & done
wait
echo "$1: $(ls out/plates/$1 | wc -l) frames"
