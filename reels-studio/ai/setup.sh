#!/bin/bash
# One-time setup of the story studio: about 32 GB of open models, no account and no credits. Needs Python 3.11+ and 15 GB of memory.
#   bash reels-studio/ai/setup.sh            then:  source ~/.cache/snaker-story/venv/bin/activate
# FLUX.2 klein 4B: Apache 2.0. LTX-Video 2B 0.9.8: LTXV Open Weights License, free for any purpose below 10 million dollars of yearly revenue.
set -e
W=${STORY_WORK:-$HOME/.cache/snaker-story}; M=$W/models; mkdir -p "$M"; cd "$W"
python3 -m venv venv; . venv/bin/activate
pip install -q torch diffusers transformers accelerate safetensors sentencepiece protobuf huggingface_hub ftfy pillow numpy
export HF_HUB_DISABLE_XET=1
hf download black-forest-labs/FLUX.2-klein-4B --local-dir "$M/klein" --exclude "flux-2-klein-4b.safetensors" --exclude "*.jpg" &
hf download Lightricks/LTX-Video ltxv-2b-0.9.8-distilled.safetensors --local-dir "$M/ltx" &
hf download city96/t5-v1_1-xxl-encoder-bf16 --local-dir "$M/t5" &
wait
for f in transformer/config.json vae/config.json scheduler/scheduler_config.json; do
  mkdir -p "$M/ltx-config/$(dirname $f)"; curl -sfL "https://huggingface.co/Lightricks/LTX-Video-0.9.5/resolve/main/$f" -o "$M/ltx-config/$f"
done
echo "ready: $M"
