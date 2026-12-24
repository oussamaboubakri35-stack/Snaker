# Snaker reels studio

Every day: 4 reels, each in its own style, and 1 glass feed post. All drawn and scored by code, so there is no stock footage and no music licence to worry about.

    node reels-studio/render.mjs reels-studio/days/2026-12-24.json                      # everything, about 3 minutes
    node reels-studio/render.mjs reels-studio/days/2026-12-24.json --only 2_client_simple --sheet   # quick look
    python3 reels-studio/to_site.py reels-studio/days/2026-12-24.json                   # add the reels to the site

Needs Node, Playwright with Chromium, ffmpeg, and Python with numpy and scipy. Results land in `reels-studio/out/<date>/` (not committed): MP4 1080x1920, a cover per reel, the post as PNG, and `captions.txt`.

| Style | Scene | Why people react |
|---|---|---|
| Split | `beforeafter` | The slider teases, goes back, then reveals: you wait for it |
| Chat | `chat` | Everyone knows this client, so it gets sent to a friend |
| 3D explainer | `explainer3d` | A question about *your* logo, answered with something physical; worth saving |
| Tick-cut | `tickcut` | Mark fixed in the centre, cuts slow down, last shot is the first one: it loops |
| Glass post | `glasspost` | Real refraction over big type |

**The logo.** The only Snaker mark is the neon S-snake with the white keyframe diamond, from the owner's site. Flat use: `mark()` or `lockup()` in `scenes/brand.js`. 3D use: `loadMark()` or `snakeTube()` in `scenes/mark3d.js`, which read `assets/snaker.svg`. Do not redraw it, and do not take a mark from anywhere else. Colours: neon `#2BFF9C`, deep `#00B85C`, ink `#0A0A0A`, bone `#eceee8`. Type: Anton for hooks with the key word in a neon box, Big Shoulders Display for the wordmark, Familjen Grotesk for the rest.

Words, photos and colours are in `days/<date>.json`. A new style is one new file in `scenes/` that exposes `ready`, `DURATION`, `CUES` and `seek(t)`.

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
