#!/bin/bash
# The 750 frames of a video (30 a second): plates.sh NAME [SIZE %] [SAMPLES]. Blender renders every second frame, smooth.py works out
# the ones in between, and Blender renders those that are not clean. Four workers; frames that exist are kept, so it can be stopped and restarted.
cd "$(dirname "$0")/.." || exit 1
d="out/plates/$1"; mkdir -p "$d"
run() { THREADS=1 python3 "tools/$1_scene.py" "$d" "$2" "$3" "${@:5}" > "$d.$4.log" 2>&1; }
for k in 0 1 2 3; do run "$1" "${2:-50}" "${3:-8}" $k $((k * 2)) 750 8 & done; wait
python3 tools/smooth.py "$d" 749 "$d.todo.txt"
for k in 0 1 2 3; do run "$1" "${2:-50}" "${3:-8}" $k "@$d.todo.txt:$k:4" & done; wait
echo "$1: $(ls "$d" | wc -l) frames"
