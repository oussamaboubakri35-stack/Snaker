---
name: snaker-posts
description: How Snaker makes static Instagram posts and carousels (product ads, food, sneakers, cars, players, promos). Use whenever the user asks for a post, poster, flyer, ad visual, carousel or "taswira" for Snaker or a client, or asks which style to use. Propose the style and the plan first, then make it.
---

# Snaker posts

The style numbers match `styles.png` in this folder. Learned from a 13-slide carousel the user likes
(@nidzzify, instagram.com/p/DhAmcmqozde, seen December 2026). It is a reference for method, not something to copy.

## Always start with a proposal

Do not design straight away. Answer first, in Tunisian Derja with Latin letters, short:

1. **Style:** one recommended number and name, and why it fits this product. One alternative.
2. **Idea:** one sentence saying what we see. One idea only.
3. **Text on the image:** the exact words (big word, small line, offer or contact).
4. **How we make it:** 3 to 5 steps, with the tool for each.
5. **What is needed from them:** product photo, logo, price, phone. Only what is really missing.

Send `styles.png` when they hesitate. Make the post once they say ok. If they already gave a style and the
content, skip the proposal and make it.

## The 7 styles

| # | Name | Good for | What makes it work |
|---|---|---|---|
| 1 | **Scene**: product at home in nature | Coffee, juice, oil, cosmetics | Product on wood or stone at sunset. Blurred field behind, ingredients around it, one blurred object close to the camera. Little text. |
| 2 | **Giant**: product bigger than a city | Fast food, delivery, promo | Product towers over a city at dusk, dramatic sky. Map pins or a light ring for delivery. Offer in a colored label, contact bar at the bottom. |
| 3 | **Fusion**: two things become one | Launch, special edition, local pride | Product melts into a monument or place along one clean edge. The two halves share the same curve and the same light. |
| 4 | **Big word behind** | Sneakers, cars, streetwear, tech | One huge word across the width, product in front hiding part of it, word fading at the bottom. |
| 5 | **Island**: floating world | Drinks, perfume, travel | Product stands on a floating rock in the clouds, with a splash or a tree. Brand name large, partly behind the product. |
| 6 | **Player poster** | Athletes, artists, barbers, coaches | Same person three times: huge one-color face, faded profile, small full-color action shot. Ghost number, name in two contrasting fonts. |
| 7 | **Street collage** | Sport, music, youth brands | Cut-paper shapes in 4 flat colors, person or product cut out with 2 or 3 offset colored outlines, bubble lettering, paint splashes, grain. |

Style 4 has three moods: **jungle** (saturated scene, product hanging, reflection in water), **night glow** (dark blurred
shop, light coming out of the box), **one color** (everything in one hue, second view of the product behind, text block and 2 small photos below).

### Which one for which client

| Client | First choice | Second |
|---|---|---|
| Rimontada (fast food) | 2 Giant | 3 Fusion |
| NEXT EDGE (streetwear) | 4 Big word, night glow | 7 Collage |
| Medina Roast (coffee) | 1 Scene | 3 Fusion with a medina door |
| Fade District (barber) | 6 Player poster | 4 one color |
| Sahel Athletic (sport) | 6 Player poster | 7 Collage |

## Rules seen in almost every slide

- **Size:** 1080 × 1350 (4:5). Export at 2x when possible.
- **One hero**, centered or slightly tilted, about half of the image. Everything else is quieter.
- **Text zones:** headline in the top third, contact or credits in the bottom tenth, nothing important in the outer 5%.
- **Depth in 3 layers:** blurred object in front, sharp product, blurred background. The word sits between product and background.
- **Same light everywhere:** choose where the light comes from, then match highlights, shadow direction and color on every cut-out. Always a contact shadow under the product.
- **Colors come from the product:** 2 or 3 colors, one strong contrast. Warm product on a dark or cool background, or the opposite.
- **Type:** one very heavy condensed or wide font for the big word, one simple sans for details, at most one script word as an accent.
- **Finish:** light grain, slightly darker edges, one color grade over everything so the cut-outs belong together.

Mistakes in the reference, to avoid: spelling errors ("Delievery", "Design ny"), a paragraph too small to read on a
phone, a watermark across the food, placeholder phone numbers left in.

## Fonts: from the product, chosen by the user

Rule of the user (28 December 2026), for every post with a product:

1. Look at the lettering on the product: leaning or straight, narrow or wide, round or sharp, capitals or small letters, colours.
2. Find 3 free fonts. Number 1 is the nearest to the label. Same family, not a copy of the logo.
3. Put each one on the real picture, numbered 1 2 3, and send them. **No final image before the user has chosen.**

Already looked up: Nike and Red Bull = Futura (Jost, narrow and leaning for Nike), 7UP = Exo 2 black italic in small letters,
Nutella = Urbanist black in small letters, first letter black and the rest red, Heinz = Amaranth bold. `avant-apres/slides.mjs --choix` makes the pictures.

### How the words are used (the user asked for exactly this)

Never one line of medium text floating above the product. In the reference the text is built in levels:

1. **One giant word**, across the whole width, behind the product. The product hides a part of it, but every letter stays readable: no hanging letter (y, g, p) behind the product.
2. **One short line** above or below it: in a coloured label, or small and leaning in the same font.
3. **A small note** of 2 lines with a hand-drawn arrow, pointing at the product.
4. **At most one handwritten word** (Kaushan Script) that touches the giant word.
5. **Three small texts at the bottom:** product, DESIGN BY SNAKER, CONCEPT (Montserrat).

The giant word belongs to the picture: painted on the wall (multiply), or melting into the air at the bottom. Example: `avant-apres/slides.mjs`.

## Free fonts that give the same feel

- Heavy condensed: Anton (already in `snaker-reel/assets/fonts/`), Bebas Neue
- Heavy wide italic: Archivo at maximum width, black italic
- Details: Poppins, Montserrat
- Script accent: Kaushan Script, Yellowtail
- Bubble: Chango

## How to build it

1. **Product.** Best: a real photo from the client, sharp, on a plain background. Otherwise model it in Blender (see `snaker-reel/tools/build_scene.py`). Never invent a client's real product: ask for the photo.
2. **Background.** Blender for scenes with controlled light. An image generator if one is connected and the user agrees to the cost. Or a photo they have the rights to.
3. **Cut-out and compositing.** Python with OpenCV and Pillow: mask, contact shadow, edge light, color match, front blur.
4. **Text and logo.** HTML and SVG rendered with Playwright, so it stays sharp and correct. Never let an image generator write the text or draw the logo.
5. **Check.** View it at full size and at 150 px wide. Read every word. Check the price, phone and logo against what the client sent.
6. **Deliver.** PNG, plus the layers when asked.

Snaker's own signature on portfolio posts, bottom line, small capitals: `CLIENT` · `DESIGN BY SNAKER` · `TYPE OF WORK`.

## Carousel structure

1. **Cover:** a joke or a strong sentence designers recognize themselves in. No product yet.
2. **8 to 11 works,** one per slide, a different style and color each time, the strongest first.
3. **Last slide:** one action only (follow, or comment a word), with a funny face or our snake.

The caption repeats the action in its first line. In the reference it was "COMMENT 'ALSO ME' to get FREE PSD FILES": 7,749 likes
and 308 comments nine days after posting. Six of the 12 comments that were visible used the keyword. Only promise a file that already exists.

## Limits

- Other brands' logos and products (Nike, Coca-Cola…) and photos of known people need permission. For a portfolio, prefer our own clients or invented brands, and say "concept".
- Take the method, never the exact layout, photo or text of someone else's post.
