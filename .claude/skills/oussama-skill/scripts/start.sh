#!/bin/bash
# usage: start.sh PROJECT_DIR      copies the film page, the example project file, the sounds and the fonts (open licences, from Google Fonts)
set -e; P=$(realpath -m "$1"); S=$(cd "$(dirname "$0")/.." && pwd); V=${REEL_HOME:-$HOME/.cache/oussama-skill}; mkdir -p "$P/a/f" "$P/a/p"
for f in film.html film.js kit.js; do cp -n "$S/scripts/$f" "$P/" || true; done; cp -n "$S/assets/example/film.json" "$P/" || true; [ -e "$P/sfx" ] || cp -r "$S/assets/sfx" "$P/sfx"; ln -sfn "$V/lib" "$P/lib"
G=https://raw.githubusercontent.com/google/fonts/main/ofl; get(){ [ -s "$P/a/f/$1" ] || curl -sfL -o "$P/a/f/$1" "$G/$2"; }
get Climate.ttf "climatecrisis/ClimateCrisis%5BYEAR%5D.ttf"; get Gasoek.ttf gasoekone/GasoekOne-Regular.ttf; get Unb.ttf "unbounded/Unbounded%5Bwght%5D.ttf"
echo "ready: $P"
