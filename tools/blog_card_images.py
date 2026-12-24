#!/usr/bin/env python3
"""Puts the landscape banner of each post on top of its card in posts-src/blog_cards.html (idempotent).
Run LAST after any builder that rewrites the cards (build_game_posts, build_icon_pack_posts, build_pack_extra_posts,
build_book_posts). The image is the first <div class="article-banner"> image of the post page."""
import html, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
b = open("posts-src/blog_cards.html", encoding="utf-8").read()
b = re.sub(r'\s*<img class="article-card-img"[^>]*>', "", b)

CARD = re.compile(r'(<a href="blog/([^"]+)\.html" class="article-card[^>]*>)')
missing = []


def banner(slug):
    path = f"blog/{slug}.html"
    if not os.path.exists(path):
        return None
    t = open(path, encoding="utf-8").read()
    m = re.search(r'<div class="article-banner">(.*?)</div>', t, re.S)
    if not m:
        return None
    im = re.findall(r'<img[^>]*\bsrc="([^"]+)"', m.group(1))
    if not im:
        return None
    src = im[-1]
    full = os.path.normpath(os.path.join("blog", html.unescape(src)))
    if not os.path.exists(full):
        return None
    return os.path.relpath(full, ".").replace(os.sep, "/")


def repl(m):
    own = f"blog/card/{m.group(2)}.webp"   # unique image made by make_card_images.py
    src = own if os.path.exists(own) else banner(m.group(2))
    if not src:
        missing.append(m.group(2))
        return m.group(1)
    return m.group(1) + f'\n      <img class="article-card-img" src="{html.escape(src, quote=True).replace(" ", "%20")}" alt="" width="800" height="400" loading="lazy" decoding="async">'


b2 = CARD.sub(repl, b)
open("posts-src/blog_cards.html", "w", encoding="utf-8").write(b2)
print(f"{len(CARD.findall(b2)) - len(missing)} cards with image, {len(missing)} without: {missing[:5]}")
