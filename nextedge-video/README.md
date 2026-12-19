# NEXT EDGE — brand system reel

A 6.6-second Instagram reel (1080×1920, 30 fps, H.264 + AAC) for **NEXT EDGE Streetwear, Sousse — TN**,
built on the format of a reference brand-identity reel: the badge stays locked at the centre of the
screen while 18 brand applications cut around it on a slowing tick track. It loops seamlessly.

- Video: [`build/nextedge_brand_reel.mp4`](build/nextedge_brand_reel.mp4)
- Storyboard (one frame per shot): [`storyboard.jpg`](storyboard.jpg)
- Frame-by-frame breakdown of the reference, tools and skills: [`ANALYSIS.md`](ANALYSIS.md)

## What's in here

| Path | What it is |
|---|---|
| `assets/logo_original.jpg` | The logo as supplied |
| `assets/logo.svg`, `assets/logo_vector.json` | The logo traced to vector (sharp at any size) |
| `assets/layers/` | The logo split into 22 transparent PNG layers (frame, dividers, each letter, STREETWEAR, each barcode bar, SOUSSE — TN) with positions in `layers.json`, for animating in CapCut / After Effects |
| `tools/render_video.py` | Renders the whole reel: every shot, the timeline and the original sound |
| `tools/vectorize_logo.py` | Traces the logo into `logo.svg` / `logo_vector.json` |
| `tools/split_logo.py` | Splits the logo into the PNG layers |
| `tools/setup.sh` | Installs the dependencies |

## Render it yourself

```bash
cd nextedge-video
./tools/setup.sh                 # numpy, opencv, pillow, yt-dlp, ffmpeg
python3 tools/render_video.py build
```

Takes about 25 seconds. Output: `build/nextedge_brand_reel.mp4` plus `build/sound.wav`.

## Changing things

All in `tools/render_video.py`:

- **Text** (collections, "DROP 01 — LIVE", "Woven label", the menu items…): each shot is a
  `plate_*` function; edit the strings there.
- **Colours**: the palette constants at the top (`INK`, `BONE`, `CONCRETE`…). An accent colour
  (the reference used lime) can be added to the highlighted tag in `plate_tags` or the word
  background in `plate_words`.
- **Timing**: `INTRO` and `MAIN_BOUNDS` hold the cut frames. If you put a trending track on the
  reel instead of the built-in sound, move these to the track's beats, or the cuts won't land.
- **Logo size**: `BADGE_W` (168 px wide on a 1080 px screen).

## Posting

- Upload the MP4 as-is (Instagram's native format).
- Keep it as one loop; don't add an end card, since the last shot is the first one.
- Caption idea in the reference's style: a short line about the drop, then one call to action
  people answer in the comments (for example "Comment DROP for early access").
