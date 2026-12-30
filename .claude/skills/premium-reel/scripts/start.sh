#!/bin/bash
# usage: start.sh PROJECT_DIR     copies the page, the example and the fonts (open licences, from Google Fonts)
set -e; P=$(realpath -m "$1"); S=$(cd "$(dirname "$0")/.." && pwd); mkdir -p "$P"/{f,p,out,me,fr}
cp -n "$S"/scripts/film.html "$P/"; cp -n "$S"/assets/example/* "$P/"; [ -e "$P/sfx" ] || cp -r "$S/assets/sfx" "$P/sfx"
G=https://raw.githubusercontent.com/google/fonts/main/ofl; get(){ [ -s "$P/f/$1" ] || curl -sfL -o "$P/f/$1" "$G/$2"; }
get Tight.ttf "intertight/InterTight%5Bwght%5D.ttf"; get TightI.ttf "intertight/InterTight-Italic%5Bwght%5D.ttf"; get News.ttf "newsreader/Newsreader%5Bopsz,wght%5D.ttf"; get Serif.ttf instrumentserif/InstrumentSerif-Regular.ttf; get Cond.ttf bebasneue/BebasNeue-Regular.ttf
echo "ready: $P"
