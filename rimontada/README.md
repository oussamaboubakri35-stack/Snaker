# RIMONTADA Fast Food — Chez Feiz (فايز): new identity, mockups, reels

A redesign of the Rimontada logo and everything around it: signage composited onto real photos of
the restaurant, 3D packaging, two vertical reels and a one-page brand board.

Start here: [`rimontada_brand_board.jpg`](rimontada_brand_board.jpg)

## The concept: "the hooded champion"

The old sign showed a hooded, masked fighter lifting a barbell made of sandwiches. That character
looks a lot like an existing video-game hero, and with all its detail it falls apart when it's small
(a sticker, a cup, a profile picture). The new mark keeps the idea and drops the copy risk:

- **The hood**: the fighter reduced to a gold hood with fire-red eyes in the shadow. It's readable at
  favicon size and in one colour.
- **The crown** cut into the forehead: the champion.
- **The rising fire stroke** under the wordmark, thin on the left and thick on the right: the
  comeback, which is what *remontada* means.
- **Bilingual**: RIMONTADA in Anton (condensed, forward-leaning) and ريمونتادا / فايز in Lalezar.
- **Colours**: INK `#0E0B09`, COAL `#1A1512`, GOLD `#F4B728`, FIRE `#FF4A1C`, EMBER `#C6241B`,
  CREAM `#F6ECDA`. The black and gold come from the current storefront.
- Proposed tagline: **جيعان؟ اعمل ريمونتادا** ("Hungry? Make a comeback").

This is a design proposal, not a trademark search: check availability before printing.

## Deliverables

| Path | What |
|---|---|
| `logo/` | Emblem (full colour and one-colour stamp), hood icon (3 variants), wordmark, horizontal and Arabic lockups. Each as SVG (text converted to outlines, so no fonts needed) and PNG |
| `signage/` | Fascia 3180×400, bilingual menu panel, wall poster (SVG + PNG, print-ready at scale) |
| `mockups/` | The new signage on your own photos: storefront and interior, before/after |
| `packaging/` | 3D renders (Blender/Cycles): hero (pizza boxes, kraft bag, cup), bag + cup, top-down lid. `packaging/art/` has the flat print files |
| `reels/rimontada_brand_reel.mp4` | 6.6 s loop: icon locked at the centre, 18 brand applications cutting on a slowing tick track (same format as the NEXT EDGE reel) |
| `reels/rimontada_menu_reel.mp4` | 15 s promo on a 120 BPM beat: new storefront → tagline → the six menu items → packaging → end card |
| `rimontada_brand_board.jpg` | Everything on one page |

Both reels are 1080×1920, 30 fps, H.264 + AAC. The sound is synthesised by the script (no
third-party music), at about −17 LUFS (brand reel) and −13.5 LUFS (menu reel).

## Rebuild

```bash
cd rimontada
pip install numpy opencv-python uharfbuzz fonttools bpy   # bpy = Blender as a Python module
npm install playwright        # SVG -> PNG; needs a Chromium (npx playwright install chromium)
python3 tools/fetch_fonts.py  # Anton, Oswald, Lalezar (SIL OFL) from Google Fonts

python3 tools/make_logo.py            # logo/
python3 tools/make_signage.py         # signage/
python3 tools/make_photo_mockups.py   # mockups/  (uses photos/)
python3 tools/make_packaging_art.py   # packaging/art/
python3 tools/render_packaging.py     # packaging/*.png   (~12 min on 4 CPUs; --preview for a quick look)
python3 tools/render_reels.py         # reels/  (brand ~30 s, menu ~3 min)
python3 tools/make_board.py           # rimontada_brand_board.jpg
```

## Changing things

- **Menu items**: `MENU` in `tools/make_signage.py` (Latin + Arabic). The menu panel, bag side,
  brand reel and menu reel all read it.
- **Colours / fonts**: top of `tools/brandlib.py` and `tools/make_logo.py`.
- **Photo mockups**: the sign corners are measured by hand in `tools/make_photo_mockups.py`
  (`FASCIA`, `LEFT_PANEL`, `RIGHT_PANEL`, `DOOR_POSTER`, `WALL_POSTER`). Re-measure them for a new photo.
- **Reel timing**: `INTRO` / `MAIN_BOUNDS` (brand reel) and `BEAT` (menu reel) in
  `tools/render_reels.py`. If you swap in a trending sound, move the cuts to its beats.
