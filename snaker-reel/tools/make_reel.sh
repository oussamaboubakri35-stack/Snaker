#!/usr/bin/env bash
# Build the whole reel. Frames that already exist are kept, so it can be stopped and restarted.
# After changing the scene, delete build/frames (or the frames that changed) first.
set -euo pipefail
cd "$(dirname "$0")/.."
B=build
mkdir -p $B/frames
python3 tools/make_textures.py
python3 tools/snake.py $B/snake.pc2
python3 tools/build_scene.py $B/scene.blend $B/snake.pc2
python3 tools/render_frames.py $B/scene.blend $B/frames 70 6 0-729
python3 tools/make_voice.py $B/voice_model $B/voice am_puck
python3 tools/make_sound.py $B/sound.wav $B/voice
python3 tools/compose.py $B/frames $B/sound.wav $B/snaker_reel.mp4 $B/voice/timing.json
