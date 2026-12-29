# Ras el 3am 2027: 5 videos and 4 posts

Made on 27 December 2026. Offer: "Pack fin d'année", logo + logo animé + 3 posts, ends 31/12, keyword "2027". No price shown, by the owner's choice.

All five videos are 3D (Blender, Cycles), 25 s, 1080x1920, 30 fps (750 frames), with soft shadows and lamps that move so the reflections travel over the wet ground, the lacquer and the logo.

| Video | 3D scene | Film (words, fog) | Idea |
|---|---|---|---|
| 1 El 7nach | `tools/hnach_scene.py` | `film/hnach.html` | Something crawls in the fog. The light comes on: it is the logo |
| 2 El 7anout | `tools/hanout_scene.py` | `film/hanout.html` | People walk past a dark shop until its sign lights up |
| 3 Edh-dhell | `tools/dhell_scene.py` | `film/dhell.html` | Small things, big shadows. The light is the branding |
| 4 El achbe7 | `tools/achbe7_scene.py` | `film/achbe7.html` | Three ghosts of 2026: blurry logo, 7 colours, empty bio |
| 5 El beb | `tools/beb_scene.py` | `film/beb.html` | A great door closes on the offer, one push for each day |

Posts are in `posts/`, texts to publish in `CAPTIONS.md`. The finished MP4 files are not in the repository (`out/` is ignored).

    tools/film.sh beb:5_el_beb:50:8 hanout:2_el_7anout:60:6    # whole videos, one after the other (scene:id:size in %:samples), about 80 minutes for the door on 4 cores
    tools/plates.sh hanout 60 6                            # only the 750 frames of one video. Restart it freely: frames that exist are kept
    node tools/render.mjs films.json --only 2_el_7anout    # words, fog and sound. --sheet for a contact sheet, --audio to change only the sound of a finished MP4 (10 seconds)
    python3 tools/hanout_scene.py /tmp/x 30 5 t1.2,t14.4   # quick look at two moments
    for k in 1 2 3; do python3 tools/post${k}_scene.py PICS/p$k.jpg 150 36; done && node tools/posts.mjs PICS posts 2    # posts

- `tools/kit3d.py`: the 3D logo (`snaker()`, built from the numbers of the logo SVG), toy people (`Person`), wet floor (`wet`), moving lamps (`strip`, `sweep`), lamps that light chosen things only (`only`).
- `tools/decor.py`: drawn surfaces (zellige, cobbles, wood, scales, stone with puddles) and props (grass, dust, pots, lanterns, cat, crates, garland, tree).
- `tools/smooth.py`: Blender renders every second frame, this works out the ones in between from the movement. Those that are not clean go back to Blender.
- `film/fog.js`: fog, words and logo on top of the frames (`plate()`, `say()`, `lockup()`).
- `tools/mix.py`: the sound of each video. A deep calm voice, real recordings (`sound/sfx/`, all CC0) and calm music played on a recorded piano, cello and strings. The times of every sound are in one function per video. Sources and licences: `sound/SOURCES.md`.
- `tools/voice.py`: the voice (VoxCPM2, Apache-2.0, free for commercial use, invented voice). Its words are in `sound/voice/lines.txt`.
- Words stay between y 230 and 1480: Instagram covers the rest.

## Voice: waiting for the choice (28 December 2026)

The user did not like the voice made with VoxCPM2: the Tunisian is not well pronounced and it has no soul. Do not post the videos with it.
They received four samples saying "اسمع... الباب قاعد يتسكّر. نهار واحد وثلاثين، خلاص! هيّا، ادخل." and have not chosen yet:

1. Wajdi (ElevenLabs library voice `Ba3JsQQHj7eeXb9do3WO`, model v4, tags `[slow, deep, emotional]` and `[warm]`)
2. The same take, lowered: ffmpeg `rubberband=pitch=0.86:formant=preserved`
3. Hamdi (ElevenLabs `ZWhs5vEgujuRm7OQfDCz`, same settings)
4. Free model `bahaov11/tunisian-derja-tts-v3` (MIT, Chatterbox) with `sound/voice/reference.flac`, exaggeration 1.1, cfg 0.3, temperature 0.85: it sometimes gets words wrong

1 to 3 are drafts until there is a paid ElevenLabs plan. The best idea for a voice with soul: the user or a friend records the lines on a phone.
On 28 December they received "El beb" with samples 1, 2 and 3 placed in it, and the five videos without a voice (ready to post):
`node tools/render.mjs films.json --only 5_el_beb --audio --no-voice` writes `out/5_el_beb_bla_voix.mp4`, with only the recordings and the music.
The free ElevenLabs plan is used up until 13 January 2027.
Next time, send samples and wait for the choice before putting a voice on all the videos. To change it: replace `sound/voice/<scene>_<line>.flac`, then `--audio`.

**A real voice, recorded on a phone:** one recording per video, all the lines in order, 2 seconds of silence between them.
`python3 tools/my_voice.py beb recording.m4a` cuts and cleans it into `sound/my_voice/` (never committed), then
`VOICE=my_voice node tools/render.mjs films.json --only 5_el_beb --audio` puts it on the video. `--deep` makes the same voice a little lower.
