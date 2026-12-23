#!/usr/bin/env python3
"""Adds to every *-icon-pack.html (idempotent, run AFTER build_icon_pack_pages.py, the posts builders and the hub):
  - the YouTube trailer (tools/pack_trailers.json, copied from ~/Trailers/youtube_links.json when that exists),
  - a "From the blog" block linking the pack's blog posts,
  - the .ip-back class on the "All icon packs" link (spacing).
Everything sits between <!-- ip-extra:begin --> and <!-- ip-extra:end --> right after <!-- ip:end -->."""
import glob, html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ip_common  # noqa: E402

HOME_LINKS = os.path.expanduser("~/Trailers/youtube_links.json")
REPO_LINKS = "tools/pack_trailers.json"

if os.path.exists(HOME_LINKS):
    src = json.load(open(HOME_LINKS, encoding="utf-8"))
    trailers = {p: v["url"].rsplit("/", 1)[-1].split("?")[0] for p, v in src.items() if v.get("url")}
    # wave 8 videos are private on YouTube: no embed and no link until the pack is in LIVE_PACKS
    trailers = {p: v for p, v in trailers.items() if p not in ip_common.WAVE8 or ip_common.is_live(p)}
    json.dump(trailers, open(REPO_LINKS, "w"), indent=1, sort_keys=True)
else:
    trailers = json.load(open(REPO_LINKS))

# slug -> pack from the post sources
owner = {}
for f in glob.glob("posts-src/*/*/*.json") + glob.glob("posts-src/*/*.json"):
    try:
        d = json.load(open(f, encoding="utf-8"))
    except Exception:
        continue
    if os.path.basename(f) == "posts.json" and isinstance(d, dict):   # icon-packs/posts.json: pack id -> entry
        for pk, x in d.items():
            if isinstance(x, dict) and x.get("slug"):
                owner.setdefault(x["slug"], pk)
        continue
    items = d if isinstance(d, list) else [d]
    for x in items:
        if isinstance(x, dict) and x.get("slug") and x.get("pack"):
            owner.setdefault(x["slug"], x["pack"])

by_pack = {}
for slug, pack in owner.items():
    path = f"blog/{slug}.html"
    if not os.path.exists(path):
        continue
    t = open(path, encoding="utf-8").read()
    h1 = re.search(r"<h1>(.*?)</h1>", t, re.S)
    by_pack.setdefault(pack, []).append((slug, html.unescape(h1.group(1)) if h1 else slug))

BLOG = open("blog.html", encoding="utf-8").read()


def badge_of(slug):
    m = re.search(r'<a href="blog/%s\.html" class="article-card[^>]*>\s*(?:<img[^>]*>\s*)?<span class="article-badge">(.*?)</span>' % re.escape(slug), BLOG)
    return m.group(1) if m else "Blog"


def block(pack, name):
    out = ["  <!-- ip-extra:begin -->"]
    vid = trailers.get(pack)
    if vid:
        out.append(f'''  <section class="ip-trailer fade-in" aria-label="Trailer">
    <h2>Watch the trailer</h2>
    <div class="ip-trailer-frame"><iframe src="https://www.youtube-nocookie.com/embed/{vid}" title="{html.escape(name, quote=True)} trailer" loading="lazy" allow="accelerometer; encrypted-media; picture-in-picture" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe></div>
  </section>''')
    posts = sorted(by_pack.get(pack, []), key=lambda s: (not s[0].endswith("-story"), s[0]))
    if posts:
        cards = "\n".join(f'      <a href="blog/{s}.html" class="related-card"><span class="related-badge">{html.escape(badge_of(s))}</span><h4>{html.escape(t)}</h4></a>' for s, t in posts)
        out.append(f'''  <section class="ip-posts fade-in" aria-label="Blog posts">
    <h2>From the blog</h2>
    <div class="related-grid">
{cards}
    </div>
  </section>''')
    out.append("  <!-- ip-extra:end -->")
    return "\n".join(out)


def fix_csp(t):
    """Pages with a Content-Security-Policy need frame-src for the YouTube embed (without it the player stays black)."""
    if "Content-Security-Policy" not in t or "youtube-nocookie" in re.search(r'Content-Security-Policy" content="[^"]*"', t).group(0):
        return t
    if "frame-src https://www.youtube.com;" in t:
        return t.replace("frame-src https://www.youtube.com;", "frame-src https://www.youtube.com https://www.youtube-nocookie.com;", 1)
    return t.replace("img-src 'self' https:;", "img-src 'self' https:; frame-src https://www.youtube-nocookie.com;", 1)


PACKS_REPO = "/home/maurice/Projects/mortek-icon-packs/packs"
OLD_WALL = re.compile(r'<section class="ip-wallpapers fade-in">.*?</section>', re.S)


def fix_wallpapers(t, pack):
    """Current apps ship 3 premium wallpapers and 3 live wallpapers: replace the old '12 matching wallpapers' wording and strip."""
    if "12 matching wallpapers" not in t:
        return t
    from PIL import Image, ImageOps
    src = f"{PACKS_REPO}/{pack}/wallpapers"
    files = [(f"premium-{i}", f"{src}/still/thumbs/thumb_0{i}.webp", f"Premium wallpaper {i}") for i in (1, 2, 3)] + \
            [(f"live-{i}", f"{src}/live/live_0{i}_poster.webp", f"Live wallpaper {i}") for i in (1, 2, 3)]
    if not all(os.path.exists(p) for _, p, _ in files):
        return t
    os.makedirs(f"apps/icon-packs/{pack}/wp", exist_ok=True)
    name = re.search(r"<h1>(.*?)</h1>", t, re.S)
    title = html.unescape(re.sub(r"<[^>]+>", "", name.group(1))).strip() if name else pack
    imgs = []
    for key, p, alt in files:
        out = f"apps/icon-packs/{pack}/wp/{key}.webp"
        if not os.path.exists(out):
            ImageOps.fit(Image.open(p).convert("RGB"), (180, 400), Image.LANCZOS).save(out, quality=80)
        imgs.append(f'      <img src="{out}" alt="{html.escape(title, quote=True)} {alt.lower()}" width="180" height="400" loading="lazy" decoding="async">')
    section = ('<section class="ip-wallpapers fade-in">\n    <h2>3 premium and 3 live wallpapers</h2>\n'
               '    <p>Premium wallpapers and live wallpapers that move, all made to go with the icons. Set one for the home screen, the lock screen or both, straight from the app.</p>\n'
               '    <div class="ip-wall-strip">\n' + "\n".join(imgs) + '\n    </div>\n  </section>')
    t = OLD_WALL.sub(lambda m: section, t, count=1)
    t = t.replace("<strong>12 matching wallpapers</strong>\n      <p>Set a wallpaper for the home screen, the lock screen or both from inside the app</p>",
                  "<strong>3 premium and 3 live wallpapers</strong>\n      <p>Premium and live wallpapers made to go with the icons: set one for the home screen, the lock screen or both from inside the app</p>")
    return t


BACK_OLD = '<p><a href="icon-packs.html" style="color:var(--accent)">&larr; All icon packs</a></p>'
BACK_NEW = '<p class="ip-back"><a href="icon-packs.html" style="color:var(--accent)">&larr; All icon packs</a></p>'
n = 0
for page in sorted(glob.glob("*-icon-pack.html")):
    pack = page[: -len("-icon-pack.html")]
    t = open(page, encoding="utf-8").read()
    o = t
    t = re.sub(r"  <!-- ip-extra:begin -->.*?<!-- ip-extra:end -->\n?", "", t, flags=re.S)
    m = re.search(r"<h1>(.*?)</h1>", t, re.S)
    name = html.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip() if m else pack
    t = t.replace("<!-- ip:end -->\n", "<!-- ip:end -->\n" + block(pack, name) + "\n", 1)
    t = t.replace(BACK_OLD, BACK_NEW)
    t = fix_csp(t)
    t = fix_wallpapers(t, pack)
    if t != o:
        open(page, "w", encoding="utf-8").write(t)
        n += 1
print(f"{n} pack pages updated, {len(trailers)} trailers, {sum(len(v) for v in by_pack.values())} linked posts")

# ---- game detail pages and blog posts: trailer embeds ------------------------------------------------------------
games = {}
GL = os.path.expanduser("~/Trailers/youtube_games_links.json")
if os.path.exists(GL):
    games = {g: v["url"].rsplit("/", 1)[-1].split("?")[0] for g, v in json.load(open(GL, encoding="utf-8")).items() if v.get("url")}
    json.dump(games, open("tools/game_trailers.json", "w"), indent=1, sort_keys=True)
else:
    games = json.load(open("tools/game_trailers.json"))


def embed(vid, label, h2="Watch the trailer"):
    return f'''<section class="ip-trailer fade-in" aria-label="Trailer">
    <h2>{h2}</h2>
    <div class="ip-trailer-frame"><iframe src="https://www.youtube-nocookie.com/embed/{vid}" title="{html.escape(label, quote=True)} trailer" loading="lazy" allow="accelerometer; encrypted-media; picture-in-picture" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe></div>
  </section>'''


g_pages = 0
for game, vid in sorted(games.items()):
    page = f"{game}.html"
    if not os.path.exists(page):
        continue
    t = open(page, encoding="utf-8").read(); o = t
    t = re.sub(r"[ \t]*<!-- game-trailer:begin -->.*?<!-- game-trailer:end -->\n?", "", t, flags=re.S)
    m = re.search(r"<h1>(.*?)</h1>", t, re.S)
    nm = html.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip() if m else game
    blk = f"  <!-- game-trailer:begin -->\n  {embed(vid, nm)}\n  <!-- game-trailer:end -->\n"
    if '<div class="features">' in t:
        t = re.sub(r'[ \t]*<div class="features">', lambda _m: blk + '  <div class="features">', t, count=1)
    else:
        t = t.replace("</main>", blk + "</main>", 1)
    t = fix_csp(t)
    if t != o:
        open(page, "w", encoding="utf-8").write(t); g_pages += 1

# blog posts of a pack or a game: the trailer after the article text
slug_game = {}
for f in glob.glob("posts-src/*/*.json"):
    g = f.split("/")[1]
    if g in games and not f.endswith("posts.json"):
        slug_game[os.path.basename(f)[:-5]] = g
b_posts = 0
for path in glob.glob("blog/*.html"):
    slug = os.path.basename(path)[:-5]
    pack = owner.get(slug)
    vid = trailers.get(pack) if pack else games.get(slug_game.get(slug, ""))
    t = open(path, encoding="utf-8").read(); o = t
    t = re.sub(r"\n+[ \t]*<!-- post-trailer:begin -->.*?<!-- post-trailer:end -->", "", t, flags=re.S)  # stable: no blank lines pile up per run
    t = re.sub(r"(</article>|<!-- post-trailer:end -->)\n{3,}", r"\1\n\n", t)
    if vid and "</article>" in t:
        label = pack or slug_game.get(slug, "")
        t = t.replace("</article>", "</article>\n\n  <!-- post-trailer:begin -->\n  " + embed(vid, label.replace("-", " ").title()) + "\n  <!-- post-trailer:end -->", 1)
    if t != o:
        open(path, "w", encoding="utf-8").write(t); b_posts += 1
print(f"{g_pages} game pages and {b_posts} blog posts updated with trailers")
