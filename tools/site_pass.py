#!/usr/bin/env python3
"""Final pass over every public page (run LAST, after seo_pass.py, build_style_pages.py and blog_archives.py, before
generate-sitemap.sh). Idempotent, writes a file only when its text changes. It keeps the fixes of 2026-12-24 in place
whatever a builder or a copied template page writes:

  versions  the ?v= of style.min.css and site.min.js on every page and in the sw.js precache list (CSS_V and JS_V below).
  grids     no fade-in on the big card grids.
No em dashes. Nothing is pushed."""
import glob
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

# Raise after `make css` or `make js` changed the minified file, together with CACHE in sw.js.
CSS_V = 90
JS_V = 5

SKIP = ("node_modules/", "tools/", "marketing-video/", "posts-src/", "docs/", "shadowrealm-shots/")


def versions(t):
    t = re.sub(r"style\.min\.css\?v=\d+", f"style.min.css?v={CSS_V}", t)
    return re.sub(r"site\.min\.js\?v=\d+", f"site.min.js?v={JS_V}", t)


def grids(t):
    return re.sub(r'class="(ip-grid|games-grid) fade-in"', r'class="\1"', t)


def page(path, t):
    return grids(versions(t))


def main():
    n = 0
    for path in ["sw.js"] + sorted(f for f in glob.glob("**/*.html", recursive=True) if not f.startswith(SKIP)):
        with open(path, encoding="utf-8", newline="") as f:
            o = f.read()
        t = versions(o) if path == "sw.js" else page(path, o)
        if t != o:
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(t)
            n += 1
    print(f"site pass: {n} files changed")


if __name__ == "__main__":
    main()
