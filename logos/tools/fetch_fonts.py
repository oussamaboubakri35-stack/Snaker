#!/usr/bin/env python3
"""Download the (SIL Open Font License) Google Fonts the logos use into assets/fonts/."""
import os
import re
import urllib.request

DEST = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "fonts")
FONTS = {
    "ArchivoBlack.ttf": "Archivo+Black", "ReemKufi-Bold.ttf": "Reem+Kufi:wght@700",
    "DMSerifDisplay.ttf": "DM+Serif+Display", "Inter-Medium.ttf": "Inter:wght@500",
    "Inter-SemiBold.ttf": "Inter:wght@600", "SpaceGrotesk-Bold.ttf": "Space+Grotesk:wght@700",
    "Unbounded-ExtraBold.ttf": "Unbounded:wght@800", "Amiri-Bold.ttf": "Amiri:wght@700",
}


def get(url):
    # without a browser user agent the API serves plain TrueType files
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "font-fetch"}), timeout=60) as r:
        return r.read()


def main():
    os.makedirs(DEST, exist_ok=True)
    for name, fam in FONTS.items():
        path = os.path.join(DEST, name)
        if os.path.exists(path):
            continue
        urls = re.findall(r"url\((https://[^)]+\.ttf)\)", get(f"https://fonts.googleapis.com/css2?family={fam}").decode())
        if not urls:
            raise SystemExit(f"no TTF for {fam}")
        with open(path, "wb") as fh:
            fh.write(get(urls[-1]))
        print("fetched", name)


if __name__ == "__main__":
    main()
