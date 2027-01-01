#!/usr/bin/env python3
"""Final pass over every public page (run LAST, after seo_pass.py, build_style_pages.py and blog_archives.py, before
generate-sitemap.sh). Idempotent, writes a file only when its text changes. It keeps the fixes of 2026-12-24 in place
whatever a builder or a copied template page writes:

  versions  the ?v= of style.min.css and site.min.js (a hash of each file) on every page and in sw.js, and CACHE there.
  menu      the header menu (MENU below), so a new menu item is one line here.
  grids     no fade-in on the big card grids.
  play      a Play referrer on every link to an app on Google Play, by page type (game, pack, hub, style, blog), so the
            Play Console acquisition report shows installs from the site. The JSON-LD urls stay clean.
  video     every YouTube iframe becomes a click-to-load still (ip_common.yt_lite, stills from build_media.py).
  speed     site.min.js deferred, no inline rule that hides .fade-in content before the script runs, blog banners eager.
  images    small WebP game icons, portrait screenshots with srcset, small book squares (files from build_media.py).
  logos     no "no company logos" wording on packs that redraw popular apps (own_drawings.py).
No em dashes. Nothing is pushed."""
import glob
import hashlib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ip_common  # noqa: E402
import own_drawings  # noqa: E402


def file_hash(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()[:8]


# The versions come from the files themselves, so nothing is bumped by hand: run `make css js`, then this script.
CSS_V = file_hash("style.min.css")
JS_V = file_hash("site.min.js")

SKIP = ("node_modules/", "tools/", "marketing-video/", "posts-src/", "docs/", "shadowrealm-shots/")


def versions(t):
    t = re.sub(r"style\.min\.css\?v=\w+", f"style.min.css?v={CSS_V}", t)
    t = re.sub(r"site\.min\.js\?v=\w+", f"site.min.js?v={JS_V}", t)
    # only sw.js has this line: a new cache name drops the old offline copies
    return re.sub(r"const CACHE = '[^']*'", f"const CACHE = 'mortek-{CSS_V}-{JS_V}'", t)


MENU = [("games-and-apps.html", "Games"), ("icon-packs.html", "Icon packs"), ("blog.html", "Blog"), ("books.html", "Books"), ("music.html", "Music"), ("about.html", "About")]


def menu(path, t):
    """The header menu, the same on every page. The Visualizer is a button beside it on wide screens (.vis-btn) and the
    last item of the menu on phones (.nav-vis)."""
    m = re.search(r'<nav aria-label="Main navigation">.*?</nav>', t, re.S)
    if not m:
        return t
    prefix = "../" * path.count("/")
    active = re.search(r'href="(?:\.\./)*([^"]+)" class="active"', m.group(0))
    active = "icon-packs.html" if path.endswith(("-icon-pack.html", "icon-packs.html")) and "/" not in path and not path.startswith("blog") else active and active.group(1)
    links = "".join(f'    <a href="{prefix}{h}"{" class=" + chr(34) + "active" + chr(34) if h == active else ""}>{label}</a>\n' for h, label in MENU)
    return t[: m.start()] + f'<nav aria-label="Main navigation">\n{links}    <a href="{prefix}music_visualizer.html" class="nav-vis">Visualizer</a>\n  </nav>' + t[m.end():]


def grids(t):
    return re.sub(r'class="(ip-grid|games-grid) fade-in"', r'class="\1"', t)


def page_type(path):
    if path.startswith("blog"):
        return "blog"
    if path.endswith("-icon-pack.html"):
        return "pack"
    if path in ("icon-packs.html", "games-and-apps.html"):
        return "hub"
    if path.endswith("-icon-packs.html"):
        return "style"
    if path == "index.html":
        return "home"
    return "game" if "/" not in path else "other"


def play(path, t):
    kind = page_type(path)
    ref = f"&amp;referrer=utm_source%3Dmortek.github.io%26utm_medium%3D{kind}%26utm_campaign%3Dsite_{kind}"
    return re.sub(r'(href="https://play\.google\.com/store/apps/details\?id=[A-Za-z0-9_.]+)(?:&(?:amp;)?referrer=[^"&]*)?(?=["&])', lambda m: m.group(1) + ref, t)


def video(path, t):
    prefix = "../" * path.count("/")

    def lite(embed, title, at):
        poster = ip_common.yt_poster(embed)
        if not os.path.exists(poster):
            raise SystemExit(f"{path}: {poster} is missing, run tools/build_media.py first")
        return ip_common.yt_lite(embed, title, prefix, tall=t[:at].endswith('<div class="yt-tall">'))

    # an existing block is written again too: seo_pass.py changes only the id inside data-embed
    return re.sub(r'<iframe src="(https://www\.youtube(?:-nocookie)?\.com/embed/[^"]+)" title="([^"]*)"[^>]*></iframe>'
                  r'|<a class="yt-lite" [^>]*?data-embed="([^"]+)" data-title="([^"]*)".*?</a>',
                  lambda m: lite(m.group(1) or m.group(3), m.group(2) if m.group(1) else m.group(4), m.start()), t, flags=re.S)


def speed(t):
    t = re.sub(r'<script src="((?:\.\./|/)*site\.min\.js)', r'<script defer src="\1', t)
    t = t.replace(".fade-in{opacity:0}", "")
    # a late web font reflowed the page (layout shift): use it only when it is there in time
    t = t.replace("font-display:swap", "font-display:optional")
    # related cards follow an h2, so their titles are h3 (heading order)
    t = re.sub(r'(class="related-card">(?:(?!</a>).)*?)<h4>((?:(?!</h4>).)*)</h4>', r"\1<h3>\2</h3>", t, flags=re.S)
    # the pack banner is the largest picture above the fold: load it first
    t = re.sub(r'(<img [^>]*feature banner"[^>]*?) loading="lazy"', r'\1 fetchpriority="high"', t, count=1)
    return re.sub(r'(<div class="article-banner">(?:(?!</div>).)*?<img (?:(?!</div>)[^>])*?) loading="lazy"', r'\1 fetchpriority="high"', t, count=1, flags=re.S)


def images(t):
    def tag(m):
        s = m.group(0)
        s = re.sub(r'(src="[^"]*/app_icon(?:_v\d+)?)\.png"', r'\1-240.webp"', s)
        if 'width="256"' in s:
            s = s.replace(' 1000x1000.webp"', ' 1000x1000-256.webp"')
        shot = re.search(r' src="(apps/[^"/]+/screenshots/\d+)\.webp"', s)
        if shot and "srcset" not in s:
            stem = shot.group(1)
            w, h = (int(re.search(rf'{k}="(\d+)"', s).group(1)) for k in ("width", "height"))
            sizes = [x for x in (360, 540) if os.path.exists(stem.replace("%20", " ") + f"-{x}.webp")]
            if h > w and sizes:
                full = 720 if 540 in sizes else 540
                srcset = ", ".join([f"{stem}-{x}.webp {x}w" for x in sizes] + [f"{stem}.webp {full}w"])
                # .screenshot-slider shows them 400 px high, 320 px on phones
                s = s.replace(shot.group(0), f'{shot.group(0)} srcset="{srcset}" sizes="(max-width:640px) {round(320 * w / h)}px, {round(400 * w / h)}px"')
        return s

    return re.sub(r"<img [^>]*>", tag, t)


def page(path, t):
    return own_drawings.apply(images(speed(video(path, play(path, grids(menu(path, versions(t))))))))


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
