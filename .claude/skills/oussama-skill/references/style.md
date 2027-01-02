# Style of the showreel

## Words
- **Climate Crisis** for the giant words. The font melts: `Word` moves through ten steps from solid to melted, so a word arrives melted and becomes hard. Lines of 3 to 7 letters are best; split longer words in two lines (`["SNA","KER"]`). It has capitals and digits, no accents: check a new word in a test picture.
- **Gasoek One** for the slanted labels, 10 to 26 letters. **Unbounded** for the address and the account.
- For another brand, or a word that should not melt, take a style from the `lettering` skill (`tower`, `block`, `speed`, `marker`): every letter is its own shape, so it can fall or stretch on the beat.
- One thing to read at a time. A label arrives after its word, not together with it.

## Colours
`colors` in `film.json`: `neon` (the brand), `accent` (labels, one strong contrast), `ink` (dark letters on paper), `night` (two tones of the dark wall), `paper` (two tones of the light wall), `full` (two tones of the full-colour wall). The film was designed in green; every drawn green (snake, light, reflections) turns to the hue of `neon` by itself.
- Night, paper and full colour alternate, so each bar looks new. Never two bars with the same wall.
- `"snake": false` replaces the snake with a smooth ribbon, for brands that have nothing to do with a snake.

## The logo
`line` is one single stroke, from the tail to the head, because the snake lies down on it. `draw` is the logo as it is drawn on the phone (left out: the same as `line`), `fill` and `thin` are optional parts, `width` the thickness, `box` x, y, width, height around it. Sharp corners bend the snake; round them a little. A logo made of closed shapes needs one line drawn through its middle.

## Motion
- Everything that enters also leaves, and the end is the beginning played backwards.
- Broken glass and paint are the only two transitions, always on the first beat of a bar. Paint goes on a diagonal; from the centre it looks like a fried egg.
- Eight to fourteen moments are averaged in each picture: that is the motion blur. Do not lower it for the final render.
- Something always moves: the camera breathes, the paper drifts, the snake slides.

## Mistakes already made
- A flat reflection made the phone look grey. The reflection must change with the position on the glass.
- A strong green turned to cyan when it was too bright. Keep the hue in the tone curve.
- Long web pages photographed in one go miss the scroll animations: titles disappear, cards stay blank. `site.cjs` plays them all first.
- An end-card background that appears at once looks like an error. It is there from the beginning, in the dark.
- Old clips that already contain a phone look like a second phone inside ours. Choose other seconds.

## Sound
The song leads. Under it: a breath and a hit on each scene, small ticks on cuts, and the song itself played backwards during the two rewinds. Effects stay about 14 dB under the song. Final level -13.5 LUFS, peak -1.5 dB.

## Changing a scene
`film.js` holds the scenes in order, each one between two bars, and the list `TR` holds the transitions. `kit.js` holds the tools: `Word`, `Stack`, `card`, `phone`, `snake`, `sLogo`, `glass`, `paint`, `wall`, `shadow`, `Seq` (pictures of a video). To make the film longer or shorter, change the bars of the scenes, the length `DUR`, and the same bars in `mix.py`, `draw.cjs` and `check.py`.
