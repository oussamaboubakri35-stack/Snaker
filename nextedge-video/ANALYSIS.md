# Reference reel: frame-by-frame breakdown

Reference: Instagram reel by @merlection ("Meet Merlection — a shared reference board…").
1080×1920, 30 fps, 197 frames (6.57 s), AAC stereo 48 kHz. 501 likes and 15 comments when
analysed. Caption call to action: "Comment BOARD and I'll send you the free download link".

The reference video and its frames are **not** stored in this repo (they belong to their creator).
Only measurements and descriptions are kept here.

## The two mechanics that make it work

1. **The mark never moves.** In all 18 shots the logo sits at the exact centre of the screen
   (540, 960) at the same size. Only the context around it changes: app icon, keyboard key,
   business card, 3D extrusion, construction grid, palette, UI. The eye stays locked on the
   logo while the brand world flashes past, so 6 seconds feel like a complete identity system.
   *Remove it* and the reel becomes a random slideshow. This is the main driver.
2. **The cuts follow a decelerating tick track.** Every cut lands exactly on an audio hit
   (measured: within one frame). The gaps between hits grow by about 9 % each time,
   from 0.13 s to 0.54 s (a *ritardando*). The fast start hooks attention; the slowdown
   gives each application time to register. *Remove it* (even cuts on a normal beat) and the
   reel loses its pull.

Incidental (not worth copying): the lime colour, the Korean UI text, the specific icons.
Loop trick: the last shot is the first shot, so Instagram's replay is seamless.

## Structure

| Part | Frames | What happens |
|---|---|---|
| Flash preview | 1–30 (0–1.0 s) | 13 shots, 1–4 frames each: a fast "trailer" of what is coming |
| Main sequence | 31–197 (1.0–6.57 s) | 18 shots, holds grow 4 → 19 frames, cut on every tick |

## Shot list (main sequence)

| Shot | Frames | Hold | Tone | Reference shows | NEXT EDGE version |
|---|---|---|---|---|---|
| S1 | 31–34 | 4f | dark | Tool icon toolbar, "Collect / Arrange / Share" | Item icon row (tag, cap, hanger, tee, hoodie, sneaker), "DROP / WEAR / REPEAT" |
| S2 | 35–38 | 4f | dark | App window card: name, subtitle, cursor | Product window: "NEXT EDGE · Streetwear · Sousse, Tunisia" |
| S3 | 39–43 | 5f | dark | Giant 3D extruded mark, stacked-line edges, slow push-in | Giant 3D extruded "N" with stacked-line edges |
| S4 | 44–48 | 5f | light | App icon with side labels | Badge as woven label: "Woven label / Neck tag" |
| S5 | 49–53 | 5f | dark | Keyboard keycaps, highlighted key holds the mark | Grid of hang tags with sizes, highlighted tag holds the badge |
| S6 | 54–59 | 6f | light | UI card "board open" | "DROP 01 — LIVE" card |
| S7 | 60–66 | 7f | dark | Giant crop of the mark | Giant crop of the X |
| S8 | 67–73 | 7f | light | Context-menu chips + round button | "Add to cart / Size guide / Share drop" + capsule |
| S9 | 74–81 | 8f | dark → gradient | Segmented control (layers, Aa, mark) | (hanger, Aa, badge) |
| S10 | 82–90 | 9f | light | Colour palette in corners (Lime, Ink) | Concrete #8C8C88, Ink #0E0E0E |
| S11 | 91–99 | 9f | dark | Sidebar nav, active row aligned with the mark | Collections sidebar, "Drop 01" active |
| S12 | 100–110 | 11f | lime | Word list, inactive words blurred | HOODIES / TEES / CARGOS / CAPS on concrete |
| S13 | 111–121 | 11f | mid | Business card stack mockup | Black hang-tag stack mockup |
| S14 | 122–134 | 13f | dark | Construction grid, lines fade in | Construction grid with diagonals at the N's angle |
| S15 | 135–147 | 13f | dark | 3D extrude again | Same as S3 |
| S16 | 148–162 | 15f | dark | App window again | Same as S2 |
| S17 | 163–178 | 16f | light | Wordmark pill, mark replaces the "M" | Pill: badge + "NEXT EDGE" |
| S18 | 179–197 | 19f | dark | Toolbar again (= S1, loop point) | Same as S1 |

Flash preview order (frames 1–30): S1, S2, S3, S5, S6, S8, S9, S10, S11, S12, S13, S14, S17.

Motion inside shots is minimal: slow drifts of a few pixels, a 2–3 % push-in on the 3D shots,
grid lines fading in. All the energy comes from the cuts.

## Audio

Measured onsets (s): 0.30, 0.43, 0.58, 0.67, 0.77, 0.88, 0.99, 1.12, 1.26, 1.41, 1.58, 1.77,
1.97, 2.19, 2.42, 2.68, 2.97, 3.29, 3.64, 4.02, 4.44, 4.90, 5.40, 5.94.
Cuts (s): 1.00, 1.13, 1.27, 1.43, 1.60, 1.77, 1.97, 2.20, 2.43, 2.70, 3.00, 3.30, 3.67, 4.03,
4.47, 4.90, 5.40, 5.93. Every main-sequence cut sits on an onset.

The NEXT EDGE reel uses an **original** synthesized track (ticks + riser + final sub hit),
generated in `tools/render_video.py`, so there is no copyrighted audio.

## Tools the reference was most likely made with

Inferred from what is on screen (the creator did not list them):

| Look | Likely tool | Free alternative |
|---|---|---|
| UI cards, sidebar, palette, menus, app icon | Figma | Figma (free plan), Penpot |
| Keycaps, 3D extruded mark, card stack | Blender or Cinema 4D; card stack possibly a Photoshop mockup | Blender |
| Cuts on ticks, blur on words, push-ins | After Effects or Premiere | CapCut, DaVinci Resolve |
| Tick / click sound design | SFX library (UI clicks, clock ticks) | Freesound, CapCut SFX, or synthesized |
| Typeface | Inter (Latin), Pretendard (Korean) | Both are free |

Skills involved: brand identity systems (one mark, many applications), grid / construction
drawings, UI layout, 3D product mockups, and rhythmic editing (cut on the hit, slowing tempo).

## Why it performs (and the honest limits)

- Share/save trigger: designers save it as a reference ("a whole identity system in 6 s").
- The "Comment BOARD" call to action drives comments (a lead magnet), separate from the edit.
- 501 likes is solid, not viral. Treat this as a proven *format*, not a guaranteed hit.
  Follower count and reach were not visible.
