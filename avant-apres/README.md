# 9bal | Ba3d: Tunisian products, before and after

A carousel of 5 slides, 5 full posts, a 15 s reel and a slider for the site. Every slide is cut in two: on the left a real phone photo, on the right the same product, **at exactly the same place**, after the design.

| # | Product | Style (see the `snaker-posts` skill) | Idea |
|---|---|---|---|
| 1 | Harissa du Cap Bon | Giant | The tin is the lighthouse of the Cap Bon |
| 2 | El Manar | Island / sea | The tin is the sun, going down into the sea |
| 3 | Boga Cidre | Big word behind | "BERDA", ice and drops |
| 4 | Warda | Scene | The table in the wheat, Sunday couscous |
| 5 | Saïda OXO | Street collage | Cut paper, 4 flat colours, "9ARMECH!" |

Hooks, captions and the plan of what to post when: `STRATEGIE.md`.

## How it works

The product is never drawn again. Its outline comes from the photo (SAM 2.1), a real shape is built behind it in Blender (can, bag, lid), and the pixels of the photo are projected on that shape. So the label stays true, and the light, the shadows and the reflections are really those of the new scene.

    W=work_folder                                               # not in the repository
    SAM=sam_folder python cut.py $W                             # 1. outline and place of the product
    python3 before.py $W lama.onnx                              # 2. "before": the photo as it is, only the empty edges are filled
    python3 after.py $W harissa 100 72 $W/harissa_after.png     # 3. "after" in 3D, about 90 s. SPLIT=1 for boga and oxo: NAME_split.png
    node slides.mjs $W snaker.svg $W/posts                      # 4. the words: 5 slides and 5 full posts
    FILM=0-67 python3 after.py $W harissa 67 8 $W/film/harissa  # 5. the reel: 68 images for harissa, 51 (0-50) for the others, about 6 s each
    node film.mjs $W snaker.svg $W/parts; python3 sound.py $W/sound.wav; python3 edit.py $W $W/sound.wav $W/reel.mp4
    node site.mjs $W $W/avant_apres.html                        # 6. the slider for the site

Needs `pip install bpy opencv-python onnxruntime`, Playwright, ffmpeg, fluidsynth. The logo is `snaker/public/favicon.svg` on `main`.

**A new product:** put its photo in `$W/src`, add one line in the table `P` of `cut.py` (box around the product, height and place in the post), one function in `after.py` for its scene, one line in `slides.mjs`.

## Rights

- The brands did not order this: every image says **CONCEPT**, and the caption too. If a brand asks to take it down, take it down.
- The "before" photos come from Open Food Facts (CC BY-SA 3.0): the credit stays in the caption. Better: take the same photos with our own phone and run it again.
- Photos and finished images are never committed (public repository).
- Sound: our own music, recordings under CC0. Font added here: Chango (OFL).
