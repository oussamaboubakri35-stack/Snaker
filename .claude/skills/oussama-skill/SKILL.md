---
name: oussama-skill
description: Make a "showreel" reel (1080x1920, 60 fps, about 40 seconds, cut on the beat of a song) that presents a brand, a studio, a freelancer or a shop through its real website on a 3D phone, its posts, its services and its best videos. The film starts from the end and rewinds, giant letters melt, cards fly out of the phone and go back in, thick paint and broken glass played backwards change the scene, and a 3D snake or ribbon in the brand's colour draws the logo. Make sure to use this skill whenever the user says "Oussama skill", or asks for a video about their site, their work or what they do, a portfolio reel, a showreel, "video ala site mte3i", "video ala chnowa n5admou", "warri 5edmetna", "yscrolli fel site", "haja to5rej mel telifoun", "animation reverse", "color transition", "abda men 1:14 mel ghneya", or gives a song and several finished works to put in one film. For one product shown in detail use product-reel; for a calm white film about how a brand feels use premium-reel.
---

# Oussama skill: the showreel

The film tells one idea: **we start from the end**. The end card is seen for a moment, everything rewinds, and then the brand's phone opens and all the work comes out of it. Everything on screen is real: the person's website, posts, videos and portrait. Only the phone, the snake, the letters and the light are drawn.

Read `references/style.md` before changing a scene, a colour or a word.

## The film

`bar` is one bar of the song, about 2 seconds. The big hit of the song falls at second 5.79 (bar 0).

| Time | What happens | From `film.json` |
|---|---|---|
| start | Hook, three giant words, then the rewind | `words.hook`, `words.rewind` |
| 4.5 s | Phone switches on, the snake wraps it, the logo glows | `logo` |
| bar 0 | Name of the brand, the portrait comes out of the phone | `words.name`, `me` |
| bar 1 | A finger scrolls the real website, dive into it | `site`, `words.scroll` |
| bar 2 to 5 | Four trades: cut, motion, logo, design | `trades` |
| bar 6 to 7 | Posts leave the phone one by one, then turn around it | `posts` |
| bar 8 to 13 | Three finished videos, two bars each | `videos` |
| bar 14 to 15 | Everything flies back into the phone | |
| bar 16 | End card: "the next one is yours", address and account | `words.next`, `words.yours`, `words.url`, `words.at` |

## What to ask for

In one short message, in the person's language: the song and the second where it starts, the website address, a portrait, 3 to 6 posts, 3 finished videos (vertical, full quality), about 10 short clips of older work, and the logo as SVG. Take what is already in the project or on their site before asking. A portrait with a background can be cut out with `rembg`; keep the face exactly as it is.

If a trade does not fit (a restaurant has no "motion"), keep the scene and change its words and pictures: cut = the best moments, motion = the most spectacular 2 seconds, logo = the brand, design = four pictures.

## Steps

`S` is this skill's folder, `P` the project folder. Keep `P` outside any public repository.

1. `$S/scripts/setup.sh` once per machine. It prints `PY=...`, the Python to use below.
2. `$S/scripts/start.sh $P`, put the person's files in `$P/in`, then work in `$P`.
3. `$PY $S/scripts/beat.py in/song.mp3 74` (74 is the second they chose, 1:14). It prints the `"song"` line to write in `film.json`.
4. Fill in `film.json`. `assets/example/film.json` is a complete one. Write the words with the person's own way of speaking.
5. `NODE_PATH=$(npm root -g) node $S/scripts/site.cjs URL` photographs the website as a phone sees it. It prints the length of the page and how many posts it found with `site.posts` (a CSS selector). Look at `a/site0.jpg` to `a/site3.jpg`: a missing picture or two texts on top of each other must be solved now. `site.stops` are the heights where the finger stops, `site.dive` is what the camera dives into.
6. `$PY $S/scripts/prep.py` cuts the videos into pictures (about one minute). Run it after step 5, because it also repairs the top of the page.
7. Test pictures, a few seconds each: `node $S/scripts/draw.cjs test 1.5 5.5 7 9.3 11.1 12.6 14.7 16.4 18.4 20.5 22.6 24.3 28.2 32.1 36 39.2`, written to `t/`. Look at each one and correct `film.json`. A line with "program not valid" means a broken shader. Show the person a sheet of these pictures before the long render.
8. `$PY $S/scripts/mix.py` makes the sound, with and without the song.
9. `node $S/scripts/draw.cjs film` in the background: about 27 minutes on 4 cores, `PARTS=3` processes. It continues where it stopped. To redraw one part, delete its pictures from `fr/`.
10. `$PY $S/scripts/check.py`, look at `sheet.png`, then `$S/scripts/join.sh NAME`.

Send both files. The one without the song is for Instagram, where the person adds the song from its library at the second they chose; this avoids a muted reel. Say plainly that you cannot hear, and ask them to check the timing with headphones.

## Before saying it is finished

- No image missing, dark or frozen, and every sudden change in the list of `check.py` is a cut you intended.
- Every word is complete inside the frame, and no card hides a word that must be read.
- The website in the phone is the current one.
- When the posts show famous brands that are not customers, the caption says so ("concepts personnels, sans lien avec ces marques").
- The face, the voice, the song, the finished films and customers' pictures stay out of public repositories.
