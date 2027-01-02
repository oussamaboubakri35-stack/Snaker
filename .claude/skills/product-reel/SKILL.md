---
name: product-reel
description: Make a photo-real vertical product reel (1080x1920, 60 fps) with real metal, water drops, fruit and splashes, camera moves with motion blur, dramatic sound, the person's own voice and neon glow subtitles that follow each word. Use it whenever someone asks for a video, reel, ad, spot or hook for a can, bottle, drink, box, cosmetic or any brand product, sends a reel link and says "make me one like this", wants a "style haka" design brought to life, or wants glow subtitles, a voice-over or music added to such a video, even if they never say "skill". Also in Tunisian Derja, e.g. "a3melli video", "nheb reel lel marque mta3i", "zid subtitle", "nafs el style". Not for filming real people or for flat vector logos.
---

# Product reel

One photo of a product becomes a short film: a bullet flies at a can while a counter falls, time stops, the edit is revealed ("there is no bullet"), a phone swipes through other brands, the can explodes, a poster asks for a message. Everything is made on this machine, with no paid credits.

The example in `assets/example/` is that finished film. For another idea, keep the look, tools and checks, and change the story in `film.html`.

## What the person expects

These come from real corrections. They matter more than any technical detail.

- **Real, never flat.** Flat vector labels and toy-like 3D were rejected at once. Use photographs: brushed metal, cold drops, real fruit, real shadows, a floor that reflects, one colour for the whole room.
- **Show one picture before the film.** Make the poster first and send it. When they like it, make the film. It saves an hour if the taste is wrong.
- **A can must have can proportions.** The picture model makes it too tall; `cut` in `plates.json` takes plain body out.
- **Other products are other brands**: another name, letter style and fruit, not the same label in another colour. Invent the names, never use a real company's, and say that you did not check whether they are registered.
- **60 frames per second with motion blur**, and something moving at all times.
- **Letters with soul.** "The font is always simple" was a real complaint about a plain bold condensed font. Use one hand-made or unusual font for the strong words and a quiet contrast for the small ones (here: Protest Revolution brush + Instrument Serif italic). For another brand, use the `lettering` skill: `sheet` prints the real words of the film in 24 worked styles, choose with your eyes and put the SVG in the page. Text moves as if it was drawn: painted from left to right, redrawn 12 times a second.
- **A screen must look like the real tool.** Flat coloured bars felt empty. The edit scene shows real thumbnails, real sound waves, scopes and keyframes, and the playhead is on the true second of the film. Do not use the name or logo of a real software.
- **Music stays behind.** It was too loud at first. Loud only on the drop.
- **The voice must be clear.** The person's own recording beats a computer voice. Give them the lines to read, one after the other, with a short silence between.
- Answer in the person's language and way of writing, short. Words inside the film are professional French or English, also the subtitles of a voice in Derja.

## Steps

`S` is this folder's `scripts/`. Work in a project folder outside any public repository: it will hold the person's voice and pictures.

1. **Prepare**: `bash S/setup.sh PROJECT` (first time about 8 GB of downloads, or more). It prints the Python to use (`PY`) and `KLEIN`. It also copies the example files. Node with Playwright and Chromium must be there.
2. **Story**: write the lines and the seconds. The hook must be understood in the first second without sound. Agree on it with the person if they gave no script.
3. **Poster picture**: edit `jobs.json`, then `KLEIN=... PY S/photo.py jobs.json poster:7`. About 3 to 8 minutes each, so run it in the background, and only one at a time (15 GB of memory). Ask for a *blank* product: "no text, no logo"; the label is printed afterwards so that the letters are right.
4. **Label**: edit `label_main.html` (white print, transparent), then `node S/shoot.cjs label_main.html - lab_main.png 1000 1240`. `PY S/mask.py out/poster_7.png m_poster.png`, fill `poster.json`, `PY S/poster.py poster.json`. **Send the poster and wait for a yes.**
5. **Other pictures**: `main:7` first (it uses the poster as its model), then `red`, `purple`, `orange`, `burst`, `bullet` (they use `main`). Look at every picture before you go on; use another seed for a bad one. Fruit for a label: `fr_red:3`, then `PY S/mask.py out/fr_red_3.png L/print_red.png --cut`.
6. **Masks and plates**: `mask.py` for each, then `PY S/plate.py plates.json main red purple orange`, `PY S/pieces.py main red purple orange`, `PY S/bullet.py out/bullet_7.png bm.png X0`, `PY S/burst.py burst.json 0,8,60` as a test, then without numbers.
7. **Voice**: `PY S/voice.py clean RECORDING`, then `PY S/voice.py words`. Put the sentences in `mix.json` and the time of each word in `subs.json` (time in the recording + where the sentence was moved). The speech program can write a word wrongly: take the spelling from the script and only the time from the program.
8. **Sound**: `PY S/mix.py snd.wav --stems`, and `PY S/mix.py snd_nomusic.wav --no-music`. The printed table must show the music at least 6 dB under the voice before ducking.
9. **Film**: `PY S/edui.py main ui/voice.wav ui/fx.wav ui/music.wav` makes the thumbnails, scopes and sound waves of the editing software. Edit `cfg.json` (times and words) and `film.html` (shots). `PY S/render.py test 0.5 3 6.9 ...`, open `test.png`, correct, and only then `PY S/render.py film`. It is the slow part, so run it in the background.
10. **Subtitles**: `PY S/render.py subs`, a few minutes. Later changes to words need only this step and the next.
11. **Join**: `ffmpeg -framerate 60 -i fc/%05d.jpg -i snd.wav -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart -shortest film.mp4`. For new sound only: `-i film.mp4 -i new.wav -map 0:v -map 1:a -c:v copy`.
12. **Check and deliver** (below).

What each field means, and what to do when something looks wrong: read `references/files.md` before you edit a JSON file.

## Check before you send

- `ffprobe`: 1080x1920, 60 fps, the right length. Loudness about -14 LUFS, peak below -1 dB (`ffmpeg -i film.mp4 -af ebur128=peak=true -f null -`).
- About 20 frames side by side: text inside the frame, not under the phone's buttons, readable on its background, no black frame, no strange object in the explosion.
- `PY S/voice.py check film.mp4 FROM TO` for every sentence. If the program does not understand it, the music is too loud there.
- You cannot hear the film. Say so, and ask the person to check the timing by ear.

## Deliver

Send two versions: with their song, and without it. A known song can be muted on Instagram, so the safe way is to post the second one and add the song from Instagram's library. Tell them at which second of the song to start (drop of the song minus `boom`).

Also say, in one line each: turn on the AI label, and prepare the answer for the people who will write the word. Offer the caption and that answer: first line = the hook, then what they do, then one single action (the same word as in the film), 3 to 5 hashtags.

Do not commit the person's voice, face, music or videos to a public repository.
