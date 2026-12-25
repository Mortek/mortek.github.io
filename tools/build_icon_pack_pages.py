#!/usr/bin/env python3
"""Rebuild the icon pack landing pages from the icon pack repo (store texts and screenshots).

Run: python3 -I tools/build_icon_pack_pages.py [--force] [--no-images] [pack ...]

For every <pack>-icon-pack.html in the site root whose pack exists in the icon pack repo
(default ~/Projects/mortek-icon-packs, override with ICONPACKS_REPO):
  * images: the 8 English store screenshots (out/screenshots/<pack>/en/01..08) become WebP in
    apps/icon-packs/<pack>/shots/<slot>-360.webp and -540.webp (srcset), and the 12 wallpapers
    (out/wallpapers/<pack>/wallpaper_NN.webp) become small thumbnails in apps/icon-packs/<pack>/wp/NN.webp.
    A file is only rewritten when its source is newer (or with --force), so re-running after the
    screenshots are re-shot is cheap.
  * text: packs/<pack>/store/listing_seo/en/short.txt (meta descriptions, JSON-LD) and full.txt
    (the "About this icon pack" section) are rendered into the page.
  * the page: everything between <!-- ip:begin --> and <!-- ip:end --> is generated (gallery,
    feature cards, wallpapers, about text, launcher note). The first run inserts the markers.
The head, title, h1, trailer, blog link and hub link of each page are kept as they are.
No em dashes anywhere. Nothing is pushed by this script.
"""
import html
import json
import os
import re
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ip_common  # noqa: E402  (pack lists and the LIVE_PACKS flag)
from ip_common import NEW_WAVES, WAVE4_DATE, WAVE5_DATE, is_live  # noqa: E402

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.environ.get("ICONPACKS_REPO", os.path.expanduser("~/Projects/mortek-icon-packs"))
DOMAIN = "https://mortek.github.io"
PRICE = "1.99"

# slot file prefix, shown order, alt text part
SHOTS = [
    ("02_preview", "preview", "the icon preview with every icon of the pack"),
    ("05_before_after", "before-after", "a before and after of the home screen"),
    ("04_drawer", "drawer", "the pack's icons in the app drawer"),
    ("03_folder", "folder", "the pack's icons in a launcher folder"),
    ("08_wallpapers", "wallpapers", "the Wallpapers tab with the classic wallpapers"),
    ("01_home", "home", "the home tab, the app dashboard"),
    ("06_apply", "apply", "the Apply tab for one-tap setup in your launcher"),
    ("07_request", "request", "the Request tab for icons that are still missing"),
]
# Wave 6 screenshots v2 (out/screenshots_v2/<pack>/<lang>/): same slot names as above so pages and posts keep working
SHOTS_V2 = [
    ("02_icon_wall", "preview", "a wall of the pack's icons"),
    ("03_every_app", "before-after", "the pack's icons on a themed home screen"),
    ("04_craft", "drawer", "a close look at how the pack's icons are drawn"),
    ("05_colours", "folder", "the colour variants of the pack"),
    ("08_wallpapers", "wallpapers", "the Wallpapers tab with the matching wallpapers"),
    ("01_hero", "home", "the pack's icons around the app icon"),
    ("06_search", "apply", "the search tab to find any icon in the set"),
    ("07_request", "request", "the Request tab for icons that are still missing"),
]
WIDTHS = (360, 540)

# Packs added in the December 2026 big update (3,219 icons, classic + premium + live wallpapers, 16 languages).
# Their pages are created by create_page() from the Sushi page and use the newer texts.
MODERN = ["axolotl", "boba", "capybara", "catcafe", "cloudpets", "cozyisland", "dinos", "dragons",
          "hologram", "mochi", "ocean", "pixel", "pups", "robots"]
# False: the 14 pages say only what is live on Google Play production (12 matching wallpapers).
# Set True after the 1.1.2 update is promoted (3,200+ icons, premium and live wallpapers per the update report), rerun.
UPDATE_LIVE = True
ICONS_TXT = "3,200+"  # true count is 3,219 per pack_facts.json (the old 3,250+ claim was too high)
BRAND_NOTE = ("<p>The pack also includes redrawn icons for the top 250 most used apps and games, such as Facebook, Instagram, "
              "YouTube, WhatsApp and TikTok, in the style of the pack. They are our own drawings, not official logos, "
              "and we are not affiliated with these companies.</p>")


def rd(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def wr(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def stale(src, dst, force):
    return force or not os.path.exists(dst) or os.path.getmtime(src) > os.path.getmtime(dst)


def build_images(pack, force):
    """Returns (list of shot slots present, list of wallpaper numbers present)."""
    out = os.path.join(SITE, "apps", "icon-packs", pack)
    shots, wps = [], []
    sd = os.path.join(REPO, "out", "screenshots", pack, "en")
    if pack in MODERN:
        sd = os.path.join(REPO, "out", "store12", pack, "screenshots", "en")
    if pack in ip_common.SHOTS_V2_PACKS:  # wave 6 screenshots v2 live in out/screenshots_v2
        sd = os.path.join(REPO, "out", "screenshots_v2", pack, "en")
    os.makedirs(os.path.join(out, "shots"), exist_ok=True)
    for prefix, slot, _ in (SHOTS_V2 if pack in ip_common.SHOTS_V2_PACKS else SHOTS):
        src = os.path.join(sd, prefix + ".png")
        if not os.path.exists(src):
            continue
        shots.append(slot)
        for w in WIDTHS:
            dst = os.path.join(out, "shots", f"{slot}-{w}.webp")
            if stale(src, dst, force):
                im = Image.open(src).convert("RGB")
                h = round(im.height * w / im.width)
                im.resize((w, h), Image.LANCZOS).save(dst, "WEBP", quality=76, method=6)
    feat = os.path.join(REPO, "out", "feature", pack, "en.png")  # current English feature graphic
    if not os.path.exists(feat) and pack in NEW_WAVES:  # wave 5: only the pack's own store feature graphic exists so far
        feat = os.path.join(REPO, "packs", pack, "store", "feature_1024x500.png")
    if pack in MODERN:
        feat = os.path.join(REPO, "out", "store12", pack, "feature", "en.png")
        ic = os.path.join(REPO, "out", "store12", pack, "icon_512.png")
        dst = os.path.join(out, "icon.webp")
        if os.path.exists(ic) and stale(ic, dst, force):
            Image.open(ic).convert("RGBA").resize((256, 256), Image.LANCZOS).save(dst, "WEBP", quality=85, method=6)
    if pack in NEW_WAVES:  # new waves: icon from the pack's store folder, screenshots and feature graphic from out/
        ic = os.path.join(REPO, "packs", pack, "store", "icon_512.png")
        dst = os.path.join(out, "icon.webp")
        if os.path.exists(ic) and stale(ic, dst, force):
            Image.open(ic).convert("RGBA").resize((256, 256), Image.LANCZOS).save(dst, "WEBP", quality=85, method=6)
    if os.path.exists(feat):
        dst = os.path.join(out, "banner.webp")
        if stale(feat, dst, force):
            Image.open(feat).convert("RGB").resize((1024, 500), Image.LANCZOS).save(dst, "WEBP", quality=80, method=6)
    wd = os.path.join(REPO, "out", "wallpapers", pack)
    os.makedirs(os.path.join(out, "wp"), exist_ok=True)
    for n in range(1, 13):
        src = os.path.join(wd, f"wallpaper_{n:02d}.webp")
        if not os.path.exists(src):
            continue
        wps.append(n)
        dst = os.path.join(out, "wp", f"{n:02d}.webp")
        if stale(src, dst, force):
            im = Image.open(src).convert("RGB")
            im.resize((180, round(im.height * 180 / im.width)), Image.LANCZOS).save(dst, "WEBP", quality=70, method=6)
    return shots, wps


def icons_txt(pack):
    """Icon count wording: 3,200+ everywhere, 3,100+ for kawaii, 3,300+ for waves 7 and 8."""
    if pack in ip_common.BIG_PACKS:  # wave 7 and 8 store listings say more than 3,300
        return "3,300+"
    return "3,100+" if pack == "kawaii" else ICONS_TXT  # kawaii has 3,184 icons, every other pack 3,219 (pack_facts.json)


def updated(pack):
    """True when the page uses the current numbers (3,200+ icons, classic, premium and live wallpapers): MODERN and all older live packs."""
    return UPDATE_LIVE and (pack in MODERN or pack not in ip_common.NEW_WAVES)


def read_listing(pack):
    for folder in ("listing_seo3", "listing_seo", "listing_seo2", "listing"):
        d = os.path.join(REPO, "packs", pack, "store", folder, "en")
        if os.path.exists(os.path.join(d, "full.txt")):
            break
    short, full = rd(os.path.join(d, "short.txt")).strip(), rd(os.path.join(d, "full.txt")).strip()
    if UPDATE_LIVE:  # every pack has 3,200+ icons (pack_facts.json), also the wave 4 and 5 packs
        n = icons_txt(pack)
        short, full = [re.sub(r"2,900|3,100|3,200", n.rstrip("+"), x.replace("2,900+", n)) for x in (short, full)]
        short, full = [re.sub(r"\b(3,(?:250|200))\+\+", r"\1+", x) for x in (short, full)]
    return short, full


HEAD_RE = re.compile(r"^[A-Z][A-Z0-9 ,'&/-]{2,}$")


def render_full(full):
    """Store full description to HTML: intro paragraph, headings, lists, paragraphs."""
    blocks = re.split(r"\n\s*\n", full)
    out, first = [], True
    lines = []
    for b in blocks:
        lines.extend(b.split("\n"))
        lines.append("")
    i, listtype, buf = 0, None, []

    def flush():
        nonlocal listtype, buf
        if buf:
            out.append(f"<{listtype}>\n" + "\n".join(f"<li>{x}</li>" for x in buf) + f"\n</{listtype}>")
        listtype, buf = None, []

    def nxt(j):
        while j < len(lines) and not lines[j].strip():
            j += 1
        return lines[j].strip() if j < len(lines) else ""

    for idx, raw in enumerate(lines):
        line = raw.strip()
        if not line:
            flush()
            continue
        esc = html.escape(line, quote=True)
        m = re.match(r"^(\d+)\.\s+(.*)$", line)
        b = re.match(r"^[-*•]\s+(.*)$", line)
        if m:
            if listtype not in (None, "ol"):
                flush()
            listtype = "ol"
            buf.append(html.escape(m.group(2), quote=True))
            continue
        if b:
            if listtype not in (None, "ul"):
                flush()
            listtype = "ul"
            buf.append(html.escape(b.group(1), quote=True))
            continue
        flush()
        prev_blank = idx == 0 or not lines[idx - 1].strip()
        following = nxt(idx + 1)
        short_title = bool(
            len(line) < 42 and prev_blank and out and following and not re.search(r"[.!?:]$", line)
        ) or bool(HEAD_RE.match(line) and out)
        if short_title:
            out.append(f"<h3>{html.escape(line[0] + line[1:].lower(), quote=True)}</h3>")
        elif first:
            out.append(f'<p class="ip-lead">{esc}</p>')
            first = False
        else:
            out.append(f"<p>{esc}</p>")
    flush()
    return "\n".join(out)


def split_title(page):
    return ip_common.page_name(page)


# shots/<slot>-540.webp name to the key of the current screenshot of an older pack (ip_common.shot_now)
NOW_KEY = {"home": "hero", "preview": "wall", "before-after": "screen", "drawer": "craft", "folder": "colours",
           "wallpapers": "wallpapers", "apply": "search", "request": "request"}


def img_tag(pack, slot, alt, lazy=True, sizes="(min-width:760px) 22vw, 62vw"):
    now = ip_common.shot_now(pack, NOW_KEY[slot])
    if now:
        attrs = 'loading="lazy" decoding="async"' if lazy else 'fetchpriority="high"'
        title = alt.rsplit(", ", 1)[0]
        return f'<img src="{now[0]}" alt="{html.escape(ip_common.shot_alt(title, NOW_KEY[slot]), quote=True)}" width="{now[1]}" height="{now[2]}" {attrs}>'
    base = f"apps/icon-packs/{pack}/shots/{slot}"
    w1, w2 = WIDTHS
    attrs = 'loading="lazy" decoding="async"' if lazy else 'fetchpriority="high"'
    return (f'<img src="{base}-{w2}.webp" srcset="{base}-{w1}.webp {w1}w, {base}-{w2}.webp {w2}w" sizes="{sizes}" '
            f'alt="{html.escape(alt, quote=True)}" width="{w2}" height="960" {attrs}>')


def wallpaper_kinds(pack):
    """(has_live) from the big update report; every pack in it has classic and premium wallpapers."""
    for line in rd(os.path.join(REPO, "docs", "handoff", "packs_update_report.md")).splitlines():
        cells = [c.strip() for c in line.split("|")]
        if len(cells) > 3 and cells[1] == pack:
            return "live" in cells[2]
    return True  # pack_facts.json: every older live pack has 3 live wallpapers


def modern_wall_note(pack):
    if wallpaper_kinds(pack):
        return ("Besides the 12 classic wallpapers, the Wallpapers tab has premium wallpapers and live wallpapers "
                "that move, all made to go with the icons.")
    return ("Besides the 12 classic wallpapers, the Wallpapers tab has premium wallpapers made to go with the icons. "
            "A live wallpaper for this pack is not available yet.")


def block(pack, title, shots, wps, full, short):
    modern = updated(pack)
    alts = {slot: alt for _, slot, alt in SHOTS}
    gal = "\n".join(
        "      " + img_tag(pack, s, f"{title}, {alts[s]}", lazy=(i > 1))
        for i, s in enumerate(shots)
    )
    wall = "\n".join(
        f'      <img src="apps/icon-packs/{pack}/wp/{n:02d}.webp" alt="{html.escape(title, quote=True)} wallpaper {n} of 12" width="180" height="400" loading="lazy" decoding="async">'
        for n in wps
    )
    wall_sec = f"""
  <section class="ip-wallpapers fade-in">
    <h2>{"12 classic wallpapers" if modern else "12 matching wallpapers"}</h2>
    <p>Every wallpaper is made to go with the icons. Set one for the home screen, the lock screen or both, straight from the app.{(" " + modern_wall_note(pack)) if modern else ""}</p>
    <div class="ip-wall-strip">
{wall}
    </div>
  </section>
""" if wps else ""
    feats = [
        ("&#127912;", f"{icons_txt(pack)} icons", "Every icon in one hand-made style, and apps not drawn yet keep their own icon on a matching tile, where the launcher supports it"),
        ("&#127748;", "Matching wallpapers" if modern or pack in ip_common.GENERIC_WAVES else "12 matching wallpapers", ("Classic, premium and live wallpapers: set one for the home screen, the lock screen or both from inside the app" if modern and wallpaper_kinds(pack) else "Classic and premium wallpapers: set one for the home screen, the lock screen or both from inside the app") if modern else "Set a wallpaper for the home screen, the lock screen or both from inside the app"),
        ("&#127763;", "Dark and light", "Switch between light and dark with the toggle in the app, or let it follow your phone"),
        ("&#128241;", "Works with your launcher", "Nova, Lawnchair, Niagara, Smart, Apex and ADW launchers all take icon packs: open the app and press Apply"),
        ("&#128179;", f"One-time EUR {PRICE}", "Pay once on Google Play, no subscription and no in-app purchases to unlock icons"),
        ("&#128683;", "No ads, no analytics", "The app goes online for icon requests, messages to the maker and their replies"),
    ]
    fhtml = "\n".join(
        f'''    <div class="feature fade-in">
      <div class="emoji" aria-hidden="true">{e}</div>
      <strong>{t}</strong>
      <p>{d}</p>
    </div>''' for e, t, d in feats)
    gal_sec = f"""  <section class="ip-gallery-wrap fade-in" aria-label="App screenshots">
    <h2>Screenshots</h2>
    <div class="ip-gallery">
{gal}
    </div>
  </section>

""" if shots else ""  # no screenshots yet: no gallery section, no broken images
    return f"""<!-- ip:begin -->
{gal_sec}  <div class="features ip-features">
{fhtml}
  </div>
{wall_sec}
  <section class="fade-in ip-about">
    <h2>About this icon pack</h2>
{render_full(full)}
    {"" if pack in ip_common.GENERIC_WAVES else BRAND_NOTE}
  </section>

  <section class="fade-in ip-note">
    <h2>Which launcher do I need?</h2>
    <p>Icon packs work through a launcher that supports them, such as Nova Launcher, Lawnchair, Niagara, Smart Launcher, Apex Launcher or ADW Launcher. Install one, set it as your home app, open {html.escape(title.split(":")[0])} and press Apply for your launcher.</p>
    <p><strong>Samsung phone?</strong> One UI Home has no icon pack setting of its own. You can check whether Theme Park, a module of Samsung's Good Lock app, offers this pack on your phone. If it does not, or Good Lock is not available to you, use one of the launchers above.</p>
  </section>
  <!-- ip:end -->"""


def jsonld(pack, title, short, shots, page):
    live = is_live(pack)
    data = {
        "@context": "https://schema.org",
        "@type": "SoftwareApplication",
        "name": title,
        "operatingSystem": "Android",
        "applicationCategory": "DesignApplication",
        "description": short,
        "image": f"{DOMAIN}/apps/icon-packs/{pack}/icon.webp",
        "screenshot": [f"{DOMAIN}/" + (ip_common.shot_now(pack, NOW_KEY[s]) or (f"apps/icon-packs/{pack}/shots/{s}-540.webp",))[0] for s in shots],
        "offers": {"@type": "Offer", "price": PRICE, "priceCurrency": "EUR"},
        "author": {"@type": "Organization", "name": "Mortek"},
        # a pack that is not on Google Play yet points at its own page, never at a store listing that does not exist
        "url": ip_common.PLAY_URL + pack if live else f"{DOMAIN}/{pack}-icon-pack.html",
    }
    if not shots:
        del data["screenshot"]
    if not live:
        data["offers"]["availability"] = "https://schema.org/PreOrder"
    return '<script type="application/ld+json">\n' + json.dumps(data, indent=2, ensure_ascii=False) + "\n</script>"


def status_block(pack, title):
    """Price line and store badge of a new-wave page: Play badge when live, 'Coming soon' text otherwise."""
    t = html.escape(title, quote=True)
    if is_live(pack):
        return (f'<p>Android icon pack, one-time purchase of &euro;{PRICE} on Google Play, no ads, no subscription.</p>\n'
                f'  <a class="store-badge" href="{ip_common.PLAY_URL}{pack}" target="_blank" rel="noopener" aria-label="Get {t} on Google Play">\n'
                f'    <img src="https://play.google.com/intl/en_us/badges/static/images/badges/en_badge_web_generic.png" alt="Get it on Google Play" width="646" height="250" loading="lazy">\n'
                f'  </a>')
    return (f'<p>Android icon pack, coming to Google Play as a one-time purchase of &euro;{PRICE}, no ads, no subscription.</p>\n'
            f'  <span class="coming-soon-badge">Coming soon on Google Play</span>')


STATUS_RE = re.compile(r'<p>Android icon pack, [^\n]*</p>\n  (?:<a class="store-badge".*?</a>|<span class="coming-soon-badge">.*?</span>)', re.S)


ROBOTS_TAG = '<meta name="robots" content="noindex,follow">'


def set_robots(page, live):
    """Coming soon pages are thin near-duplicates: noindex until the pack is live, then the tag is removed."""
    page = page.replace(ROBOTS_TAG + "\n", "")
    if not live:
        page = page.replace('<meta name="theme-color"', ROBOTS_TAG + '\n<meta name="theme-color"', 1)
    return page


def add_to_sitemap(pack):
    p = os.path.join(SITE, "sitemap.xml")
    s, loc = rd(p), f"{DOMAIN}/{pack}-icon-pack.html"
    date = ip_common.WAVE8_DATE if pack in ip_common.WAVE8 else ip_common.WAVE7_DATE if pack in ip_common.WAVE7 else ip_common.WAVE6_DATE if pack in ip_common.WAVE6 else (WAVE5_DATE if pack in ip_common.WAVE5 else WAVE4_DATE)
    if loc not in s:
        wr(p, s.replace("</urlset>", f"  <url>\n    <loc>{loc}</loc>\n    <lastmod>{date}</lastmod>\n    <priority>0.5</priority>\n  </url>\n</urlset>"))


def create_page(pack):
    """New pack page: the Sushi page is the template; the generated block, metas and JSON-LD are filled by patch()."""
    cfg = json.load(open(os.path.join(REPO, "packs", pack, "config.json"), encoding="utf-8"))
    d = os.path.join(REPO, "packs", pack, "store", "listing_seo2", "en")
    if not os.path.exists(d):
        d = os.path.join(REPO, "packs", pack, "store", "listing", "en")
    name = rd(os.path.join(d, "title.txt")).strip()  # e.g. "Axolotl Bubbles Icon Pack"
    # the page name is always the Play listing title (title.txt), e.g. "Liquid Glass: Frosted Icons" or "Axolotl Bubbles Icon Pack"
    if ": " in name:
        head, tail = name.split(": ", 1)
        h1 = f"<h1>{html.escape(head)}: <span>{html.escape(tail)}</span></h1>"
    else:
        assert name.endswith(" Icon Pack"), name
        h1 = f"<h1>{html.escape(name[: -len(' Icon Pack')])} <span>Icon Pack</span></h1>"
    tagline = cfg["tagline"]
    page = rd(os.path.join(SITE, "sushi-icon-pack.html"))
    page = page.replace("sushi", pack).replace("Sushi Icon Pack", html.escape(name))
    page = re.sub(r"<h1>.*?</h1>", lambda _m: h1, page, count=1)
    page = re.sub(r'(<p class="tagline">\s*)[^<]*?(\s*<a href="https://mortek.github.io/privacy)',
                  lambda m: m.group(1) + html.escape(tagline[0].upper() + tagline[1:]) + "." + m.group(2), page, count=1)
    if not os.path.isdir(os.path.join(SITE, "terms", f"{pack}-icon-pack")):  # e.g. capybara has no terms page yet
        page = re.sub(r'\n\s*<a href="https://mortek.github.io/terms/[^"]*"[^>]*>Terms</a>', "", page)
    wr(os.path.join(SITE, f"{pack}-icon-pack.html"), page)
    return name


def patch(pack, force, images):
    path = os.path.join(SITE, f"{pack}-icon-pack.html")
    if (pack in MODERN or pack in NEW_WAVES) and not os.path.exists(path):
        create_page(pack)
    page = rd(path)
    title = split_title(page)
    if images:
        shots, wps = build_images(pack, force)
    else:
        shots = [s for _, s, _ in SHOTS if os.path.exists(os.path.join(SITE, "apps/icon-packs", pack, "shots", f"{s}-540.webp"))]
        wps = [n for n in range(1, 13) if os.path.exists(os.path.join(SITE, "apps/icon-packs", pack, "wp", f"{n:02d}.webp"))]
    short, full = read_listing(pack)
    assert "—" not in short + full, f"{pack}: em dash in the store text"
    esc = html.escape(short, quote=True)
    page = re.sub(r'(<meta name="description" content=")[^"]*"', lambda m: m.group(1) + esc + '"', page, count=1)
    page = re.sub(r'(<meta property="og:description" content=")[^"]*"', lambda m: m.group(1) + esc + '"', page, count=1)
    page = re.sub(r'(<meta name="twitter:description" content=")[^"]*"', lambda m: m.group(1) + esc + '"', page, count=1)
    page = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: jsonld(pack, title, short, shots, page), page, count=1, flags=re.S)
    new = block(pack, title, shots, wps, full, short)
    if "<!-- ip:begin -->" in page:
        a = page.index("<!-- ip:begin -->")
        b = page.index("<!-- ip:end -->") + len("<!-- ip:end -->")
    else:
        a = page.index('<div class="screenshot-slider')
        a = page.rindex("\n", 0, a) + 1 + 2  # keep the two-space indent
        mark = page.index("<h2>About this icon pack</h2>")
        b = page.index("</section>", mark) + len("</section>")
    page = page[:a] + new + page[b:]
    if pack in NEW_WAVES:
        page = STATUS_RE.sub(lambda m: status_block(pack, title), page, count=1)
        page = set_robots(page, live=is_live(pack))
        if is_live(pack):  # coming soon pages are noindex and stay out of the sitemap
            add_to_sitemap(pack)
    wr(path, page)
    return len(shots), len(wps)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    force, images = "--force" in sys.argv, "--no-images" not in sys.argv
    packs = args or sorted(set(NEW_WAVES) | {
        f[: -len("-icon-pack.html")] for f in os.listdir(SITE)
        if f.endswith("-icon-pack.html") and os.path.isdir(os.path.join(REPO, "packs", f[: -len("-icon-pack.html")]))
    })
    for p in packs:
        s, w = patch(p, force, images)
        print(f"{p}: {s} screenshots, {w} wallpapers")
    print(f"{len(packs)} pack pages rebuilt")


if __name__ == "__main__":
    main()
