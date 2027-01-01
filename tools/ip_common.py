"""Shared pack lists and the live flag for the icon pack generators (pages, posts, hub).

Import it from a generator run with `python3 -I` like this:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import ip_common

Packs of a new wave are created from the Sushi page and read their images and store texts from
the icon pack repo (out/screenshots/<p>/en, out/feature/<p>/en.png, packs/<p>/store/icon_512.png,
out/wallpapers/<p>), not from out/store12. To add a wave: add a WAVEn list, append it to NEW_WAVES,
write its entries in posts-src/icon-packs/posts.json (with "wave": n and a "date"), run the pages,
posts and hub scripts.

Going live: add the pack to LIVE_PACKS and rerun the three scripts (pages, posts, hub). The page and post
then show the Google Play badge and link, the JSON-LD url becomes the Play URL, and the hub card moves
from the Incoming section to the live cards. Nothing else needs editing.
No em dashes.
"""

# Wave 4 (December 2026): created in Play Console, not on Google Play yet.
WAVE4 = ["diamondcut", "sakura", "chibimecha", "deepsea", "nebula", "planetatlas", "wintervillage", "frutiger",
         "goldbullion", "sterling", "terrarium", "lofidesk", "darkacademia", "platinum"]
WAVE4_DATE = "2026-12-07"
# Wave 5 (December 2026): signed AABs exist, not created in Play Console, no screenshots yet (only feature graphic,
# icon and wallpapers), so their pages have no gallery until out/screenshots/<p>/en exists.
WAVE5 = ["liquidglass", "opalpearl", "neumorphic", "vaporwave", "memphis80s", "inkwash", "chibiwitches",
         "chibiknights", "chibiastronauts", "chibiidolband", "skyisland", "fruitfaces", "kitchenfriends", "cactuspals",
         "heatsignature", "wayfinder"]
WAVE5_DATE = "2026-12-07"

# Wave 6 (December 2026): Premium Icon Studio styles, generic glyphs only (no redrawn brand icons, so no brand note on
# pages and posts), no screenshots, icon, feature graphic or wallpapers yet.
WAVE6 = ["decofan", "tangram", "datum", "sealwax", "rakedsand", "radiograph", "atomiclounge",
         "ivoryinstrument", "riverstone", "hazardgrade", "obsidianember", "overspray", "singlestroke",
         "slowmelt", "intaglio"]
WAVE6_DATE = "2026-12-13"

# Wave 7 (December 2026): not on Google Play yet (coming soon pages), 3,300+ icons per the store listings, same
# template as wave 6 (no brand note), screenshots v2.
WAVE7 = ["cloudfluff", "feltworld", "plasticine", "neonaura", "cyberhud", "fineline", "tattooflash", "risoprint",
         "popcomic", "dreamsky", "candypop", "hardcandy", "coloraura", "carrara"]
WAVE7_DATE = "2026-12-20"

# Wave 8 (December 2026): not on Google Play yet (coming soon pages), same template as wave 7. The trailers are
# private on YouTube, so enhance_pack_pages.py embeds none until a pack is in LIVE_PACKS. A pack without a built page
# (no screenshots or store art yet) is left out of the hub and the posts until its page exists.
WAVE8 = ["silvergold", "crystalclear", "snowedition", "darkedition", "purestyle", "fluiddreams", "shinebright",
         "cozyworld", "metaledge", "goldentouch", "mirrorshine", "frozenglass", "deepblack", "retrogaming",
         "luxurycraft"]
WAVE8_DATE = "2026-12-23"

# Waves 9 and 10 (January 2027): not on Google Play yet (coming soon pages), same template as wave 8, no trailers.
# goldentouch, mirrorshine and deepblack belong to wave 9 on Play but keep their pages in WAVE8.
WAVE9 = ["delfttile", "carvedjade", "guilloche", "suncatcher", "sundial", "dotmatrix", "herbarium", "plumage",
         "postmark", "kamon", "vista"]
WAVE10 = ["linescan", "edgelit", "lightwell"]
WAVE9_DATE = "2027-01-01"

NEW_WAVES = WAVE4 + WAVE5 + WAVE6 + WAVE7 + WAVE8 + WAVE9 + WAVE10

# Waves whose pages and posts carry no brand note (generic glyphs wording), and those with 3,300+ icons per pack.
GENERIC_WAVES = set(WAVE6) | set(WAVE7) | set(WAVE8) | set(WAVE9) | set(WAVE10)
BIG_PACKS = set(WAVE7) | set(WAVE8) | set(WAVE9) | set(WAVE10)

# Packs whose screenshots live in out/screenshots_v2 (waves 6 to 8 plus the two wave 6 concepts moved to wave 5).
SHOTS_V2_PACKS = GENERIC_WAVES | {"heatsignature", "wayfinder"}

# Packs of NEW_WAVES that are live on Google Play. Add a pack here after it is published.
WAVE6_LIVE = ["atomiclounge", "datum", "decofan", "obsidianember", "overspray", "rakedsand", "riverstone"]  # Play live 2026-12-21
WAVE6_LIVE2 = ["sealwax", "singlestroke", "tangram", "slowmelt", "intaglio"]  # Play live 2026-12-22 (ivoryinstrument still not live)
WAVE6_LIVE3 = ["radiograph"]  # Play live 2026-12-26
WAVE6_LIVE4 = ["ivoryinstrument"]  # Play live 2026-12-27
WAVE7_LIVE = ["coloraura", "cloudfluff", "hazardgrade", "feltworld", "candypop", "neonaura", "dreamsky", "risoprint",
              "tattooflash", "hardcandy", "cyberhud", "plasticine", "carrara", "fineline"]  # Play live 2026-12-28 (hazardgrade is a wave 6 pack)
LIVE_PACKS = set(WAVE4) | set(WAVE5) | set(WAVE6_LIVE) | set(WAVE6_LIVE2) | set(WAVE6_LIVE3) | set(WAVE6_LIVE4) | set(WAVE7_LIVE)  # wave 4 and all wave 5 packs live (vaporwave: Play web 200, 2026-12-22)

# Style families (SEO pass): hub sections and "similar packs" links. Order inside a family = nearest neighbours.
FAMILIES = {
    "glass": ("Glass and gloss", ["liquidglass", "frosted", "stained", "terrarium", "frutiger", "opalpearl", "hologram", "crystalclear", "frozenglass", "fluiddreams", "shinebright", "suncatcher"]),
    "metal": ("Metal, gold and gem", ["chrome", "sterling", "platinum", "goldbullion", "gilded", "diamondcut", "gems", "circuit", "hazardgrade", "silvergold", "goldentouch", "metaledge", "mirrorshine", "guilloche"]),
    "stone": ("Stone, marble and ceramic", ["carrara", "terrazzo", "rakedsand", "riverstone", "ceramic", "japandi", "obsidianember", "marquetry", "delfttile", "carvedjade", "sundial"]),
    "craft": ("Clay, felt, paper and fabric", ["clay", "plasticine", "feltworld", "woolly", "leather", "origami", "papercut", "stickers", "spellbook", "luxurycraft", "herbarium", "lightwell"]),
    "candy": ("Candy, sweets and food", ["gummy", "candypop", "hardcandy", "mochi", "sushi", "boba", "fruitfaces", "kitchenfriends"]),
    "sky": ("Cloud, sky and space", ["cloudpets", "cloudfluff", "dreamsky", "skyisland", "nebula", "planetatlas", "deepsea"]),
    "neon": ("Neon, retro and tech", ["neon", "neonaura", "cyberhud", "vaporwave", "memphis80s", "atomiclounge", "pixel", "voxel", "heatsignature", "radiograph", "datum", "neumorphic", "coloraura", "overspray", "darkedition", "deepblack", "retrogaming", "dotmatrix", "linescan", "edgelit"]),
    "chibi": ("Chibi and kawaii character", ["chibiastronauts", "chibiidolband", "chibiknights", "chibimecha", "chibiwitches", "kawaii", "sakura", "robots", "cactuspals"]),
    "animals": ("Cute animal and creature", ["axolotl", "capybara", "catcafe", "critters", "dinos", "dragons", "pups", "ocean", "balloon", "plumage"]),
    "ink": ("Ink, line art and print", ["inkwash", "woodblock", "watercolour", "risoprint", "tattooflash", "popcomic", "fineline", "singlestroke", "chalk", "intaglio", "decofan", "sealwax", "tangram", "ivoryinstrument", "slowmelt", "purestyle", "postmark", "kamon"]),
    "cozy": ("Cozy world and scene", ["cozyisland", "wintervillage", "lofidesk", "darkacademia", "wayfinder", "cozyworld", "snowedition", "vista"]),
}

PLAY_URL = "https://play.google.com/store/apps/details?id=com.mortek.icons."


def page_name(page):
    """Store name of a pack from the <h1> of its page (the <title> is the SEO title written by seo_pass.py)."""
    import html, re
    h1 = re.search(r"<h1>(.*?)</h1>", page, re.S).group(1)
    return html.unescape(re.sub(r"<[^>]+>", "", h1)).strip()


def is_live(pack):
    """True for every older pack (all live) and for new-wave packs listed in LIVE_PACKS."""
    return pack not in NEW_WAVES or pack in LIVE_PACKS


def incoming():
    return [p for p in NEW_WAVES if not is_live(p)]


def live_pack_ids(site_dir):
    """The packs that count as live for blog extras: every pack page except the wave 5 packs (55 of 69)."""
    import glob, os
    ids = sorted(os.path.basename(f)[: -len("-icon-pack.html")] for f in glob.glob(os.path.join(site_dir, "*-icon-pack.html")))
    return [p for p in ids if p not in WAVE5 and p not in WAVE6 and p not in WAVE7 and p not in WAVE8 and p not in WAVE9 and p not in WAVE10]


def card_img(src):
    """The picture on top of a blog card (.related-card); src as written on the blog card, relative to the site root."""
    return f'<img class="related-card-img" src="{src}" alt="" width="800" height="400" loading="lazy" decoding="async">'


def game_icon(slug, width):
    """Path of the small WebP icon of a game, "apps/void%20swarm/app_icon-160.webp". New art gets a new file name
    (app_icon_v2.png, app_icon_v3.png, the old file goes) so no browser cache shows the old icon."""
    import glob, os
    src = sorted(glob.glob(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "apps", slug.replace("-", " "), "app_icon*.png")))[-1]
    return f"apps/{slug}/{os.path.basename(src)[:-4]}-{width}.webp".replace("-", "%20", slug.count("-"))


_media = None


def pack_media(pack):
    """{key: {"file", "src"}} of the current art of a pack (tools/build_pack_media.py writes tools/pack_media.json)."""
    global _media
    if _media is None:
        import json, os
        f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pack_media.json")
        _media = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {}
    return _media.get(pack, {})


# Current store screenshots of the older packs (not SHOTS_V2_PACKS): their fixed-name shots/<slot>-540.webp files are
# outdated ("2,900+" in the picture), pack_media.json lists the current ones. There is no newer Apply tab shot.
NOW_ALT = {
    "hero": "the pack name over a scatter of its icons",
    "wall": "a tilted wall of its icons under the icon count",
    "screen": "rows of its icons in a framed panel under a short headline",
    "craft": "one icon up close with a magnified detail",
    "colours": "folder icons in different tile colours above a row of colour dots",
    "wallpapers": "three of its wallpapers side by side",
    "search": "the search box and colour filters above rows of icons, with larger icons around them",
    "request": "the Icon request screen beside a home screen, with larger icons around them",
}


def shot_now(pack, slot):
    """(path, width, height) of the current screenshot `slot` (a NOW_ALT key) of an older pack, else None."""
    f = pack_media(pack).get(f"shot-{slot}")
    if pack in SHOTS_V2_PACKS or not f or f["file"].endswith("-540.webp"):
        return None
    return f"apps/icon-packs/{pack}/{f['file']}", 480, 853


def shot_alt(name, slot):
    return f"{name}: {NOW_ALT[slot]}"


# The fixed-name shots/<slot>-540.webp of the SHOTS_V2 packs (the slot names are older than the pictures): what each one
# shows, as on the pack pages, and captions that are true for it. Several captions per slot keep the posts apart.
V2_ALT = {
    "before-after": "rows of the pack's icons in a framed panel",
    "preview": "a wall of the pack's icons",
    "wallpapers": "the matching wallpapers and live wallpapers",
}
V2_CAPTIONS = {
    "before-after": [
        "{0} icons lined up in rows inside one frame.", "A framed block of {0} icons, a good check of how they mix.",
        "Familiar apps in the {0} style, row after row.", "Side by side, the {0} tiles show how they hold together.",
        "A panel full of {0} icons under a short headline.", "Rows of {0} tiles, close enough to compare colours.",
        "Here the {0} set sits in neat rows.", "Several dozen {0} icons gathered in a single panel.",
        "The {0} look repeated across a whole framed grid.", "Each tile differs a little, yet the rows read as {0}.",
        "An orderly grid of {0} drawings.",
    ],
    "preview": [
        "A slanted wall of {0} icons under the size of the set.", "The {0} collection shown as one big tilted spread.",
        "How large {0} is, with a diagonal crowd of its icons.", "{0} tiles running at an angle below the icon count.",
        "A sweep across many {0} icons at once.", "The count on top, a tilted field of {0} tiles underneath.",
        "Diagonal rows give a sense of how far the {0} set goes.", "Lots of {0} symbols packed into one leaning wall.",
        "A wider sample of {0}, tipped to fit more in.", "Tile after tile of {0}, under the headline number.",
        "The breadth of {0} in a single angled view.", "A crowd of {0} icons leaning across the frame.",
        "Plenty of {0} symbols at a glance.",
    ],
    "wallpapers": [
        "Three of the {0} wallpapers next to each other.", "A trio of backdrops that come with {0}.",
        "Wallpapers from {0}; the play button marks a live one.", "Three {0} backdrops, with room for your icons.",
        "A sample of the still and live wallpapers in {0}.", "Behind the icons: three scenes from {0}.",
        "{0} brings backdrops like these three.", "Three ways to fill the background with {0}.",
        "Matching art from {0}, shown three at a time.",
    ],
}
# every pack whose posts use these pictures, sorted, so the caption of a pack does not change between runs
_V2_ORDER = sorted(SHOTS_V2_PACKS)


def v2_caption(pack, slot, short):
    pool = V2_CAPTIONS[slot]
    return pool[_V2_ORDER.index(pack) % len(pool)].format(short)


def pack_icon(pack):
    """Path of the current app icon of a pack: the file name changes with the art."""
    return f"apps/icon-packs/{pack}/" + pack_media(pack).get("icon", {"file": "icon.webp"})["file"]


# ---- Icon pack cards (icon-packs.html, the style pages and the home page; css: .ip-card)
CARD_RE = r' *<article class="ip-card">\n.*?\n *</article>\n'


def pack_card(pack, name, tagline="", ind="    "):
    """Card of a pack; name and tagline are HTML-escaped text. The whole card links to the pack page, a live pack also
    has a Google Play link. The price and "live" are said once per page, a card only says when a pack is coming soon."""
    if tagline.endswith(" icon pack"):
        tagline = tagline[: -len(" icon pack")]
    live = is_live(pack)
    rows = [f'<article class="ip-card{"" if live else " ip-card-soon"}">',
            f'  <a class="ip-link" href="{pack}-icon-pack.html"><img class="ip-icon" src="{pack_icon(pack)}" alt="" width="112" height="112" loading="lazy" decoding="async"><h3>{name}</h3></a>']
    if tagline:
        rows.append(f"  <p>{tagline}</p>")
    rows.append(f'  <a class="ip-play" href="{PLAY_URL}{pack}" target="_blank" rel="noopener" aria-label="Get {name} on Google Play">Google Play</a>'
                if live else '  <span class="ip-soon">Coming soon</span>')
    return "".join(f"{ind}{r}\n" for r in rows + ["</article>"])


def parse_cards(page):
    """{pack: (name, tagline)} of the live cards in a page, in page order, HTML-escaped as they are in the page."""
    import re
    out = {}
    for c in re.findall(CARD_RE, page, re.S):
        pack = re.search(r'href="([a-z0-9]+)-icon-pack\.html"', c).group(1)
        tagline = re.search(r"<p>(.*?)</p>", c, re.S)
        out[pack] = (re.search(r"<h[23][^>]*>(.*?)</h[23]>", c, re.S).group(1), tagline.group(1) if tagline else "")
    return out


# ---- YouTube click-to-load (site.js swaps the link for the player on a click; without script the link opens YouTube)
def yt_id(embed):
    """Playlist id or video id of an embed url."""
    return embed.split("list=")[1].split("&")[0] if "list=" in embed else embed.split("/embed/")[1].split("?")[0]


def yt_poster(embed):
    """Local still (tools/build_media.py). The v- prefix matters: Jekyll drops files that start with an underscore."""
    return f"apps/video-posters/v-{yt_id(embed)}.webp"


def yt_lite(embed, title, prefix="", tall=False):
    """Click-to-load block for an embed url; `title` is HTML-escaped text, `prefix` the way to the site root."""
    embed = embed.replace("https://www.youtube.com/embed/", "https://www.youtube-nocookie.com/embed/")
    link = ("https://www.youtube.com/playlist?list=" if "list=" in embed else "https://www.youtube.com/watch?v=") + yt_id(embed)
    w, h = (360, 640) if tall else (640, 360)
    return (f'<a class="yt-lite" href="{link}" data-embed="{embed}" data-title="{title}" target="_blank" rel="noopener" aria-label="Play video: {title}">'
            f'<img src="{prefix}{yt_poster(embed)}" alt="" width="{w}" height="{h}" loading="lazy" decoding="async">'
            '<span class="yt-lite-play" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M8 5v14l11-7z"/></svg></span></a>')
