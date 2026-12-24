#!/usr/bin/env bash
# Install what the Snaker reel needs (Linux / macOS), including the free voice model (about 330 MB).
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -m pip install -r requirements.txt
command -v ffmpeg >/dev/null || { echo "Install ffmpeg first: https://ffmpeg.org/download.html"; exit 1; }
mkdir -p build/voice_model
B=https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX/resolve/main
[ -s build/voice_model/model.onnx ] || curl -fL -o build/voice_model/model.onnx "$B/onnx/model.onnx"
[ -s build/voice_model/am_puck.bin ] || curl -fL -o build/voice_model/am_puck.bin "$B/voices/am_puck.bin"
echo "Ready. Next: tools/make_reel.sh"
