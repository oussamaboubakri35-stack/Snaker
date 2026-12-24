# Reference reel: how it works

Reel by @aitools_guy on Instagram, 28.3 s, 1080×1920, 30 fps. When checked it had 519 likes and 316 comments;
the view count was not visible. The reference file itself is not in this repo: it belongs to its creator.

"Measured" and "seen" below come from the video file. "Likely" is inferred: the creator does not list the tools.

## What happens (seen)

One continuous 3D shot with no hard cuts. An orange padlock character climbs a green locker labelled
"YOUR APP" and acts out each tip with an object.

| Part | What it does |
|---|---|
| Hook | A crowbar steals the PASSWORDS box: "I don't want my vibe-coded app getting hacked" |
| Tips | 6 security tips, one physical gag each (price tag $0.01 → $49, ADMIN → USER, ASK A HUMAN…) |
| Joke | "And most importantly, make no mistakes." |
| Promo | A hanging sign for the CheckVibe scanner |
| Call to action | "Comment SECURITY", the locker standing in for the letter I, then "6 of 35 shown here" |

Captions: bold white sans-serif, one word at a time with a short blur, one small line and one big line, in the top
quarter over a darkened blur. The full hook is on screen from the first frame, with the danger words in red.

## Sound (measured)

- A male voice (median pitch about 123 Hz) and object sound effects, with **no music bed**.
- −17.1 LUFS, loudness range 2.4 LU, peak −1.1 dBFS.

## Tools (likely)

| Job | Likely tool | What this version uses |
|---|---|---|
| 3D scene and animation | Blender or Cinema 4D | Blender, driven by Python |
| Voice | An AI voice such as ElevenLabs | Kokoro-82M (Apache-2.0), run locally |
| Captions | After Effects, Remotion or CapCut | Python (OpenCV, Pillow) |
| Sound effects | A sound library | Synthesized in `tools/make_sound.py` |
| Comment-to-message | ManyChat or similar | Not included, see below |

## Skills

Character design, 3D modelling and rigging, planning one long camera move, turning an idea into a physical gag,
caption timing, sound effects, and writing an offer people comment for.

## Why it probably works

1. Each abstract tip becomes something you can see happen.
2. The climb never stops, so there is always a next floor to wait for.
3. One keyword to comment, for something concrete. All 12 comments that were visible said only "Security".

This is one reel, so it shows a mechanism, not a guaranteed result.

## What Snaker's version keeps and changes

Keeps: the one-shot climb, one gag per tip, word-by-word captions, voice and effects without music, the comment keyword.

Changes: the character is a green snake, the set is a Tunisian white-and-blue shopfront at sunset, the subject is
branding, and the snake itself forms the S of "SNAKE" at the end. No footage, model, voice or sound is taken from the reference.

## Before posting

- The end promises a checklist to everyone who comments SNAKE: [`CHECKLIST.md`](CHECKLIST.md). Send it by hand or connect
  a comment-to-message tool first.
- The voice is AI-generated.
