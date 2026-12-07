#!/usr/bin/env python3
"""Add or remove the noindex tag on the icon pack pages in place, without rebuilding them.

A page that still shows the 'Coming soon on Google Play' badge gets <meta name="robots" content="noindex,follow">,
a page with the Play link loses it. Same rule as set_robots() in build_icon_pack_pages.py.
Run: python3 -I tools/set_pack_noindex.py   (then bash generate-sitemap.sh)
"""
import glob
import os

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAG = '<meta name="robots" content="noindex,follow">'
changed = 0
for path in sorted(glob.glob(os.path.join(SITE, "*-icon-pack.html"))):
    with open(path, encoding="utf-8") as f:
        old = f.read()
    new = old.replace(TAG + "\n", "")
    if "Coming soon on Google Play" in new:
        new = new.replace('<meta name="theme-color"', TAG + '\n<meta name="theme-color"', 1)
    if new != old:
        with open(path, "w", encoding="utf-8") as f:
            f.write(new)
        changed += 1
        print(("noindex " if TAG in new else "indexable ") + os.path.basename(path))
print(f"{changed} pages changed")
