#!/usr/bin/env python3
"""Light image files that site_pass.py puts into the pages (run before it after adding a video, a game or a screenshot):

  apps/video-posters/v-<id>.webp        640 px still of every YouTube video or playlist, so no page asks YouTube for anything
                                        before a click (vertical videos 360x640)
  apps/<game>/app_icon*-160.webp, -240  the game icon for the cards (80 px) and the game pages and posts (120 px)
  apps/<game>/screenshots/<n>-360.webp  smaller portrait screenshots, and -540 when the source is wider than that
  blog/img/<game>/banner-360.webp, -720 the game banner for the cards on the home and games pages
  books/.../<title> 1000x1000-256.webp the cover square at the size of the post footer
  shadowrealm-shots/<n>.webp, -640      WebP instead of the PNG files

Existing files are kept, --force rewrites them. Needs the network for new videos only. Nothing is pushed."""
import glob
import io
import json
import os
import re
import sys
import urllib.parse
import urllib.request

from PIL import Image, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ip_common  # noqa: E402

FORCE = "--force" in sys.argv
made = []


def save(im, out, size=None, quality=80):
    if os.path.exists(out) and not FORCE:
        return
    if size:
        im = im.resize(size, Image.LANCZOS)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    im.save(out, "WEBP", quality=quality, method=6)
    made.append(out)


def scaled(src, out, width, quality=80):
    if os.path.exists(out) and not FORCE:
        return
    im = Image.open(src)
    im = im.convert("RGBA" if im.mode in ("RGBA", "LA", "P") else "RGB")
    save(im, out, (width, round(im.height * width / im.width)), quality)


def get(url):
    with urllib.request.urlopen(url, timeout=30) as r:
        return r.read()


def still(video, names):
    for name in names:
        try:
            im = Image.open(io.BytesIO(get(f"https://i.ytimg.com/vi/{video}/{name}.jpg"))).convert("RGB")
        except Exception:
            continue
        if im.width > 120:
            return im
    raise SystemExit(f"no still for video {video}: is it public?")


def posters():
    embeds, tall = set(), set()
    for f in glob.glob("*.html") + glob.glob("blog/*.html"):
        with open(f, encoding="utf-8") as h:
            t = h.read()
        embeds |= set(re.findall(r'(?:<iframe src|data-embed)="(https://www\.youtube(?:-nocookie)?\.com/embed/[^"]+)"', t))
        tall |= set(re.findall(r'<div class="yt-tall"><(?:iframe src|a class="yt-lite"[^>]*? data-embed)="([^"]+)"', t))
    for u in sorted(embeds):
        out = ip_common.yt_poster(u)
        if os.path.exists(out) and not FORCE:
            continue
        video = u.split("/embed/")[1].split("?")[0]
        if video == "videoseries":
            q = urllib.parse.quote("https://www.youtube.com/playlist?list=" + u.split("list=")[1])
            video = json.loads(get("https://www.youtube.com/oembed?format=json&url=" + q))["thumbnail_url"].split("/vi/")[1].split("/")[0]
        if u in tall:
            save(ImageOps.fit(still(video, ["oar2"]), (360, 640), Image.LANCZOS), out, quality=72)
        else:
            save(ImageOps.fit(still(video, ["maxresdefault", "sddefault", "hqdefault"]), (640, 360), Image.LANCZOS), out, quality=72)


def main():
    posters()
    for src in glob.glob("apps/*/app_icon*.png"):
        for w in (160, 240):
            scaled(src, src[:-4] + f"-{w}.webp", w)
    for src in glob.glob("apps/*/screenshots/*.webp"):
        if re.search(r"-\d+\.webp$", src):
            continue
        with Image.open(src) as im:
            w, h = im.size
        if h > w:
            for size in (360, 540):
                if size < w:
                    scaled(src, src[:-5] + f"-{size}.webp", size)
    for src in glob.glob("blog/img/*/banner*.webp"):
        # banner.webp or new art under a new name (banner_v2.webp), not the -360 and -720 copies
        if re.search(r"/banner(_v\d+)?\.webp$", src) and not src.startswith(("blog/img/book-", "blog/img/shadowrealm/")):
            for w in (360, 720):  # game cards on the home and games pages
                scaled(src, src[:-5] + f"-{w}.webp", w)
    for src in glob.glob("books/book_banners_and_square_images/* 1000x1000.webp"):
        scaled(src, src[:-5] + "-256.webp", 256)
    for src in glob.glob("shadowrealm-shots/*.png"):
        with Image.open(src) as im:
            w = im.width
        scaled(src, src[:-4] + ".webp", w, 84)
        scaled(src, src[:-4] + "-640.webp", 640)
    print(f"{len(made)} files written, {sum(map(os.path.getsize, made)) // 1024} KB")


if __name__ == "__main__":
    main()
