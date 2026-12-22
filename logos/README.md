# Logo concepts

Four logos made for the Snaker portfolio. Each folder holds the mark, light and dark
lockups, a stacked version, an app icon and a presentation board, as SVG (text in
outlines) and PNG.

| Folder | Brand | Idea |
| --- | --- | --- |
| `rimontada/` | Rimontada Fast Food (redesign proposal for a real shop) | A heavy R with a crown hidden in the bowl; the red leg is the comeback kick |
| `medina-roast/` | Medina Roast (fictional coffee roaster) | A horseshoe medina door with a coffee bean cut into it |
| `fade-district/` | Fade District (fictional barber studio) | Bars that thin out toward the top: a skin fade |
| `sahel-athletic/` | Sahel Athletic (fictional sports club) | A forward-leaning S cut by one speed line |

These are concepts, not registered trademarks. Check name and mark availability before
any of them is used for a real business.

## Rebuild

    pip install uharfbuzz fonttools      # Node with Playwright renders the PNGs
    python3 tools/fetch_fonts.py
    python3 tools/make_logos.py
