#!/usr/bin/env python3
"""SEO pass (run LAST, after the builders, enhance_pack_pages.py and blog_card_images.py; idempotent, writes a file
only when its text changes):

  packs   <pack>-icon-pack.html: title "<Name>: <Style> Icon Pack for Android | Mortek", meta description of 130 to 155
          characters, current icon count and claims (pack_claims.py), JSON-LD (SoftwareApplication, VideoObject,
          BreadcrumbList), the header trailer link and the iframe read the same video id (tools/pack_trailers.json),
          a "who is it for" paragraph and a "similar packs" block (families in ip_common.FAMILIES).
  hub     icon-packs.html: keyword title and description, family H2 sections, named anchors on the cards.
  posts   blog/*.html: title at most 60 characters (no long suffix), description at most 160, true icon count, a
          "Keep Reading" block with distinct posts of the same pack or game plus a sibling pack post.
  games   game pages: Guides block with the 10 posts, JSON-LD (VideoGame, inLanguage, BreadcrumbList, VideoObject),
          the trailer link follows tools/game_trailers.json.
  other   terms/*/index.html noindex, blog.html head.
No em dashes. Nothing is pushed."""
import glob
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pack_claims import current_claims  # noqa: E402
import ip_common  # noqa: E402
import build_icon_pack_pages as bp  # noqa: E402
import build_style_pages  # noqa: E402

DOMAIN = "https://mortek.github.io"
LANGS = ["de", "en", "es", "fr", "id", "it", "ja", "ko", "nl", "pl", "pt", "ru", "tr", "vi", "zh", "zh-TW"]
FACTS = json.load(open("tools/pack_facts.json", encoding="utf-8"))["packs"]
TRAILERS = json.load(open("tools/pack_trailers.json"))
GAME_TRAILERS = json.load(open("tools/game_trailers.json"))
esc = html.escape
CHANGED = []


def rd(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def save(p, old, new):
    if new != old:
        with open(p, "w", encoding="utf-8") as f:
            f.write(new)
        CHANGED.append(p)


def set_meta(t, key, value):
    """Set content of <meta name|property="key" content="...">."""
    return re.sub(r'(<meta (?:name|property)="%s" content=")[^"]*"' % re.escape(key), lambda m: m.group(1) + esc(value, quote=True) + '"', t, count=1)


def jsonld_block(d):
    return '<script type="application/ld+json">\n' + json.dumps(d, indent=2, ensure_ascii=False) + "\n</script>"


def replace_ld(t, blocks):
    """Remove every JSON-LD block of the head and write `blocks` before </head>."""
    head_end = t.index("</head>")
    head = re.sub(r'<script type="application/ld\+json">.*?</script>\n?', "", t[:head_end], flags=re.S)
    return head + "\n".join(blocks) + "\n" + t[head_end:]


# ---------------------------------------------------------------------------------------------------------- titles
def short_title(base, limit=60):
    """At most `limit` characters; a short title gets ' | Mortek' when that still fits."""
    base = re.sub(r"\s*\|\s*Mortek( Blog)?$", "", html.unescape(base)).strip()
    if len(base) <= limit:
        return base + " | Mortek" if len(base) + 9 <= limit else base
    full_base = base
    cut = base[:limit + 1]
    cut = cut[: cut.rfind(" ")] if " " in cut else cut[:limit]
    m = max(cut.rfind(":"), cut.rfind(","))
    if m >= 32:
        cut = cut[:m]
    cut = cut.rstrip(" ,:;-")
    stop = {"and", "or", "the", "a", "an", "of", "to", "for", "in", "on", "with", "vs", "who", "should", "is", "it", "your", "that", "from", "at", "by", "why", "how", "what"}
    words = cut.split(" ")
    while len(words) > 3 and words[-1].lower() in stop:
        words.pop()
    out = " ".join(words).rstrip(" ,:;-")
    # a shortened title gets the suffix at once when it fits, so a second run changes nothing
    return out + " | Mortek" if out != full_base and len(out) + 9 <= limit else out


def trim_desc(d, limit=160, target=155):
    d = html.unescape(d).strip()
    if len(d) <= limit:
        return d
    cut = d[: target + 1]
    s = max(cut.rfind(". "), cut.rfind("? "), cut.rfind("! "))
    if s >= 100:
        return cut[: s + 1]
    cut = cut[: cut.rfind(" ")]
    cut = cut.rstrip(" ,:;-")
    words = cut.split(" ")
    while len(words) > 3 and words[-1].lower() in {"and", "or", "the", "a", "an", "of", "to", "for", "in", "on", "with", "your", "that", "from", "at", "by"}:
        words.pop()
    return " ".join(words).rstrip(" ,:;-") + "."


# -------------------------------------------------------------------------------------------------------- pack pages
def icon_count(pack):
    return "3,300+"  # every pack since the December 2026 big update (tools/pack_claims.py)


def fix_count(t, n):
    """Old counts and pre-update claims in pack text (tools/pack_claims.py)."""
    return current_claims(t)


def pack_names(t):
    m = re.search(r"<h1>(.*?)</h1>", t, re.S)
    txt = html.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip()
    if ": " in txt:
        head, tail = txt.split(": ", 1)
    else:
        head, tail = re.sub(r" Icon Pack$", "", txt), ""
    style = re.sub(r"\s*(Icons|Icon Pack)$", "", tail).strip()
    return txt, head, style


def seo_title(head, style):
    mid = f"{head}: {style} Icon Pack" if style else f"{head} Icon Pack"
    for cand in (f"{mid} for Android | Mortek", f"{mid} | Mortek", f"{mid} for Android", mid):
        if len(cand) <= 60:
            return cand
    return mid


SHORT_RE = re.compile(r"^(?:(?P<style>.*?) icon pack|Icon pack): (?P<n>[\d,]+\+) (?P<rest>.*?)(?: for Nova (?:&|and) Lawnchair)?\.?(?: No ads\.?)?$")


# Wave 8 short texts that do not turn into a noun phrase by appending "icons".
PHRASES = {
    "silvergold": "gold icons on brushed silver and copper",
    "crystalclear": "clear glass icons over bright stripes",
    "snowedition": "white icons sculpted from snow",
    "darkedition": "satin black icons with a tinted rim light",
    "purestyle": "flat ink icons on warm paper",
    "fluiddreams": "liquid drop icons on flowing colour",
    "shinebright": "white gloss icons on candy lacquer",
    "cozyworld": "puffy matte icons on cushion tiles",
    # waves 9 and 10
    "carvedjade": "carved jade medallion icons",
    "guilloche": "white gold icons on engraved enamel",
    "postmark": "perforated stamp icons in engraving inks",
    "kamon": "round dyed crest icons in six ring styles",
    "vista": "icons with a tiny poster view inside",
    # listings rewritten 2026-12-26 open with a keyword line, not a noun phrase
    "radiograph": "see-through X ray film icons",
    "ivoryinstrument": "ivory plastic icons with knurled dials and one orange key",
}


def phrase(pack):
    """Noun phrase after the icon count, from the store short text, e.g. 'soft frosted glass icons'."""
    if pack in PHRASES:
        return PHRASES[pack]
    try:
        short, _ = bp.read_listing(pack)
    except Exception:
        return None
    m = SHORT_RE.match(short.strip())
    if not m:
        return None
    rest = m.group("rest").strip().rstrip(".")
    return rest if "icon" in rest else rest + " icons"


def pack_desc(pack, head, phr, live):
    n = icon_count(pack)
    tail = "EUR 1,99, no ads." if live else "Coming soon, EUR 1,99, no ads."
    cands = [
        f"{head} icon pack for Android: {n} {phr}, matching wallpapers and 16 languages. Works with Nova and Lawnchair. {tail}",
        f"{head} icon pack for Android: {n} {phr}, wallpapers, 16 languages. For Nova and Lawnchair. {tail}",
        f"{head} icon pack: {n} {phr}, wallpapers, 16 languages. For Nova and Lawnchair. {tail}",
        f"{head}: {n} {phr}, wallpapers, 16 languages. Nova and Lawnchair. {tail}",
        f"{head}: {n} {phr}. 16 languages, Nova and Lawnchair. {tail}",
    ]
    for c in cands:
        if 130 <= len(c) <= 155:
            return c
    ok = [c for c in cands if len(c) <= 155]
    return ok[0] if ok else cands[-1]


def family_of(pack):
    for key, (name, packs) in ip_common.FAMILIES.items():
        if pack in packs:
            return key
    raise KeyError(pack)


def siblings(pack, n=4):
    key = family_of(pack)
    packs = ip_common.FAMILIES[key][1]
    i = packs.index(pack)
    order = [packs[(i + k) % len(packs)] for k in range(1, len(packs))]
    live = [p for p in order if ip_common.is_live(p) and os.path.exists(f"{p}-icon-pack.html")]
    return live[:n]


_INFO = {}


def info(pack):
    """head, style, phrase of a pack from its page and the store text (cached)."""
    if pack not in _INFO:
        t = rd(f"{pack}-icon-pack.html")
        txt, head, style = pack_names(t)
        phr = re.sub(r" for compatible launchers$", "", phrase(pack) or "")  # wording of the newer store texts, the page names the launchers
        if not phr:
            m = re.search(r'name="description" content="[^"]*?: [\d,]+\+ ([^"]*?)(?: for Nova[^"]*)?"', t)
            phr = (m.group(1) if m else "hand-made icons").rstrip(".")
            phr = phr if "icon" in phr else phr + " icons"
        _INFO[pack] = (txt, head, style, phr)
    return _INFO[pack]


def anchor(pack):
    _, head, style, _ = info(pack)
    return f"{head} {style} icon pack" if style else f"{head} icon pack"


def who_para(pack, head, phr):
    f = FACTS.get(pack, {})
    n = icon_count(pack)
    names = [x for x in (f.get("tile_colour_names") or []) if isinstance(x, str)]
    tile = f.get("tile_name") or "tile"
    tc = f.get("tile_colours")
    sibs = siblings(pack, 2)
    cmp_ = ""
    if len(sibs) >= 2:
        cmp_ = f" If you are still deciding, compare it with {anchor(sibs[0])} and {anchor(sibs[1])} below."
    colours = ""
    if names and tc:
        colours = f" The {tile} behind each icon comes in {tc} colours, such as {', '.join(names[:3])}."
    v = sum(map(ord, pack)) % 3
    if v == 0:
        return (f"{head} is for people who want {phr} on the home screen, in the app drawer and in folders. "
                f"It covers {n} icons, rarely used apps included.{colours} "
                f"Pick it when you would rather have one clear look than a mix of styles.{cmp_}")
    if v == 1:
        return (f"Choose {head} if you like {phr}. The pack has {n} icons, 3 matching wallpapers, 3 live wallpapers and an app in 16 languages.{colours} "
                f"It suits anyone with a launcher that takes icon packs and a phone that should look like one idea.{cmp_}")
    return (f"This pack fits a home screen built around {phr}. With {n} icons it also reaches the apps most packs skip.{colours} "
            f"It is a one-time purchase with no ads, so it is a good first icon pack as well as a fresh look for a phone you already tweaked.{cmp_}")


def ip_seo_block(pack):
    txt, head, style, phr = info(pack)
    fam_key = family_of(pack)
    fam_name = ip_common.FAMILIES[fam_key][0]
    sibs = siblings(pack)
    cards = "\n".join(
        f'      <a href="{p}-icon-pack.html" class="related-card"><img class="ip-similar-icon" src="{ip_common.pack_icon(p)}" alt="" width="64" height="64" loading="lazy" decoding="async"><span class="related-badge">Icon pack</span><h4>{esc(anchor(p))}</h4></a>' for p in sibs)
    return f'''  <!-- ip-seo:begin -->
  <section class="fade-in ip-who">
    <h2>Who is {esc(head)} for?</h2>
    <p>{esc(who_para(pack, head, phr))}</p>
  </section>
  <section class="ip-posts ip-similar fade-in" aria-label="Similar icon packs">
    <h2>More {esc(fam_name.lower())} icon packs</h2>
    <div class="related-grid">
{cards}
    </div>
  </section>
  <!-- ip-seo:end -->'''


def pack_ld(pack, t, title_name, desc, live, vid, phr):
    old = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', t, re.S).group(1))
    page = f"{DOMAIN}/{pack}-icon-pack.html"
    f = FACTS.get(pack, {})
    play = ip_common.PLAY_URL + pack
    app = {
        "@context": "https://schema.org",
        "@type": "SoftwareApplication",
        "name": old.get("name", title_name),
        "operatingSystem": "Android",
        "applicationCategory": "MobileApplication",
        "description": desc,
        "url": page,
        "image": old.get("image"),
    }
    if old.get("screenshot"):
        app["screenshot"] = old["screenshot"]
    app["inLanguage"] = LANGS
    if live and f.get("version_name"):
        app["softwareVersion"] = f["version_name"]
    date = f.get("legacy_date") or (ip_common.WAVE8_DATE if pack in ip_common.WAVE8 else ip_common.WAVE7_DATE if pack in ip_common.WAVE7 else ip_common.WAVE6_DATE if pack in ip_common.WAVE6 else ip_common.WAVE4_DATE)
    app["datePublished"] = date
    offer = {"@type": "Offer", "price": "1.99", "priceCurrency": "EUR", "availability": "https://schema.org/InStock" if live else "https://schema.org/PreOrder"}
    if live:
        offer["url"] = play
        app["downloadUrl"] = play
    app["offers"] = offer
    app["author"] = {"@type": "Organization", "name": "Mortek"}
    blocks = [jsonld_block(app)]
    if vid:
        up = ip_common.WAVE8_DATE if pack in ip_common.WAVE8 else "2026-12-22" if pack in ip_common.WAVE7 else "2026-12-21" if pack in ip_common.WAVE6 else "2026-12-13"
        blocks.append(jsonld_block({
            "@context": "https://schema.org", "@type": "VideoObject",
            "name": f"{app['name']} trailer",
            "description": f"Trailer for {info(pack)[1]}, an Android icon pack with {phr}.",
            "thumbnailUrl": f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg", "uploadDate": up,
            "embedUrl": f"https://www.youtube.com/embed/{vid}", "contentUrl": f"https://www.youtube.com/watch?v={vid}"}))
    blocks.append(jsonld_block({
        "@context": "https://schema.org", "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": DOMAIN + "/"},
            {"@type": "ListItem", "position": 2, "name": "Icon packs", "item": DOMAIN + "/icon-packs.html"},
            {"@type": "ListItem", "position": 3, "name": app["name"], "item": page}]}))
    return blocks


def pack_pass(pack):
    path = f"{pack}-icon-pack.html"
    t = o = rd(path)
    live = ip_common.is_live(pack)
    txt, head, style, phr = info(pack)
    title = seo_title(head, style)
    desc = pack_desc(pack, head, phr, live)
    t = re.sub(r"<title>.*?</title>", lambda m: f"<title>{esc(title)}</title>", t, count=1)
    t = set_meta(t, "og:title", title)
    t = set_meta(t, "twitter:title", title)
    for k in ("description", "og:description", "twitter:description"):
        t = set_meta(t, k, desc)
    n = icon_count(pack)
    t = fix_count(t, n)
    vid = TRAILERS.get(pack)
    if vid:
        t = re.sub(r'(<a href="https://youtu\.be/)[^"]+(" target="_blank" rel="noopener"[^>]*>Watch the trailer on YouTube</a>)', lambda m: m.group(1) + vid + m.group(2), t)
        t = re.sub(r'(youtube-nocookie\.com/embed/)[^"?]+', lambda m: m.group(1) + vid, t)
    t = replace_ld(t, pack_ld(pack, t, txt, desc, live, vid, phr))
    t = re.sub(r"  <!-- ip-seo:begin -->.*?<!-- ip-seo:end -->\n?", "", t, flags=re.S)
    t = t.replace("<!-- ip-extra:end -->\n", "<!-- ip-extra:end -->\n" + ip_seo_block(pack) + "\n", 1)
    save(path, o, t)


# --------------------------------------------------------------------------------------------------- posts and games
def load_owner():
    owner, game_of = {}, {}
    for f in glob.glob("posts-src/*/*/*.json") + glob.glob("posts-src/*/*.json"):
        try:
            d = json.load(open(f, encoding="utf-8"))
        except Exception:
            continue
        if os.path.basename(f) == "posts.json" and isinstance(d, dict):
            for pk, x in d.items():
                if isinstance(x, dict) and x.get("slug"):
                    owner.setdefault(x["slug"], pk)
            continue
        for x in (d if isinstance(d, list) else [d]):
            if isinstance(x, dict) and x.get("slug") and x.get("pack"):
                owner.setdefault(x["slug"], x["pack"])
    for g in os.listdir("posts-src"):
        if os.path.exists(f"{g}.html") and not g.startswith(("book-", "icon-pack")):
            for f in glob.glob(f"posts-src/{g}/*.json"):
                game_of[os.path.basename(f)[:-5]] = g
    return owner, game_of


def post_info(slug):
    t = rd(f"blog/{slug}.html")
    h1 = re.search(r"<h1>(.*?)</h1>", t, re.S)
    return html.unescape(re.sub(r"<[^>]+>", "", h1.group(1))).strip() if h1 else slug


BLOG = rd("posts-src/blog_cards.html")


def badge_of(slug):
    m = re.search(r'<a href="blog/%s\.html" class="article-card[^>]*>\s*(?:<img[^>]*>\s*)?<span class="article-badge">(.*?)</span>' % re.escape(slug), BLOG)
    return m.group(1) if m else "Blog"


def card_picture(slug):
    """The picture of the post's card in the blog card list, "" when it has none."""
    m = re.search(r'<a href="blog/%s\.html" class="article-card[^>]*>\s*<img class="article-card-img" src="([^"]+)"' % re.escape(slug), BLOG)
    return ip_common.card_img(m.group(1)) if m else ""


def related_cards(slugs):
    return "\n".join(f'      <a href="{s}.html" class="related-card"><span class="related-badge">{esc(badge_of(s))}</span><h4>{esc(post_info(s))}</h4></a>' for s in slugs)


def posts_pass():
    owner, game_of = load_owner()
    group = {}
    for s, p in owner.items():
        if os.path.exists(f"blog/{s}.html"):
            group.setdefault(("pack", p), []).append(s)
    for s, g in game_of.items():
        if os.path.exists(f"blog/{s}.html"):
            group.setdefault(("game", g), []).append(s)
    for k in group:
        group[k].sort(key=lambda s: (not s.endswith("-story"), s))
    for path in sorted(glob.glob("blog/*.html")):
        slug = os.path.basename(path)[:-5]
        t = o = rd(path)
        m = re.search(r"<title>(.*?)</title>", t)
        if not m:
            continue
        title = short_title(m.group(1))
        t = re.sub(r"<title>.*?</title>", lambda _m: f"<title>{esc(title)}</title>", t, count=1)
        t = set_meta(t, "og:title", title)
        t = set_meta(t, "twitter:title", title)
        dm = re.search(r'<meta name="description" content="([^"]*)"', t)
        if dm:
            nd = trim_desc(dm.group(1))
            for k in ("description", "og:description", "twitter:description"):
                t = set_meta(t, k, nd)
        pm = re.search(r'\.\./([a-z0-9]+)-icon-pack\.html', t)
        pack = owner.get(slug) or (pm.group(1) if pm else None)
        t = fix_count(t, icon_count(pack) if pack else "3,300+")
        key = ("pack", owner[slug]) if slug in owner else ("game", game_of[slug]) if slug in game_of else None
        if key and key in group and "related-posts" in t:
            mine = group[key]
            others = [s for s in mine if s != slug]
            i = mine.index(slug) if slug in mine else 0
            pick = [mine[(i + k) % len(mine)] for k in range(1, len(mine))][:3] if len(mine) > 1 else []
            if key[0] == "pack":
                for sp in siblings(key[1], 2):
                    st = [s for s in group.get(("pack", sp), []) if s.endswith("-story")] or group.get(("pack", sp), [])
                    if st and st[0] not in pick:
                        pick.append(st[0])
                        break
            if key[0] == "game":
                guides_for = key[1]
            if pick:
                block = ('  <div class="related-posts">\n    <h3>Keep Reading</h3>\n    <div class="related-grid">\n'
                         + related_cards(pick) + '\n    </div>\n  </div>')
                t = re.sub(r'  <div class="related-posts">.*?</div>\s*</div>', lambda _m: block, t, count=1, flags=re.S)
        save(path, o, t)


GAMES = ["arsenal-rush", "capy-kingdom", "crypto-mining-tycoon", "crystal-garden", "hearthfield", "prism-bastion", "stardust-quarry", "tiny-legion", "tower-defense-kingdom", "void-swarm"]


def game_pass():
    owner, game_of = load_owner()
    for g in GAMES:
        path = f"{g}.html"
        if not os.path.exists(path):
            continue
        t = o = rd(path)
        vid = GAME_TRAILERS.get(g)
        txt = html.unescape(re.sub(r"<[^>]+>", "", re.search(r"<h1>(.*?)</h1>", t, re.S).group(1))).strip()
        if vid:
            t = re.sub(r'(<a href="https://www\.youtube\.com/watch\?v=)[^"]+(" target="_blank" rel="noopener"[^>]*>Trailer</a>)', lambda m: m.group(1) + vid + m.group(2), t)
            t = re.sub(r'(youtube-nocookie\.com/embed/)[^"?]+', lambda m: m.group(1) + vid, t)
        # JSON-LD
        blocks_raw = re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S)
        app = json.loads(blocks_raw[0])
        nested = app.pop("video", None)
        # keep the date already on the page: a re-shot trailer's date is set there, not in GAME_TRAILERS
        for b in blocks_raw[1:]:
            d = json.loads(b)
            if d.get("@type") == "VideoObject" and vid and vid in d.get("thumbnailUrl", ""):
                nested = dict(nested or {}, uploadDate=d["uploadDate"])
        app["@type"] = ["SoftwareApplication", "VideoGame"]
        page = f"{DOMAIN}/{g}.html"
        play = app.get("url") if "play.google.com" in app.get("url", "") else None
        if play:
            app["downloadUrl"] = play
            app["offers"]["url"] = play
        app["url"] = page
        app["inLanguage"] = LANGS
        blocks = [jsonld_block(app)]
        if vid:
            up = (nested or {}).get("uploadDate", "2026-12-13")
            name = app.get("name", txt)
            blocks.append(jsonld_block({
                "@context": "https://schema.org", "@type": "VideoObject", "name": f"{name} official trailer",
                "description": (nested or {}).get("description", f"Official trailer for {name}, an Android game by Mortek."),
                "thumbnailUrl": f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg", "uploadDate": up,
                "embedUrl": f"https://www.youtube.com/embed/{vid}", "contentUrl": f"https://www.youtube.com/watch?v={vid}"}))
        blocks.append(jsonld_block({
            "@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": DOMAIN + "/"},
                {"@type": "ListItem", "position": 2, "name": "Games and apps", "item": DOMAIN + "/games-and-apps.html"},
                {"@type": "ListItem", "position": 3, "name": app.get("name", txt), "item": page}]}))
        t = replace_ld(t, blocks)
        # Guides block
        slugs = sorted((s for s, gg in game_of.items() if gg == g and os.path.exists(f"blog/{s}.html")), key=lambda s: (not s.endswith("-story"), s))
        t = re.sub(r"[ \t]*<!-- game-guides:begin -->.*?<!-- game-guides:end -->\n?", "", t, flags=re.S)
        if slugs:
            cards = "\n".join(f'      <a href="blog/{s}.html" class="related-card">{card_picture(s)}<span class="related-badge">{esc(badge_of(s))}</span><h4>{esc(post_info(s))}</h4></a>' for s in slugs)
            gb = (f'  <!-- game-guides:begin -->\n  <section class="ip-posts fade-in" aria-label="Guides">\n    <h2>{esc(txt.split(":")[0])} guides</h2>\n'
                  f'    <div class="related-grid">\n{cards}\n    </div>\n  </section>\n  <!-- game-guides:end -->\n')
            t = t.replace("</main>", gb + "</main>", 1)
        save(path, o, t)


# --------------------------------------------------------------------------------------------------------- hub etc
def live_count():
    return sum(1 for f in glob.glob("*-icon-pack.html") if ip_common.is_live(f[: -len("-icon-pack.html")]))


def hub_pass():
    path = "icon-packs.html"
    t = o = rd(path)
    n = live_count()
    title = f"{n} Android Icon Packs for Nova, Lawnchair and More | Mortek"
    desc = f"{n} Android icon packs by Mortek with 3,300+ icons each, matching wallpapers and 16 languages. Works with Nova and Lawnchair. EUR 1,99 one time, no ads."
    t = re.sub(r"<title>.*?</title>", f"<title>{esc(title)}</title>", t, count=1)
    for k in ("og:title", "twitter:title"):
        t = set_meta(t, k, title)
    for k in ("description", "og:description", "twitter:description"):
        t = set_meta(t, k, desc)
    t = re.sub(r'("description": ")(?:\d+ )?Android icon packs by Mortek[^"]*"', lambda m: m.group(1) + desc.replace('"', "'") + '"', t, count=1)
    t = current_claims(t)
    # cards -> family sections
    cards = {}
    for m in re.finditer(ip_common.CARD_RE, t, re.S):
        cards[next(iter(ip_common.parse_cards(m.group(0))))] = m.group(0)
    if cards:
        # keep the live-cards staging grid (the hub builder adds new cards there) and drop old family sections
        t = re.sub(r"\n  <!-- FAMILIES:begin -->.*?<!-- FAMILIES:end -->\n", "", t, flags=re.S)
        t = re.sub(ip_common.CARD_RE, "", t, flags=re.S)
        secs, chips = [], ['<a class="chip" href="#all-packs" aria-current="true">All</a>']
        for key, (name, packs) in ip_common.FAMILIES.items():
            inner = [cards[pk] for pk in packs if pk in cards]
            if not inner:
                continue
            chips.append(f'<a class="chip" href="#{key}">{esc(name)}<b>{len(inner)}</b></a>')
            secs.append(f'  <section class="ip-family" id="{key}">\n    <h2>{esc(name)} icon packs</h2>\n    <div class="ip-grid">\n' + "".join(inner) + "    </div>\n  </section>\n")
        soon = t.count("ip-card-soon")
        if soon:
            chips.append(f'<a class="chip" href="#incoming">Coming soon<b>{soon}</b></a>')
        # search and chips: site.js filters the cards that are already in the page
        tools = ('  <div class="ip-tools" id="all-packs">\n'
                 f'    <div class="ip-search"><input type="search" id="ip-q" placeholder="Search {n + soon} packs by name" aria-label="Search icon packs by name" autocomplete="off" spellcheck="false"></div>\n'
                 '    <nav class="chip-row chip-row--scroll" aria-label="Icon packs by style">\n      ' + "\n      ".join(chips) + "\n    </nav>\n"
                 f'    <p class="ip-count" role="status">{n} packs on Google Play{f", {soon} coming soon" if soon else ""}</p>\n  </div>\n')
        guides = ('  <nav class="ip-guides" aria-labelledby="ip-guides-h">\n    <h2 id="ip-guides-h">Style guides</h2>\n    <div class="chip-row">\n      '
                  + "\n      ".join(f'<a class="chip" href="{f}">{p["nav"]} icon packs</a>' for f, p in build_style_pages.PAGES.items()) + "\n    </div>\n  </nav>\n")
        block = "\n  <!-- FAMILIES:begin -->\n" + tools + "".join(secs) + "  <!-- FAMILIES:end -->\n"
        end = t.index("<!-- /LIVE-CARDS -->")
        end = t.index("</div>\n", end) + len("</div>\n")
        t = t[:end] + block + t[end:]
        t = re.sub(r'  <nav class="ip-guides".*?</nav>\n', "", t, flags=re.S)
        t = t.replace("</main>", guides + "</main>", 1)
    t = re.sub(r'<noscript><style>(?:\.ip-search\{display:none\})?', "<noscript><style>.ip-search{display:none}", t, count=1)
    save(path, o, t)


def other_pass():
    p = "posts-src/blog_cards.html"
    t = o = rd(p)
    save(p, o, fix_count(t, "3,300+"))
    p = "blog.html"
    t = o = rd(p)
    title = "Blog: Android Icon Pack Guides, Game Tips and Books | Mortek"
    desc = "Guides for Android icon packs and Nova or Lawnchair setup, tips for our idle games and articles on mindset and habits from the Clarity Series books."
    t = re.sub(r"<title>.*?</title>", f"<title>{esc(title)}</title>", t, count=1)
    for k in ("og:title", "twitter:title"):
        t = set_meta(t, k, title)
    for k in ("description", "og:description", "twitter:description"):
        t = set_meta(t, k, desc)
    save(p, o, t)
    robots = '<meta name="robots" content="noindex,follow">'
    for p in glob.glob("terms/**/index.html", recursive=True):
        t = o = rd(p)
        if "noindex" not in t:
            t = t.replace("</head>", robots + "\n</head>", 1)
        save(p, o, t)


if __name__ == "__main__":
    miss = [f[: -len("-icon-pack.html")] for f in glob.glob("*-icon-pack.html") if not any(f[: -len("-icon-pack.html")] in v[1] for v in ip_common.FAMILIES.values())]
    assert not miss, f"packs without a family: {miss}"
    for f in sorted(glob.glob("*-icon-pack.html")):
        pack_pass(f[: -len("-icon-pack.html")])
    hub_pass()
    posts_pass()
    game_pass()
    other_pass()
    print(f"seo pass: {len(CHANGED)} files changed" + (": " + ", ".join(CHANGED) if len(CHANGED) <= 10 else ""))
