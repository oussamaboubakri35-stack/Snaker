---
name: premium-reel
description: Make a clean, premium "white paper" motion-graphics reel (1080x1920, 60 fps) that explains why a product or brand feels expensive, from a few photos of the product - bold and italic type that appears word by word, a camera that dives out of focus between scenes, colour swatches, macro detail, a dotted path with pills, a floating product with a ribbon and a black and white last shot. Use it whenever someone wants a premium, luxury, minimal, clean, After-Effects-style, "it's not just the logo" or "kifo / nafs el video" reel for a bag, can, shoe, perfume, watch or any product, sends such a reel as a model, or sends product photos and asks for a high-end reel, even if they never say "skill". Also in Tunisian Derja ("a3melli reel premium", "nheb kifo bel tsawer mta3i"). For the dark can film with explosion and neon subtitles use product-reel instead.
---

# Premium reel

Seven scenes on one sheet of off-white paper, about 21 seconds. The product is the only thing with strong colour; everything else is type, thin lines and air. That contrast is what makes it feel expensive, so resist adding things.

| Scene | What happens | Photo it needs |
|---|---|---|
| hook | product in a viewfinder, the question under it | whole product, front, clean background |
| close | the product very large, cut by the left edge; "Logo" | the same photo, 1500 px or more |
| colors | swatches slide out of one another; product below | the same photo |
| detail | macro fills the right side; a thin line points at it | very close photo of one detail |
| path | a dotted line draws itself, three pills pop out | none |
| float | tilted product floating, silk ribbon in front | whole product (three-quarter view is best) |
| final | black and white figure, giant vertical name, one bar of colour | an animal, statue or person that stands for the brand |

## Ask for these photos

1. The whole product from the front, standing straight, in daylight near a window, on a plain wall or sheet, no flash. Highest quality, sent as a *file* so that the app does not compress it.
2. The same at a three-quarter angle.
3. One very close photo of the best detail (seam, zip, logo, cap, texture), sharp.
4. The logo as PNG if there is one, and the exact name and account.

Two photos (1 and 3) are enough. Missing pictures can be made with `photo.py` (`jobs.json`, `KLEIN=... PY S/photo.py jobs.json NAME:7`), but never invent details of a real product that is for sale: the buyer would receive something else. Do not use another brand's product, logo or name.

## Steps

S = this folder's `scripts/`. Node with Playwright and Chromium must be there. Work in a project folder, never inside a public repository.

1. `bash S/setup.sh` once (`--model` only if pictures must be invented); it prints `PY`. Then `bash S/start.sh PROJECT` copies the page, the example, the sounds and the fonts.
2. **Cut out**: `mask.py PHOTO m.png`, then `PY S/cut.py PHOTO m.png p/can.png`; the same for `p/macro.png`, `p/figure.png` (`--gray`), `p/ribbon.png` (`--fabric`) and `p/prop.png`. Put the printed "width / height" in `HW` in `mkjson.py`. For a blank can made by the picture model, `can.py can.json` prints the label. Look at every edge on white at full size: a grey or coloured halo ruins this style more than anything else.
3. **Words and time**: edit `mkjson.py`, run it, it writes `film.json`. Keep the rhythm of each scene: a small italic line, one huge word, one quiet sentence. Cuts fall on the beat (`beat`); every word has its own second.
4. **Look**: `PY S/render.py test 0.5 2.6 4.5 ...` then open `test.png`. Correct until every scene could be a poster. Send the person one sheet of the seven scenes and wait for a yes.
5. **Render**: `PY S/render.py film` (in the background).
6. **Sound**: `PY S/mix.py snd.wav`. With their voice: `voice.py clean` and `voice.py words`, then `"sound": {"voice": ...}` and move the words to the seconds where they are said. With their song: `"music": {"file", "drop"}`, the drop lands on the last bar.
7. **Join**: `ffmpeg -framerate 60 -i fr/%05d.jpg -i snd.wav -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart -shortest film.mp4`.
8. **Check**: 1080x1920, 60 fps, about -15 LUFS; one frame per word group; no text over the product unless it is meant; nothing important in the lowest 320 px or the right 120 px (Instagram's buttons). You cannot hear it: say so and ask the person to check the timing.

How the style works and how to change it: `references/style.md`. Read it before you touch `film.html`.

Write the text in professional French or English, as `CLAUDE.md` says, and with the person's own idea. Follow the style of a model reel, not its sentences, product or logo.
