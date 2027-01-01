#!/usr/bin/env python3
"""Current art of every icon pack page: app icon, banner, store screenshots and live wallpapers.

Run: python3 -I tools/build_pack_media.py [pack ...]     (idempotent; needs ffmpeg only when a live wallpaper changed)
Order: after build_icon_pack_pages.py, enhance_pack_pages.py and seo_pass.py, before site_pass.py.

Sources in the icon pack repo (default ~/Projects/mortek-icon-packs, override with ICONPACKS_REPO):
  packs/<p>/store/icon_512.png, out/screenshots_v2/<p>/en/*.png, packs/<p>/wallpapers/live/live_0N_{h264.mp4,poster.webp}
Output in apps/icon-packs/<p>/: every file has a hash of its source in the name (icon-1a2b3c4d.webp, shots/hero-...,
wp/live-1-....mp4), so new art always gets a new URL and no browser or service worker cache shows the old art.
tools/pack_media.json says which file belongs to which source; a file is only made again when its source changed.
Without the icon pack repo the pages are written from pack_media.json.

icon.webp and banner.webp (fixed names, used by the blog posts and the home page) are overwritten with the same art.
The older shots/<slot>-540.webp and wp/NN.webp stay: blog posts show them.
Also points the pack cards of icon-packs.html and the style pages, and the similar packs on every pack page, at the current icons. No em dashes.
"""
import glob
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys

from PIL import Image, ImageChops, ImageStat

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ip_common  # noqa: E402

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.environ.get("ICONPACKS_REPO", os.path.expanduser("~/Projects/mortek-icon-packs"))
MANIFEST = "tools/pack_media.json"
DOMAIN = "https://mortek.github.io"
SHOT_W, SHOT_H = 480, 853
WALL_W, WALL_H = 288, 622

# slot, source, alt text part, name of the same shot in the older file set
SHOTS = [
    ("hero", "01_hero", "the pack name over a scatter of its icons", "home"),
    ("wall", "02_icon_wall", "a wall of the pack's icons", "preview"),
    ("screen", "03_every_app", "rows of the pack's icons in a framed panel", "before-after"),
    ("craft", "04_craft", "a close look at how the icons are drawn", "drawer"),
    ("colours", "05_colours", "the colour variants of the pack", "folder"),
    ("wallpapers", "08_wallpapers", "the matching wallpapers and live wallpapers", "wallpapers"),
    ("search", "06_search", "the search tab to find any icon in the set", "apply"),
    ("request", "07_request", "the Request tab for icons that are still missing", "request"),
]
os.chdir(SITE)
media = json.load(open(MANIFEST, encoding="utf-8")) if os.path.exists(MANIFEST) else {}


def rd(p):
    return open(p, encoding="utf-8").read()


def sha(path):
    return hashlib.sha1(open(path, "rb").read()).hexdigest()[:8]


def same_picture(a, b):
    """True when two image files show the same picture (one is a small copy of the other)."""
    x, y = (Image.open(f).convert("RGB").resize((90, 160)) for f in (a, b))
    return sum(ImageStat.Stat(ImageChops.difference(x, y)).mean) / 3 < 3


def item(pack, key, src, stem, ext, make, old=None):
    """Keep, adopt (`old`: an existing file that already shows this source) or make the file of one source."""
    have = media.setdefault(pack, {})
    if not os.path.exists(src):
        if key not in have:
            print(f"  {pack}: no source for {key}")
        return
    h, base = sha(src), f"apps/icon-packs/{pack}/"
    if key in have and have[key]["src"] == h and os.path.exists(base + have[key]["file"]):
        return
    # adopt only for a source seen for the first time: changed art must get a new URL, even when it looks much the same
    if old and key not in have and os.path.exists(base + old) and same_picture(src, base + old):
        have[key] = {"file": old, "src": h}
        return
    name = f"{stem}-{h}.{ext}"
    os.makedirs(os.path.dirname(base + name), exist_ok=True)
    make(src, base + name)
    before = have.get(key, {}).get("file", "")
    if re.search(r"-[0-9a-f]{8}\.\w+$", before) and before != name and os.path.exists(base + before):
        os.remove(base + before)
    have[key] = {"file": name, "src": h}


def webp(w, h, q):
    def make(src, dst):
        Image.open(src).convert("RGB").resize((w, h), Image.LANCZOS).save(dst, "WEBP", quality=q, method=6)
    return make


def wall_banner(src, dst):
    """1024x500 cut from the icon wall screenshot, below its caption: only the current icons, no text."""
    im = Image.open(src).convert("RGB")
    k = im.width / 1080
    im.crop((0, round(900 * k), im.width, round(1427 * k))).resize((1024, 500), Image.LANCZOS).save(dst, "WEBP", quality=74, method=6)


def video(src, dst):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-an", "-vf", f"scale={WALL_W}:{WALL_H}", "-c:v", "libx264", "-preset", "slow",
                    "-crf", "32", "-pix_fmt", "yuv420p", "-threads", "4", "-movflags", "+faststart", dst], check=True, stdin=subprocess.DEVNULL)


def build(pack):
    k = f"{REPO}/packs/{pack}"
    shots = f"{REPO}/out/screenshots_v2/{pack}/en"
    v2 = pack in ip_common.SHOTS_V2_PACKS  # only these packs can have a current picture under an old name
    item(pack, "icon", f"{k}/store/icon_512.png", "icon", "webp", webp(256, 256, 85), old="icon.webp")
    if pack not in ip_common.BIG_PACKS:  # waves 7 and 8 have a current feature graphic, the others get the icon wall
        item(pack, "banner", f"{shots}/02_icon_wall.png", "banner", "webp", wall_banner)
    for slot, src, _, old in SHOTS:
        ext = "png" if os.path.exists(f"{shots}/{src}.png") else "jpg"
        item(pack, f"shot-{slot}", f"{shots}/{src}.{ext}", f"shots/{slot}", "webp", webp(SHOT_W, SHOT_H, 67), old=f"shots/{old}-540.webp" if v2 else None)
    for n in (1, 2, 3):
        item(pack, f"live-{n}", f"{k}/wallpapers/live/live_0{n}_h264.mp4", f"wp/live-{n}", "mp4", video)
        item(pack, f"poster-{n}", f"{k}/wallpapers/live/live_0{n}_poster.webp", f"wp/live-{n}", "webp", webp(WALL_W, WALL_H, 70))
    for key in ("icon", "banner"):
        f = media[pack].get(key, {}).get("file")
        if f and f != f"{key}.webp":
            shutil.copyfile(f"apps/icon-packs/{pack}/{f}", f"apps/icon-packs/{pack}/{key}.webp")


def gallery(pack, title):
    imgs = []
    for i, (slot, _, alt, _) in enumerate(SHOTS):
        f = media[pack].get(f"shot-{slot}")
        if f:
            w, h = (540, 960) if f["file"].endswith("-540.webp") else (SHOT_W, SHOT_H)
            imgs.append(f'      <img src="apps/icon-packs/{pack}/{f["file"]}" alt="{title}, {html.escape(alt, quote=True)}" width="{w}" height="{h}" loading="lazy" decoding="async">')
    return ('  <section class="ip-gallery-wrap fade-in" aria-label="App screenshots">\n    <h2>Screenshots</h2>\n    <div class="ip-gallery">\n'
            + "\n".join(imgs) + "\n    </div>\n  </section>\n") if imgs else ""


def wallpapers(pack, title):
    m = media[pack]
    rows = [f'      <div class="ip-live" data-live="apps/icon-packs/{pack}/{m[f"live-{n}"]["file"]}"><img src="apps/icon-packs/{pack}/{m[f"poster-{n}"]["file"]}" '
            f'alt="{title} live wallpaper {n}" width="{WALL_W}" height="{WALL_H}" loading="lazy" decoding="async"></div>'
            for n in (1, 2, 3) if f"live-{n}" in m and f"poster-{n}" in m]
    if len(rows) != 3:
        return ""
    return ('  <section class="ip-wallpapers fade-in" aria-label="Wallpapers and live wallpapers">\n    <h2>3 wallpapers and 3 live wallpapers</h2>\n'
            '    <p>Each wallpaper is made to go with the icons and comes as a still picture and as a live wallpaper that moves. '
            'Set one for the home screen, the lock screen or both, straight from the app.</p>\n'
            '    <div class="ip-live-row">\n' + "\n".join(rows) + "\n    </div>\n  </section>\n")


FEATURE = re.compile(r"<strong>(?:Matching wallpapers|12 matching wallpapers|3 premium and 3 live wallpapers)</strong>\n(\s*)<p>.*?</p>")
FEATURE_NEW = "<strong>3 wallpapers and 3 live wallpapers</strong>\n%s<p>Made to go with the icons: set one for the home screen, the lock screen or both from inside the app</p>"
SCRIPT = '<script defer src="pack-live.js"></script>\n'


def patch(pack):
    path = f"{pack}-icon-pack.html"
    t = o = rd(path)
    base, m = f"apps/icon-packs/{pack}/", media[pack]
    title = html.escape(ip_common.page_name(t), quote=True)
    for key in ("icon", "banner"):
        if key in m:
            t = re.sub(re.escape(base) + key + r"(?:-[0-9a-f]{8})?\.webp", base + m[key]["file"], t)
    # gallery and wallpapers: replace, or add where the page has none yet
    a, b = t.index("<!-- ip:begin -->\n") + len("<!-- ip:begin -->\n"), t.index("<!-- ip:end -->")
    x = re.sub(r'  <section class="ip-(?:gallery-wrap|wallpapers) fade-in".*?</section>\n+', "", t[a:b], flags=re.S)
    gal, wall = gallery(pack, title), wallpapers(pack, title)
    about = x.index('  <section class="fade-in ip-about">')
    x = (gal + "\n" if gal else "") + x[:about].strip("\n") + "\n\n" + (wall + "\n" if wall else "") + x[about:]
    if wall:
        x = FEATURE.sub(lambda q: FEATURE_NEW % q.group(1), x, count=1)
    t = t[:a] + x + t[b:]
    # structured data
    urls = [f"{DOMAIN}/{base}{m[f'shot-{s}']['file']}" for s, *_ in SHOTS if f"shot-{s}" in m]
    if urls:
        lst = '"screenshot": [\n' + ",\n".join(f'    "{u}"' for u in urls) + "\n  ],"
        if '"screenshot": [' in t:
            t = re.sub(r'"screenshot": \[.*?\],', lambda _: lst, t, count=1, flags=re.S)
        else:
            t = re.sub(r'("image": "[^"]*/icon[^"]*\.webp",)', lambda q: q.group(1) + "\n  " + lst, t, count=1)
    if wall and SCRIPT not in t:
        t = t.replace("</body>", SCRIPT + "</body>", 1)
    if t != o:
        open(path, "w", encoding="utf-8").write(t)
    return t != o


def main():
    pages = sorted(os.path.basename(f)[:-len("-icon-pack.html")] for f in glob.glob("*-icon-pack.html"))
    packs = sys.argv[1:] or pages
    n = 0
    for p in packs:
        build(p)
        json.dump(media, open(MANIFEST, "w", encoding="utf-8"), indent=1, sort_keys=True)
        n += patch(p)
    hubs = 0
    for f in ["icon-packs.html"] + sorted(glob.glob("*-icon-packs.html") + glob.glob("*-icon-pack.html")):
        t = rd(f)
        u = re.sub(r'(<img class="ip-(?:similar-)?icon" src=")apps/icon-packs/([a-z0-9]+)/icon[^"]*\.webp', lambda q: q.group(1) + ip_common.pack_icon(q.group(2)), t)
        if u != t:
            open(f, "w", encoding="utf-8").write(u)
            hubs += 1
    print(f"{len(packs)} packs checked, {n} pages and {hubs} pages with other packs' icons changed")


if __name__ == "__main__":
    main()
