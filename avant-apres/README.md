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

`before.py`, `after.py`, `film.mjs`, `edit.py`, `sound.py` and `site.mjs` are the first version (Tunisian products, 3D in Blender). It was refused: it looked like 3D. They stay for the reel and the slider of the site.

## Rights

- The brands did not order this: every image says **CONCEPT**, and the caption too. If a brand asks to take it down, take it down. Never use it in a paid ad.
- "Before" photos: Nike by Christian H. on Flickr (CC BY 2.0), the others from Open Food Facts (CC BY-SA 3.0): the credit stays in the caption. Better: take the same photos with our own phone and run it again.
- The scenes are made with AI: say so in the caption and switch on the "AI" label on Instagram.
- Photos and finished images are never committed (public repository).
- Fonts here: Archivo, Jost, League Gothic, Exo 2, Kanit, Changa One, Bebas Neue, Urbanist, Outfit, Caprasimo, Amaranth, Alegreya Sans, Alfa Slab One, Montserrat, Kaushan Script, Chango (all OFL).
