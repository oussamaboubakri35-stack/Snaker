# Project files

Contents: jobs.json · plates.json · burst.json · poster.json · cfg.json · subs.json · mix.json · Problems

## jobs.json (pictures)
`size` = default [width, height]. Each name: `p` = the prompt, `ref` = pictures to follow, its own `size` if needed. The result is `out/NAME_SEED.png`. A colour change works best as: "Change the can to ... Replace the limes with ... Keep exactly the same camera, size and position".

## plates.json (product in its room)
Written at the top of `scripts/plate.py`. `geo` is measured once on `out/main_7.png` enlarged to 1080x1920; the other products share it because they were made from that picture. Room colours `base` (edge) and `hi` (middle) go from 0 to 1. The product stands on the right; the left is free for the bullet and the counter. The floating fruit must be at the top left (x below 590, y below 700).

## burst.json (explosion)
Written at the top of `scripts/burst.py`. `shape` is drawn by hand around the torn can: whatever is inside stays, everything else flies away from `hole`. Look at the picture with a grid to read the points.

## poster.json (last shot)
Written at the top of `scripts/poster.py`. `can` = middle, half width, top and bottom in the 896x1120 picture. Up to three floating pieces are found by themselves.

## cfg.json (the film)
- `geo`: where the bullet is: `near` = where it stops, `hit` = where it touches, `bw` = width, `bh` = height / width of `p/bullet.png`, `hy` = height on the screen.
- times in seconds: `zero` freeze, `ed` the edit appears, `click` the bullet is switched off, `phone`, `sw` the swipes, `full` the phone picture fills the screen, `boom`, `end` the poster, `dur` the length, `hits` the camera hits in the countdown (sound and picture share them).
- `products` (first = main; also the colours behind the phone), `show` = what the phone shows, one more than there are swipes.
- words: `count_label`, `title`, `handle`, `poster` (four parts behind the product), `layers` (names and colours in the edit). `fl` is read from `L/end.json`.
- `project` = name of the file shown in the edit; the names in the left panel are in `film.html` (`files`).
- `n` = first number of the counter, `bn` = frames of the explosion. `caps` stays empty: the subtitles have their own page.

## subs.json (glow subtitles)
A list of blocks: `t`, `e` = start and end; `y` = height; `c` = glow colour (use the colour of the product on screen); `out` = how it leaves (`l r u d z`); `dark` / `darkb` = a dark veil behind the words at the top / bottom, needed on bright rooms. In `lines`, `size` and `gap`. In `words`:
`t` text, `at` the second it is said, `in` where it comes from (`l r u d z`), `key` = important word (stronger glow), `hit` = shake in pixels, `flick` = neon flicker, `roll` = rolls like a feed, `c` / `g` = own colour / glow.
`f` = `b` brush or `s` serif (by itself: brush for key words and for lines over 120 px). `veil` on a block = dark cloud behind the words, needed over the edit scene.
Keep a block to 2 or 3 lines and give the strongest word the biggest size. If `y` leaves the usual heights (about 950 in the middle, below 900 at the top, above 1300 at the bottom), change `area()` in `render.py`, otherwise the words are cut.

## mix.json (sound)
`music.file`, `music.drop` = the second of the drop in the song: it lands on the explosion. To find it, look for the place where the low sound jumps after a quiet part. `voice` = [start, end, at] for each sentence. `"music": null` plays strings and pizzicato.

## Problems
| What you see | What to do |
|---|---|
| A tube or a bullet case in the explosion | Ask again with `burst_fix`, or remove it with an inpainting model (LaMa) |
| Letters on the can look stuck on | They need the shadows of the metal: `K` smaller, and drops visible in the photo |
| A dark strip beside the can | `"dark_side": 1` for that product |
| The can is too tall or too short | `cut` |
| Hard words over the music | Lower that part in `music.level` (8 values, see `mix.py`) |
| The recording sounds thin | Lower the 2800 Hz gain in `voice.py` |
| No space, or the machine stops | One picture job at a time; delete `tmp_*`, then old `fb/` frames |
| A render stopped half way | `render.py film FROM TO` for the missing frames only |
