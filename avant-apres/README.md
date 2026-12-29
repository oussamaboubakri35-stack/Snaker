# 9bal | Ba3d: known brands, before and after

A carousel of 5 slides and 5 full posts. Every slide is cut in two: on the left a phone photo, on the right the same product, **at exactly the same place**, in a photo that looks like a real campaign.

The user chose font 1 (nearest to the label) for all five, with the words used like in the reference carousel: one giant word behind the product, one short line in a label or leaning, a note with an arrow, at most one handwritten word, three small texts at the bottom.

| # | Product | Giant word | Small words | Font | Others that were shown |
|---|---|---|---|---|---|
| 1 | Nike Air Max 90 | HWA. (split slide: NAFS ESSABBAT. / DENYA O5RA.) | 3AL, SA9EK MA TMESSECH EL ARDH. | Jost black italic, narrow | Archivo italic, League Gothic |
| 2 | 7UP | berda. | bel théli, bel 9ares! | Exo 2 black italic | Kanit italic, Changa One italic |
| 3 | Red Bull | Tayer. | EL 9AHWA MA KFETCH? | Jost bold, painted on the wall | Jost spaced capitals, Bebas Neue |
| 4 | Nutella | sbe7 | el 5ir! (Kaushan), el le9ma lowla. | Urbanist black, first letter black and the rest red | Outfit, Caprasimo |
| 5 | Heinz | LÉÉÉ. | BLA BIH? | Amaranth bold | Alegreya Sans, Alfa Slab One |

Hooks, captions and the plan of what to post when: `STRATEGIE.md`.

## How it works

The product is never invented. Its outline comes from the phone photo (SAM 2.1), a photo is made around it (FLUX.2 klein 4B, Apache 2.0, on the processor, no credits), then **the true label is put back** so that every letter is right, with the light and the water drops of the new photo.

    W=work_folder; A=folder_of_jobs.json                        # not in the repository
    SAM=sam_folder python cut.py $W nike                        # 1. outline and place of the product. Then put it on plain grey: NAME_cut.png is the reference of the prompt
    KLEIN=klein_folder python photo.py $A/jobs.json nike:7      # 2. a small draft, about 90 s. Change the number (seed) until it is right
    python3 align.py $W nike $A/out/nike_7.png 1.25 .49 .53     # 3. the phone photo goes on top of the draft (zoom, centre). Jar found at the wrong place: TURN=6 SIZES=.7-1.2
    SAM=sam_folder python merge.py $W nike label=0,0,.001,.001     # 4. true label back, same outline in both halves
    KLEIN=klein_folder python photo.py $A/jobs.json b_nike f_nike  # 5. b_: the phone photo completed to the edges. f_: the picture again, larger and with more detail
    python3 complete.py $W nike $A/out/b_nike_7.png             # 6. the full "before"
    python3 finish.py $W nike $A/out/f_nike_8.png 0 .40,.845,.27,.055,.55   # 7. sharp letters, soft shadow on the ground, fine grain
    node slides.mjs $W snaker.svg $W/posts --choix              # 8. three fonts for each product: send them and wait for the answer
    node slides.mjs $W snaker.svg $W/posts nike=1 7up=1 redbull=1 nutella=1 heinz=1     # 9. then the 5 slides and 5 full posts

Values used in step 4: `nike label=0,0,.001,.001` then `patch.py` for the AIR MAX badge (again with `after` when step 7 is done), `7up front=.6 hold=.24,.9 beads=.8`, `redbull hold=.2,.85 not=-.05,.665,.17,.865`, `nutella front=.83 hold=.4,.9 label=-.03,.432,1.03,.88 drops=0`, `heinz front=.72 hold=.1,.7 label=.13,.075,.87,.60 drops=0`. Read every letter of the label at full size before sending: the model likes to invent small letters.

The prompts that worked are in `jobs.json` here. Needs `pip install torch diffusers transformers accelerate opencv-python`, Playwright, 16 GB of memory. The logo is `snaker/public/favicon.svg` on `main`.

**Rule for the words:** the font comes from the lettering of the product, and the user chooses it before the final images. The word stands in the scene (behind the product, or painted on the wall with `mix-blend-mode:multiply`), it is not stuck on top.

`before.py`, `after.py`, `film.mjs`, `edit.py` and `sound.py` are the first version (Tunisian products, 3D in Blender). It was refused: it looked like 3D. They stay for the reel.

## The slider of the site

Section `#avant-apres` of the repository `personel-web-site`. The visitor pulls the line over the five products. The pictures (the plain photo is moved like the product in the post, so nothing jumps under the line):

    node slides.mjs $W snaker.svg $W/site nike=1 7up=1 redbull=1 nutella=1 heinz=1 --site
    python3 site.py $W SITE_FOLDER/assets/avant-apres

The names of the photographers and the licences are shown under the slider: keep them there.

## The reel (18 s, 9:16)

Same phone photo, the camera clicks, a line passes from right to left, and the campaign photo comes alive. The sound does the same: far away before, open after.

| Beats (138 a minute) | What we see | Words |
|---|---|---|
| 0 to 8 | Nike. The line comes, goes back, then passes. The shoe rises, dust drifts | NAFS ESSABBAT. / DENYA O5RA. |
| 8 to 14 | 7UP. Vapour, water running down the can | berda. bel théli, bel 9ares! |
| 14 to 21 | Red Bull. The camera goes to the right and **the shadow of the can opens its wings** | EL 9AHWA MA KFETCH? / Tayer. |
| 21 to 27 | Nutella. The sun comes in, the shadow of a branch moves | sbe7 el 5ir! |
| 27 to 36 | Heinz. The bottle goes away, silence, then it lands on the beat with the salt | BLA BIH? / LÉÉÉ. |
| 36 to 42 | The phone again, over an **empty** table: your product goes here. It leads back to the first image | W PRODUITEK ENTI? AB3ATH TASWIRTOU FEL DM |

Nothing is 3D: the product is cut out and moves alone in front of the empty scene, the scene is bent by its depth so near things move more, and only the dust and the vapour of a small AI video are added to the sharp photo. Letters and products never melt. Do not use that video as it is: it put thick smoke everywhere and a hand on the toast.

Copy `jobs_reel.json` to `$W` first. Check at the end: 548 frames, no frame stuck, every word at real size.

    node reel.mjs snaker.svg $W/parts                                     # 1. words and phone, in the fonts of the products
    python3 tall.py $W in nike 7up redbull nutella heinz                  # 2. grey where something must be filled
    KLEIN=klein_folder python photo.py $W/jobs_reel.json nike 7up redbull nutella heinz table     # 3. tall scenes without the product, about 4 minutes each. table = the phone photo without the jar, saved as table_before.png
    python3 tall.py $W out nike=$W/out/nike_7.png ...                     # 4. the real photo goes back on top
    DEPTH=depth_folder python tall.py $W depth nike 7up redbull nutella heinz
    MODELS=dir python move.py $W jobs_reel.json words && MODELS=dir python move.py $W jobs_reel.json nike heinz     # 5. what moves: the dust of Nike, and white vapour on red, used lightly (about 30%) for Heinz and 7UP
    python3 reel_sound.py $W $W/sound.wav && python3 reel.py $W $W/sound.wav out/reel_9bal_ba3d.mp4       # 6. sound, film. Quick look: add 1.3,7.9,14.1 at the end

## Rights

- The brands did not order this: every image says **CONCEPT**, and the caption too. If a brand asks to take it down, take it down. Never use it in a paid ad.
- "Before" photos: Nike by Christian H. on Flickr (CC BY 2.0), the others from Open Food Facts (CC BY-SA 3.0): the credit stays in the caption. Better: take the same photos with our own phone and run it again.
- The scenes are made with AI: say so in the caption and switch on the "AI" label on Instagram.
- Photos and finished images are never committed (public repository).
- Fonts here: Archivo, Jost, League Gothic, Exo 2, Kanit, Changa One, Bebas Neue, Urbanist, Outfit, Caprasimo, Amaranth, Alegreya Sans, Alfa Slab One, Montserrat, Kaushan Script, Chango (all OFL).
