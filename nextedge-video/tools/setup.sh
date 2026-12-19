#!/usr/bin/env bash
# Install everything the NEXT EDGE reel pipeline needs (Linux / macOS).
set -euo pipefail
cd "$(dirname "$0")/.."

python3 -m pip install -r requirements.txt

if ! command -v ffmpeg >/dev/null; then
  if command -v apt-get >/dev/null; then sudo apt-get install -y ffmpeg
  elif command -v brew >/dev/null; then brew install ffmpeg
  else echo "Install ffmpeg from https://ffmpeg.org/download.html"; exit 1; fi
fi

# Inter font (used for all type in the reel)
if ! fc-list 2>/dev/null | grep -qi "InterDisplay"; then
  echo "Install the Inter font family: https://rsms.me/inter/ (or Google Fonts)."
  echo "Then run with NE_FONT_DIR=/path/to/inter/otf python3 tools/render_video.py build"
fi
echo "Ready. Render with: python3 tools/render_video.py build"
