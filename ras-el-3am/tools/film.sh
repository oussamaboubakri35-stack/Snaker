#!/bin/bash
# Whole videos, one after the other: film.sh hnach:1_el_7nach:50:8 beb:5_el_beb:50:8 ...   (scene:id:size in %:samples)
cd "$(dirname "$0")/.." || exit 1
for q in "$@"; do
  IFS=: read -r scene id pct spp <<< "$q"
  tools/plates.sh "$scene" "$pct" "$spp" && node tools/render.mjs films.json --only "$id" 2>&1 | tail -2
  date +"$id done %T"
done
