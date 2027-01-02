---
name: lettering
description: Draw the strong words of any Snaker work (reel, ad, poster, logo, cover, subtitle, website title) as hand-made looking lettering instead of plain typed text. 24 styles built from free fonts - dancing fat capitals, bubble letters, stickers, pen scripts, half roman half italic serif, arched 3D letters, stamps, very tall posters with a hand-written word over them, techno alphabets, fashion serif. Gives clean vector SVG, one shape per letter, ready to animate. Use it every time a video, design, logo or page needs a title, a brand name, a hook word or "a better font", even when the user only says "el font 5ayeb", "font", "typo", "title", "ktiba" or "logo", and together with product-reel, premium-reel and oussama-skill.
---

# Lettering

The user complained more than once that "the font is always simple", then sent two posts (a folio of custom logos, a list of brand fonts) and asked to work like that from now on. What makes those words strong is not the font file, it is the drawing: letters that touch, cut each other, dance, bend, or mix two voices. `scripts/lettering.py` does this drawing on free fonts.

## Use it

```bash
pip install fonttools uharfbuzz skia-pathops numpy      # once
S=.claude/skills/lettering/scripts/lettering.py
python3 $S list                                          # the styles and what each is for
python3 $S sheet "Maison" sheet.svg                       # the same word in all styles: look at it, then choose
python3 $S tower "SNAKER|studio" out.svg --ink "#06231a" --accent "#fff"
```

`|` starts a new line. Colours: `--ink`, `--paper` (inside of sticker and arch), `--accent`, `--bg`. From Python: `L.make(style, words)` gives `[(path, role)]`, `L.group(layers, x, y, w, h, colours)` places it in a picture.

## Choose the style

| The brand or the moment | Styles |
|---|---|
| snacks, street food, kids, humour | `jump` `brick` `sticker` `bubble` |
| cafe, bakery, syrup, hotel | `soft` `retro` `loop` `duo` |
| beauty, perfume, jewellery, olive oil, fashion | `vogue` `duo` `pen` `sign` `deco` |
| sport, cars, gym, energy | `speed` `tower` `arch` |
| music, clubs, streetwear, podcast | `block` `groove` `poster` `arch` |
| tech, AI, games, studio, app | `orbit` `satellite` `odd` `clean` |
| hook word or reaction over a picture | `marker` `tower` `sticker` `rings` |

- One strong style for the word that matters, one quiet style (`clean`, `odd`, `duo`) for the small words. Never three.
- Make the sheet and look before choosing: a style lives or dies with the letters of that exact word. Show the user two or three when it is for a logo.
- Long sentences stay in a normal font. Lettering is for one to four words.
- The words themselves are professional French or English ("Élan", "Make it move.", "Ouvrez. Respirez."), never Derja in chat spelling: it made good posters look like a Facebook comment.
- French accents and numbers work in all the font styles; `orbit` and `satellite` are our own alphabet: capitals and numbers only, accents are dropped. Read the word again at the size of a phone: in very fat styles some letters close. Arabic letters are not covered.

## Put it in the work

- In a picture, let the word live with the object: big letters behind the product, the hand word in front with a soft shadow. Keep at least the top half of every letter visible and never cover the name on the product.
- In a video, put the SVG in the page inline. Every `<path>` is one letter in reading order (joined scripts are one shape; in `sticker` and `arch` the first path is the border), so letters can fall, stretch or jump one by one on the beat. Set `transform-box: fill-box` to turn a letter around its own centre.
- For a still, open the SVG in Chromium and take the screenshot at double size.
- The result must still respect the taste rules: real light, shadow and material around it, never flat letters on a flat toy.

## Rights

The fonts come from Google Fonts (SIL Open Font License or Apache 2.0): free for paid work, also in logos. They are downloaded on first use into `~/.cache/lettering-fonts`, not stored here. Other fonts seen on Instagram (Veroland, Korca, Rocpar, Working, Sugar...) are sold by their makers: use them only when the user has bought them and sends the file. Learn the way of drawing from other designers, never redraw their logo.

## Add a style

Write one function that returns `[(path, role)]` with a one-line description and add it to `STYLES`. Useful tools already there: `pack` (letters slide until they nearly touch by their real shape), `cut` (thin line where letters overlap), `under` (next line as close as possible), `fat`, `warp`, `turn`, `skew`, `union`, `minus`, `solid`, `spark`. Then test it with a word that has wide and thin letters, a C before an H, a number and an accent.
