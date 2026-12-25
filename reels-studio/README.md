# Snaker reels studio

Every day: 4 reels, each in its own style, and 1 glass feed post. All drawn and scored by code, so there is no stock footage and no music licence to worry about.

    node reels-studio/render.mjs reels-studio/days/2026-12-24.json                      # everything, about 3 minutes
    node reels-studio/render.mjs reels-studio/days/2026-12-24.json --only 2_client_simple --sheet   # quick look
    python3 reels-studio/to_site.py reels-studio/days/2026-12-24.json                   # makes 720p copies, and adds them to the OLD site

Needs Node, Playwright with Chromium, ffmpeg, and Python with numpy and scipy. Results land in `reels-studio/out/<date>/` (not committed): MP4 1080x1920, a cover per reel, the post as PNG, and `captions.txt`.

**Which site.** The owner's live site is the repository `personel-web-site`, published by Vercel at snakerstudio.vercel.app on every push to its `main`. The `snaker/` folder in this repository is an older site that is not online. To put a reel on the live site: copy the 720p MP4 and cover made by `to_site.py` into its `assets/work/`, add a `<figure class="shot r916">` in the `#work` section of `index.html` (French), and the English caption in `js/main.js`.

| Style | Scene | Why people react |
|---|---|---|
| Split | `beforeafter` | The slider teases, goes back, then reveals: you wait for it |
| Chat | `chat` | Everyone knows this client, so it gets sent to a friend |
| 3D explainer | `explainer3d` | A question about *your* logo, answered with something physical; worth saving |
| Tick-cut | `tickcut` | Mark fixed in the centre, cuts slow down, last shot is the first one: it loops |
| Story | `story` | A named person with a problem ("3am Salah"): you stay to see what happens to them, and you send it because you know one |
| Profile in 3D | `phone3d` | The Instagram profile everyone knows bursts open and the logo comes alive: "how did they do that?", then "taw 7ellou" sends people to the profile |
| Glass post | `glasspost` | Real refraction over big type |

**The logo.** The only Snaker mark is the neon S-snake with the white keyframe diamond, from the owner's site. Flat use: `mark()` or `lockup()` in `scenes/brand.js`. 3D use: `loadMark()` or `snakeTube()` in `scenes/mark3d.js`, which read `assets/snaker.svg`. Do not redraw it, and do not take a mark from anywhere else. Colours: neon `#2BFF9C`, deep `#00B85C`, ink `#0A0A0A`, bone `#eceee8`. Type: Anton for hooks with the key word in a neon box, Big Shoulders Display for the wordmark, Familjen Grotesk for the rest.

Words, photos and colours are in `days/<date>.json`. A new style is one new file in `scenes/` that exposes `ready`, `DURATION`, `CUES` and `seek(t)`.

## Making a story episode

The "3am" stories are drawn and animated on this computer with open models, without credits: `ai/stills.py` draws the pictures (about 2 minutes each), `ai/motion.py` brings them to life (4 to 7 minutes per shot, on 4 processor cores with 15 GB of memory). Allow about 90 minutes for 11 shots. `bash reels-studio/ai/setup.sh` installs everything once, about 32 GB.

    cd reels-studio
    python ai/stills.py story/3am_salah ref_salah s1 s2        # 1. pictures, from story/<name>/shots.json. Look at each one, change the seed or the words
    python ai/motion.py story/3am_salah s1 s2                  # 2. clips, saved as story/<name>/<shot>.mp4. Look for faces that melt
    python3 story/3am_salah/make.py days/2026-12-24.json       #    timing from the voice, writes the reel into the day file
    python3 story/prep.py days/2026-12-24.json 5_3am_salah     # 3. frames at the length of each shot; "take" keeps only the good seconds
    node render.mjs days/2026-12-24.json --only 5_3am_salah    # 4. captions, hooks, sound

The recipe, and why the first 3am reel worked, is in `ANALYSIS.md`. Draw the character once (`ref_...`) and give that picture as `ref` to every other shot, so the face stays the same. Every story says in its caption that it is fiction made with AI.

**Snaker is always the same person**: the one from the owner's café reel, in `story/cast/snaker.png` and `snaker_face.png` (short messy spiky hair, thick straight eyebrows, big ears, black hoodie with thin lime piping and a lime hood lining). Copy both into the work folder's `img/` and use them as `ref` in every shot where Snaker appears. Do not invent another one.

**Voice first.** A story is never delivered without its voice. Voice: "Adel" on ElevenLabs (Tunisian accent, model eleven_v4), text in Arabic letters, one take of about 440 credits for 29 seconds. **Rights:** a take made on the ElevenLabs free plan may not be used commercially, even after upgrading; before posting or publishing, make the take on a paid plan or let the owner record the text on a phone. The voice in `story/3am_salah` dated 24 Dec 2026 is a free-plan take, so it is a draft. That reel is kept off the site for this reason: once the voice is redone, rename `site_on_hold` to `site` in its day file and run `to_site.py`. The voice sets the timing: `story/3am_salah/make.py` cuts it in its pauses, then places every cut, caption and sound on the word times. Copy it for the next episode.

## The 3D profile reel

`scenes/phone3d.html` holds the film, cut on beats (`b(n)` is the time of beat n). `phoneui.js` draws the profile screen, `snake.js` the live logo, `post.js` the finish: real motion blur (up to 28 instants averaged into one frame), glow, lens, colour fringe. Words, posts, logos and handle are in the day file, so it can be made again with a client's own profile. Rendering takes much longer than the flat styles because of the blur; use `--sheet` first. The profile screen shows services in place of follower numbers: do not put invented numbers there.

## Rules for a new day

1. **Four different styles, and no repeat of yesterday's idea.** Reuse a scene only with a new subject. Write at least one new scene each day.
2. **Hook in frame 1**, readable with the sound off. One idea, at most 7 words, true to what the reel shows.
3. Each reel gets one job: send it, save it, comment, or DM. One call to action.
4. 6 to 14 seconds. Something changes at least every 1.5 s. The end leads back into the start.
5. Words stay inside x 70 to 950, y 230 to 1480. Instagram covers the rest.
6. On-screen text in Tunisian Derja (Latin letters, as in the calendar); French for trade words. Site text in English.
7. Use only Snaker's own work, or photos the owner supplied. Self-initiated work says "Concept". No invented clients, numbers, reviews or prices.
8. Learn from a reference's mechanism; never copy its shots, sound or characters.
9. Check the contact sheet, then the real frames, before calling it done.

## Hooks to test

| Job | Hook |
|---|---|
| Profile visit | Ma t7ellech el profil hedha (made, 25 Dec) |
| Send | Ki el client y9ollek: "n7eb 7aja simple" |
| Send | Client: "site s8ir, juste page wa7da". 3 jem3at ba3d 😂 |
| Send | POV: el client yab3athlek el logo screenshot |
| Save | 3lech el logo mte3ek yban flou? |
| Save | Site mte3ek ma yjibch clients? 3la khater... |
| DM | Nafs el 7anout. Chouf el far9 |
| DM | Ken 3andek business w ma 3andekch site, chouf hedhi |
| Comment | Logo wa7ed. 14 blasa. Win t7eb tchouf logo mte3ek? |
| Comment | Logo statique 🆚 logo yet7arrek |

After a week, compare in Instagram Insights: 3-second hold, average watch time, sends per reach, saves. Keep the two best hooks and styles, replace the two weakest.
