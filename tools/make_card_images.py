#!/usr/bin/env python3
"""One unique landscape card image per blog post: blog/card/<slug>.webp (800x400).
Left: type pill, the post title and the series name. Right: the book cover, or for games a whole picture that is never
cropped: the screenshot in GAME_SHOT, else the post's own inline figure, else its banner. The tile takes the shape of the picture;
a landscape picture gets the game icon above it. Icon pack posts show the pack's current store screenshots (pack_media.json). Needs Pillow and DejaVu Sans Bold. Run after the post builders, before blog_card_images.py.
Usage: make_card_images.py [slug ...]  (no argument: every card in posts-src/blog_cards.html; existing images are rebuilt)."""
import glob, html, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ip_common  # noqa: E402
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


PACK_SHOTS = ("screen", "wall", "craft", "colours", "wallpapers")
pack_posts = {}   # pack -> its posts in card order, so the posts of one pack get different screenshots


def pack_shot(slug, banner):
    """Current store screenshot (tools/pack_media.json) for the card of an icon pack post, cut below its caption."""
    m = re.match(r"apps/icon-packs/([^/]+)/", banner or "")
    shots = ip_common.pack_media(m.group(1)) if m else {}
    if not all(f"shot-{s}" in shots for s in PACK_SHOTS):
        return None
    nth = pack_posts[m.group(1)].index(slug)
    slot = PACK_SHOTS[nth % len(PACK_SHOTS)]
    im = Image.open(f"apps/icon-packs/{m.group(1)}/{shots[f'shot-{slot}']['file']}").convert("RGB")
    return im.crop((0, round(im.height * 0.27), im.width, round(im.height * 0.27) + round(im.width * 332 / 276)))


# Post -> the screenshot that fits its subject, for posts without a figure or where many posts share one figure.
TL, SQ, PB = "blog/img/tiny-legion", "apps/stardust quarry/screenshots", "apps/prism bastion/screenshots"
GAME_SHOT = {
    "tiny-legion-ads-auto-battle-free-to-play": f"{TL}/shop.webp",
    "tiny-legion-worlds-and-battle-twists": f"{TL}/map.webp",
    "tiny-legion-bosses-and-captains-guide": f"{TL}/boss.webp",
    "tiny-legion-daily-routine-missions-trials": f"{TL}/daily.webp",
    "tiny-legion-gold-tomes-parts-medals-and-conquest": f"{TL}/gear.webp",
    "tiny-legion-what-to-upgrade-first": f"{TL}/research.webp",
    "tiny-legion-lane-combat-enemy-behavior": f"{TL}/battle.webp",
    "tiny-legion-soldier-families-and-counters": f"{TL}/army.webp",
    "stardust-quarry-contracts-alien-swarm-hub-repairs": f"{SQ}/1.webp",
    "stardust-quarry-crew-recruit-odds-and-ranks": f"{SQ}/4.webp",
    "stardust-quarry-comets-supernova-meteor-shower": f"{SQ}/5.webp",
    "stardust-quarry-first-session-tips-hub-taps-boosts": f"{SQ}/2.webp",
    "prism-bastion-backups-transfer-code-settings": f"{PB}/1.webp",
    "prism-bastion-bosses-waves-elite": f"{PB}/2.webp",
    "prism-bastion-codex-enemy-counters": f"{PB}/2.webp",
    "prism-bastion-guardian-chips-merge-guide": f"{PB}/5.webp",
    "prism-bastion-idle-vault-energy-ads": f"{PB}/4.webp",
    "shadowrealm-beginner-tips": "blog/img/shadowrealm/world-map.webp",
}


def game_icon(banner):
    """blog/img/<game>/... -> the newest app icon in apps/<game>/."""
    m = re.match(r"blog/img/([^/]+)/", banner or "")
    icons = sorted(glob.glob(f"apps/{m.group(1).replace('-', ' ')}/app_icon*-240.webp")) if m else []
    return Image.open(icons[-1]).convert("RGB") if icons else None


def whole_tiles(path, icon):
    """[(image, x, y)] for the right side of the card: the whole picture, scaled to fit, never cropped."""
    im = Image.open(path).convert("RGB")
    wide = icon is not None and im.width > im.height
    k = min(330 / im.width, (344 - 18 - 96 if wide else 344) / im.height)   # wide: leave room for an icon of 96 px or more
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    x, free = W - 40 - im.width, 344 - im.height
    if not wide:
        return [(im, x, (H - im.height) // 2)]
    side = min(130, free - 18)
    top = (H - im.height - 18 - side) // 2
    icon = icon.resize((side, side), Image.LANCZOS)
    return [(icon, x + (im.width - side) // 2, top), (im, x, top + side + 18)]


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
    bw, bh = 276, 332
    shot = pack_shot(slug, banner) if typ == "icon-packs" else None
    if shot or cover:
        vis = shot.resize((bw, bh), Image.LANCZOS) if shot else ImageOps.fit(Image.open(cover).convert("RGB"), (bw, bh), Image.LANCZOS)
        tiles = [(vis, W - bw - 40, (H - bh) // 2)]
    else:
        tiles = whole_tiles(GAME_SHOT.get(slug) or figure or banner, game_icon(banner))
    for vis, vx, vy in tiles:
        bw, bh = vis.size
        rad = min(24, bw // 9, bh // 9)
        shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(shadow).rounded_rectangle((vx, vy + 8, vx + bw, vy + bh + 8), rad, fill=(0, 0, 0, 150))
        canvas.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(14)))
        ring = Image.new("RGB", (bw + 8, bh + 8), ac)
        canvas.alpha_composite(rounded(ring, rad + 4), (vx - 4, vy - 4))
        canvas.alpha_composite(rounded(vis, rad), (vx, vy))
    text_w = min(480, min(x for _, x, _ in tiles) - 40 - 34)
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
    f, lines = wrap(d, title, 40, text_w, 4)
    if f.size < 24:                          # does not fit in 4 lines
        f, lines = wrap(d, title, 30, text_w, 6)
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
for m in CARD.finditer(blog):
    if m.group(2) == "icon-packs":
        k = re.match(r"apps/icon-packs/([^/]+)/", page_info(m.group(1))[1] or "")
        if k:
            pack_posts.setdefault(k.group(1), []).append(m.group(1))
n = skipped = 0
for m in CARD.finditer(blog):
    slug, typ, inner = m.group(1), m.group(2), m.group(3)
    if only and slug not in only:
        continue
    badge = re.search(r'<span class="article-badge">(.*?)</span>', inner)
    r = make(slug, typ, html.unescape(badge.group(1)) if badge else "")
    n += bool(r); skipped += not r
print(f"{n} card images written to {OUT}/, {skipped} skipped (no banner or figure)")
