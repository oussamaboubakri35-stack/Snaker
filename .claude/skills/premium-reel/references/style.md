# How the style is built

Measured frame by frame on a model reel of 18 seconds (30 fps, seven scenes).

**Paper.** Off-white `#FBFAF6`, never pure white. Small grey crosses every 178 px, very light grain. Few extras per scene, always from the same family: halftone dots in a corner, barcode, column of three sparks, corner brackets, double lines. They sit nearer or farther than the product (`data-d`), so they slide at another speed.

**Camera.** This is the secret of the "expensive" feeling.
- Arrival: 0.6 s, starts at full speed and brakes hard (exponential). Out of focus for the first 0.17 s.
- Then it never stops completely: a slow drift of 20 to 40 px and 2 to 5 % of zoom.
- Departure: the last 0.24 s accelerate, the last 0.14 s go out of focus, then a hard cut. The next scene arrives in the same direction, so the eye reads one single movement.
- In `film.json`: `in`, `out`, `drift` = [x, y, zoom].

**Type.** One light italic line (56 to 66 px) that touches one huge bold word (120 to 236 px), both very tight. Then a small serif sentence. Every word appears alone, from pale grey to black in 0.36 s, rising 14 px. No bounce, no glow.

**Product.** Large, sharp, soft contact shadow on the paper. One blurred object very near the lens gives depth (`prop`).

**Colour.** Paper, ink, a pale tint (`soft`) and one accent of the brand. The accent is almost absent until the last bar.

**Sound.** Soft keys, a breath of air 0.3 s before each cut, a tiny tick for each word, a pop for each dot, one low hit when the last bar opens.

# film.json

- `colors`: paper, ink, soft, accent, accent2 (the last bar). `brand` = small name at the bottom. `beat` = seconds per beat. `dur`.
- each scene: `type`, `t` (start), `in`, `out`, `drift`, `text`, `note` and its own fields (see `mkjson.py`). `at` for words, `strike`, `bar` and `tag_at` counts from the start of the scene.
- fonts of a line: `i` italic, `b` bold, `m` medium, `n` small serif, `s` large serif, `c` condensed. For the one word that carries a scene, an SVG from the `lettering` skill (`vogue`, `duo`, `tower`, `odd`) is stronger than any of them.
- a new kind of scene is one more function in `T` in `film.html`: `L(html, depth)` for still things, `own(scene, style, html, move, depth)` for things that move, `draw(...)` for lines that draw themselves, `text(...)` for words.
