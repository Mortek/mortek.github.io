#!/usr/bin/env python3
"""One unique landscape card image per blog post: blog/card/<slug>.webp (800x400).
Left: type pill, the post title and the series name. Right: the post's own inline figure (or a crop of its banner, or the
book cover), so no two cards look alike. Needs Pillow and DejaVu Sans Bold. Run after the post builders, before blog_card_images.py.
Usage: make_card_images.py [slug ...]  (no argument: every card in posts-src/blog_cards.html; existing images are rebuilt)."""
import hashlib, html, os, re, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
W, H = 800, 400
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
OUT = "blog/card"
os.makedirs(OUT, exist_ok=True)
blog = open("posts-src/blog_cards.html", encoding="utf-8").read()
CARD = re.compile(r'<a href="blog/([^"]+)\.html" class="article-card[^>]*data-type="([^"]+)"[^>]*>(.*?)</a>', re.S)


def rel(src):
    p = os.path.normpath(os.path.join("blog", html.unescape(src)))
    return p if os.path.exists(p) else None


def page_info(slug):
    t = open(f"blog/{slug}.html", encoding="utf-8").read()
    h1 = re.search(r"<h1>(.*?)</h1>", t, re.S)
    title = html.unescape(re.sub(r"<[^>]+>", "", h1.group(1))).strip() if h1 else slug
    ban = re.search(r'<div class="article-banner">(.*?)</div>', t, re.S)
    banner = None
    if ban:
        im = re.findall(r'<img[^>]*\bsrc="([^"]+)"', ban.group(1))
        banner = rel(im[-1]) if im else None
    body = t[t.find('class="blog-post-content"'):]
    fig = re.search(r'<figure[^>]*>.*?<img[^>]*\bsrc="([^"]+)"', body, re.S)
    figure = rel(fig.group(1)) if fig else None
    return title, banner, figure


BOOK_SQUARE = {"book-stop-overthinking": "Stop Overthinking", "book-the-stoic-mind": "The Stoic Mind", "book-dopamine-detox": "Dopamine Detox",
               "book-the-discipline-blueprint": "The Discipline Blueprint", "book-wealth-without-permission": "Wealth Without Permissions",
               "book-read-people-like-a-book": "Read People Like a Book", "book-whole": "Whole"}


def cover_for(banner):
    """Book banner 'X banner.webp' -> square cover 'X 1000x1000.webp' (Wealth Without Permission has a plural in its file name)."""
    m = re.search(r"blog/img/(book-[^/]+)/", banner or "")
    if m and m.group(1) in BOOK_SQUARE:
        c = f"books/book_banners_and_square_images/{BOOK_SQUARE[m.group(1)]} 1000x1000.webp"
        return c if os.path.exists(c) else None
    if not banner or "book_banners" not in banner:
        return None
    base = banner.rsplit(" banner", 1)[0]
    for cand in (base + " 1000x1000.webp", base + "s 1000x1000.webp"):
        if os.path.exists(cand):
            return cand
    return None


def font(size):
    return ImageFont.truetype(FONT, size)


def wrap(draw, text, size, maxw, maxlines):
    while size >= 24:
        f = font(size)
        words, lines, cur = text.split(), [], ""
        for w in words:
            trial = (cur + " " + w).strip()
            if draw.textlength(trial, font=f) <= maxw:
                cur = trial
            else:
                lines.append(cur); cur = w
        lines.append(cur)
        if len(lines) <= maxlines and all(draw.textlength(l, font=f) <= maxw for l in lines):
            return f, lines
        size -= 2
    f = font(22)
    return f, [text[:60]]


def accent(im):
    small = im.convert("RGB").resize((1, 1), Image.LANCZOS).getpixel((0, 0))
    r, g, b = small
    m = max(r, g, b) or 1
    k = 235 / m
    return (min(255, int(r * k)), min(255, int(g * k)), min(255, int(b * k)))


def rounded(im, r):
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, im.size[0] - 1, im.size[1] - 1), r, fill=255)
    out = im.convert("RGBA"); out.putalpha(mask)
    return out


def make(slug, typ, badge):
    title, banner, figure = page_info(slug)
    base_path = banner or figure
    if not base_path:
        return None
    base = Image.open(base_path).convert("RGB")
    bg = ImageOps.fit(base, (W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(16))
    bg = Image.eval(bg, lambda v: int(v * 0.42))
    ac = accent(base)
    canvas = bg.convert("RGBA")
    d = ImageDraw.Draw(canvas)
    # visual on the right
    cover = cover_for(banner) if typ == "books" else None
    src = cover or figure or banner
    vis = Image.open(src).convert("RGB")
    bw, bh = 276, 332
    seed = int(hashlib.md5(slug.encode()).hexdigest(), 16)
    if src == banner:                      # banner crop: a different window per post
        sc = 1.9 + (seed % 5) * 0.12
        zoomed = vis.resize((int(vis.width * sc * bh / vis.height), int(bh * sc)), Image.LANCZOS)
        ox = (seed >> 8) % max(1, zoomed.width - bw)
        oy = (seed >> 16) % max(1, zoomed.height - bh)
        vis = zoomed.crop((ox, oy, ox + bw, oy + bh))
    else:
        vis = ImageOps.fit(vis, (bw, bh), Image.LANCZOS, centering=(0.5, 0.25 if vis.height > vis.width else 0.5))
    vx, vy = W - bw - 40, (H - bh) // 2
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle((vx, vy + 8, vx + bw, vy + bh + 8), 24, fill=(0, 0, 0, 150))
    canvas.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(14)))
    ring = Image.new("RGBA", (bw + 8, bh + 8), ac + (255,))
    canvas.alpha_composite(rounded(ring.convert("RGB"), 28), (vx - 4, vy - 4))
    canvas.alpha_composite(rounded(vis, 24), (vx, vy))
    # text on the left
    d = ImageDraw.Draw(canvas)
    pill = {"books": "BOOK", "games": "GAME", "icon-packs": "ICON PACK"}.get(typ, typ.upper())
    pf = font(18)
    tw = d.textlength(pill, font=pf)
    d.rounded_rectangle((40, 44, 40 + tw + 28, 78), 17, fill=ac)
    d.text((54, 50), pill, font=pf, fill=(20, 20, 24))
    if badge:
        bf = font(18)
        d.text((40 + tw + 28 + 16, 50), badge.upper(), font=bf, fill=(235, 235, 240))
    f, lines = wrap(d, title, 40, 410, 4)
    y = 112
    for line in lines:
        d.text((40, y), line, font=f, fill=(255, 255, 255))
        y += int(f.size * 1.28)
    d.rectangle((40, H - 58, 40 + 64, H - 54), fill=ac)
    d.text((40, H - 46), "mortek.github.io", font=font(17), fill=(200, 200, 208))
    out = canvas.convert("RGB")
    out.save(f"{OUT}/{slug}.webp", quality=76, method=5)
    return f"{OUT}/{slug}.webp"


only = set(sys.argv[1:])
n = skipped = 0
for m in CARD.finditer(blog):
    slug, typ, inner = m.group(1), m.group(2), m.group(3)
    if only and slug not in only:
        continue
    badge = re.search(r'<span class="article-badge">(.*?)</span>', inner)
    r = make(slug, typ, html.unescape(badge.group(1)) if badge else "")
    n += bool(r); skipped += not r
print(f"{n} card images written to {OUT}/, {skipped} skipped (no banner or figure)")
