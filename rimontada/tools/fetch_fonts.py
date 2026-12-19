#!/usr/bin/env python3
"""Download the (SIL Open Font License) Google Fonts the tools use into assets/fonts/.

Usage: python3 fetch_fonts.py
"""
import os
import re
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEST = os.path.join(ROOT, "assets", "fonts")

# file name -> css2 family spec
FONTS = {
    "Anton.ttf": "Anton",
    "Oswald-Bold.ttf": "Oswald:wght@700",
    "Lalezar.ttf": "Lalezar",   # Arabic + Latin
}


def get(url):
    # no browser user agent: the API then serves plain TrueType files
    req = urllib.request.Request(url, headers={"User-Agent": "font-fetch"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def main():
    os.makedirs(DEST, exist_ok=True)
    for name, fam in FONTS.items():
        path = os.path.join(DEST, name)
        if os.path.exists(path):
            continue
        css = get(f"https://fonts.googleapis.com/css2?family={fam}").decode()
        urls = re.findall(r"url\((https://[^)]+\.ttf)\)", css)
        if not urls:
            raise SystemExit(f"no TTF for {fam}")
        with open(path, "wb") as fh:  # without a browser UA there is one full file
            fh.write(get(urls[-1]))
        print("fetched", name)


if __name__ == "__main__":
    main()
