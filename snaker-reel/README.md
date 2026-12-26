# Snaker reel: "I don't want my brand looking cheap"

A 30-second vertical 3D reel (1080×1920, 24 fps) for Snaker. The green snake climbs a Tunisian shopfront tower and
acts out one branding tip per floor, then becomes the S of "SNAKE".

- Video: [`build/snaker_reel.mp4`](build/snaker_reel.mp4)
- Storyboard: [`storyboard.jpg`](storyboard.jpg)
- What the reference reel does, its tools, skills and sound: [`ANALYSIS.md`](ANALYSIS.md)
- The checklist promised at the end: [`build/snaker_checklist.pdf`](build/snaker_checklist.pdf), text in [`CHECKLIST.md`](CHECKLIST.md)

The logo is the S icon from [`../snaker/public/favicon.svg`](../snaker/public/favicon.svg). It is read from that file, so
the shape in 3D is the real one.

## Files

| Path | What it does |
|---|---|
| `tools/timeline.py` | Every time in the reel, in seconds, and the voiceover text |
| `tools/snake.py` | The snake character and its movement |
| `tools/make_textures.py` | Snake skin, tiles, and the logo outline |
| `tools/build_scene.py` | The set, props, light and camera, as a Blender file |
| `tools/render_frames.py` | Renders the frames, and skips those already done |
| `tools/make_voice.py` | The AI voice (Kokoro-82M, Apache-2.0), run locally |
| `tools/split_voice.py` | Cuts one long voice recording into lines and fits them to the video |
| `tools/make_sound.py` | Sound effects, and the mix with the voice |
| `tools/compose.py` | Captions, color and the final MP4 |
| `tools/make_checklist.py` | The checklist page, to print to PDF |

## Build it

```bash
tools/setup.sh
tools/make_reel.sh
```

The 3D render takes most of the time: about 4 to 6 seconds per frame on 4 CPU cores, for 730 frames.

## Change something

- **Voiceover text or timing:** `VOICE` in `tools/timeline.py`. Captions are in `BLOCKS` in `tools/compose.py`; change both.
- **Another voice:** download another `<voice>.bin` from the same model page and pass its name to `make_voice.py`.
- **Your own voice:** record `v00.wav` to `v14.wav`, one per line of `VOICE`, and pass that folder to `make_sound.py`.
- **Colors of the set and props:** the `mat(...)` lines at the top of `tools/build_scene.py`.

## Tunisian version

`REEL_LANG=tn` switches the voiceover script and the captions to Tunisian Derja. The 3D frames stay the same.

```bash
export REEL_LANG=tn
python3 tools/split_voice.py TAKE.mp3 build/voice_tn      # one recording of all 15 lines, with a pause between lines
python3 tools/make_sound.py build/sound_tn.wav build/voice_tn
python3 tools/compose.py build/frames build/sound_tn.wav build/snaker_reel_tn.mp4 build/voice_tn/timing.json
```

If the voice service gives the time of each word, pass it as `WORDS.json` (see the top of `split_voice.py`) and the captions
follow the voice word by word.

The Tunisian video is not in this repo: its voice (Adel, ElevenLabs) was made on the free plan, which does not allow
commercial use, and this repo is public.
