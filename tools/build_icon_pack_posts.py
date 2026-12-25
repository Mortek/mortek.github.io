#!/usr/bin/env python3
"""Icon pack blog posts: generate the posts that do not exist yet, refresh the screenshots in all of them,
and rebuild the icon pack cards in posts-src/blog_cards.html, the items in feed.xml and the blog entries in sitemap.xml.

Run: python3 -I tools/build_icon_pack_posts.py

* posts-src/icon-packs/posts.json holds the hand-written text of each generated post (title, subtitle,
  description, intro, two sections, colour list). The rest of the page is a template (see build_post).
  A post whose slug file already exists is rewritten from the JSON, so edit the JSON and re-run.
* The 14 older icon pack posts (hand-made HTML, not in posts.json) keep their text; only their inline
  screenshots are replaced by the new store screenshots in apps/icon-packs/<pack>/shots/ (made by
  tools/build_icon_pack_pages.py, run that first).
* Cards and feed items of all icon pack posts live between <!-- ICON-PACK-POSTS --> markers (outside the
  GAME-POSTS block that tools/build_game_posts.py rewrites).
No em dashes. Nothing is pushed.
"""
import glob
import html
import json
import os
import re
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ip_common  # noqa: E402  (pack lists and the LIVE_PACKS flag)
from ip_common import is_live  # noqa: E402

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(SITE)
D = "https://mortek.github.io"
PRICE = "1.99"
DATE = "2026-11-25"
# False: the 14 newer posts say only what is live on Google Play production (3,200+ icons, 12 matching wallpapers).
# Set True after the 1.1.2 update is promoted (3,200+ icons, premium and live wallpapers, 16 languages), rerun.
UPDATE_LIVE = False
BRAND_LI = ("<li>Redrawn icons for the top 250 most used apps and games, such as Facebook, Instagram, YouTube, WhatsApp and TikTok, "
            "in the style of the pack. They are our own drawings, not official logos, and we are not affiliated with these companies.</li>")
BASE = "blog/balloon-foil-icon-pack-story.html"  # head and footer template
esc = html.escape

SHOT_ALT = {
    "preview": "the icon preview in the app",
    "before-after": "a before and after of the home screen",
    "wallpapers": "the Wallpapers tab with 12 matching wallpapers",
    "drawer": "the icons in the app drawer",
}


def rd(p):
    return open(p, encoding="utf-8").read()


def wr(p, t):
    open(p, "w", encoding="utf-8").write(t)


REPO = os.environ.get("ICONPACKS_REPO", os.path.expanduser("~/Projects/mortek-icon-packs"))


def has_live(pack):
    """Live wallpapers per the big update report (every pack in it has classic and premium wallpapers)."""
    for line in rd(os.path.join(REPO, "docs", "handoff", "packs_update_report.md")).splitlines():
        cells = [c.strip() for c in line.split("|")]
        if len(cells) > 3 and cells[1] == pack:
            return "live" in cells[2]
    raise KeyError(pack)


def pack_info(pack):
    page = rd(f"{pack}-icon-pack.html")
    name = ip_common.page_name(page)
    # the Play URL is only used for live packs; a pack that is not on Google Play yet has no store listing to link to
    play = ip_common.PLAY_URL + pack if is_live(pack) else None
    return name, play


# older packs: the current screenshot that replaces an old slot, with a caption that is true for it
NOW_FIG = {"before-after": ("screen", "{0} icons gathered on one screen."),
           "preview": ("search", "The preview tab shows the icons before you apply them."),
           "wallpapers": ("wallpapers", "Wallpapers made to go with {0}.")}


def fig(pack, slot, name, caption):
    key, now_caption = NOW_FIG.get(slot, (None, None))
    now = ip_common.shot_now(pack, key) if key else None
    if now:
        short = name.split(":")[0]
        return (f'<figure class="article-inline article-inline--portrait"><img src="../{now[0]}" width="{now[1]}" height="{now[2]}" '
                f'alt="{esc(ip_common.shot_alt(short, key), quote=True)}" loading="lazy" decoding="async"><figcaption>{esc(now_caption.format(short))}</figcaption></figure>')
    if (pack in ip_common.WAVE5 or pack in ip_common.GENERIC_WAVES) and not os.path.exists(f"apps/icon-packs/{pack}/shots/{slot}-540.webp"):
        return ""  # wave 5 packs have no screenshots yet: no figure instead of a broken image
    b = f"../apps/icon-packs/{pack}/shots/{slot}"
    alt = f"{name}, {SHOT_ALT[slot]}"
    if pack in ip_common.SHOTS_V2_PACKS and slot in ip_common.V2_ALT:
        alt = f"{name}, {ip_common.V2_ALT[slot]}"
        caption = ip_common.v2_caption(pack, slot, name.split(":")[0])
    return (f'<figure class="article-inline article-inline--portrait"><img src="{b}-540.webp" srcset="{b}-360.webp 360w, {b}-540.webp 540w" '
            f'sizes="300px" width="540" height="960" alt="{esc(alt, quote=True)}" loading="lazy" decoding="async"><figcaption>{esc(caption)}</figcaption></figure>')


def pack_slug(pack, posts):
    """file name of the story post of a pack (generated or older)"""
    if pack in posts:
        return posts[pack]["slug"] + ".html"
    for f in glob.glob("blog/*icon-pack-story.html"):
        if f'property="og:image" content="{D}/apps/icon-packs/{pack}/banner.webp"' in rd(f):
            return os.path.basename(f)
    raise KeyError(pack)


def titles():
    """slug -> h1 title for every post that has a pack story in the blog"""
    out = {}
    for f in glob.glob("blog/*icon-pack-story.html"):
        out[os.path.basename(f)] = html.unescape(re.search(r"<h1>(.*?)</h1>", rd(f)).group(1))
    return out


def tile_name(p):
    """The pack's tile without the article and filler word from posts.json."""
    return re.sub(r"^an? (?:plain |bare )?", "", p["tile"])


def build_post(pack, p, posts, name, play):
    slug = p["slug"]
    url = f"{D}/blog/{slug}.html"
    base = rd(BASE)
    head = base[: base.index('<script type="application/ld+json">')]
    t, desc = p["title"], p["description"]
    # by tag, not by the old text: seo_pass.py rewrites the titles of the template post
    head = re.sub(r"<title>.*?</title>", lambda m: f"<title>{esc(t)} | Mortek</title>", head, count=1)
    head = re.sub(r'(<meta (?:property="og:title"|name="twitter:title") content=")[^"]*"', lambda m: m.group(1) + esc(t) + '"', head)
    head = re.sub(r'(<meta (?:name="description"|property="og:description"|name="twitter:description") content=")[^"]*"', lambda m: m.group(1) + esc(desc, quote=True) + '"', head)
    head = head.replace("blog/balloon-foil-icon-pack-story.html", f"blog/{slug}.html")
    head = head.replace("apps/icon-packs/balloon/banner.webp", f"apps/icon-packs/{pack}/banner.webp")
    date = p.get("date", DATE)
    head = head.replace("2026-11-16", date)
    footer = base[base.index("<footer>"):]
    rel = [pack_slug(r, posts) for r in p["related"]]
    ttl = titles()

    def rtitle(s):
        if s in ttl:
            return ttl[s]
        for x in posts.values():
            if x["slug"] + ".html" == s:
                return x["title"]
        raise KeyError(s)

    rel_names = []
    for r in p["related"]:
        rn, _ = pack_info(r)
        rel_names.append((r, rn))
    more = " and ".join(f'<a href="../{r}-icon-pack.html">{esc(rn)}</a>' for r, rn in rel_names)
    short = name.split(":")[0]
    live = has_live(pack) if p.get("modern") and UPDATE_LIVE else False
    wave = bool(p.get("wave"))
    w6 = pack in ip_common.GENERIC_WAVES
    n_icons = "3,300+" if pack in ip_common.BIG_PACKS else "3,200+"
    live_now = is_live(pack)
    # a pack whose page says it redraws popular apps must not claim its art has no logos
    redrawn = "Redrawn icons for the top 250" in rd(f"{pack}-icon-pack.html") or "redrawn icons for the top 250" in rd(f"{pack}-icon-pack.html")
    logo_note = "Every drawing is generic and our own, with no company logos" if w6 and not redrawn else "The redrawn app icons are our own drawings, not official logos"
    if live_now or not wave:
        status = f"""<h2>Live on Google Play</h2>
<p>{esc(name)} is live on Google Play now. Any launcher that supports icon packs will do, such as Nova Launcher, Lawnchair, Niagara, Smart Launcher, Apex Launcher or ADW Launcher: open {esc(short)}, go to the Apply tab and pick your launcher. Samsung's One UI Home has no icon pack setting of its own. Check whether Theme Park, a module of Samsung's Good Lock app, offers the pack on your phone; if it does not, use one of the launchers above.</p>

<p>You can read more on the <a href="../{pack}-icon-pack.html">{esc(name)} page</a> or go straight to <a href="{play}" target="_blank" rel="noopener">{esc(short)} on Google Play</a>. {logo_note}, so no app is promised an exact match.</p>"""
    else:
        status = f"""<h2>Coming soon on Google Play</h2>
<p>{esc(name)} is not on Google Play yet, so there is no store link to give you today. When it arrives, any launcher that supports icon packs will do, such as Nova Launcher, Lawnchair, Niagara, Smart Launcher, Apex Launcher or ADW Launcher: open {esc(short)}, go to the Apply tab and pick your launcher. Samsung's One UI Home has no icon pack setting of its own. Check whether Theme Park, a module of Samsung's Good Lock app, offers the pack on your phone; if it does not, use a launcher from the list above.</p>

<p>You can already see {"the screenshots and the wallpapers" if os.path.exists(f"apps/icon-packs/{pack}/shots/before-after-540.webp") else "the wallpapers"} on the <a href="../{pack}-icon-pack.html">{esc(name)} page</a>. {logo_note}, so no app is promised an exact match.</p>"""
    if w6:
        # wave 6: generic glyphs only (no brand note), no claim about the number of wallpapers, a short status paragraph and a
        # pack specific extra section, which keeps the posts apart for the uniqueness gate (check_unique_posts.py)
        if live_now:
            w6_status = f"""<h2>Live on Google Play</h2>
<p>{esc(name)} is live on Google Play now: <a href="{play}" target="_blank" rel="noopener">{esc(short)} on Google Play</a>. Open the app, go to the Apply tab and pick your launcher. More on the <a href="../{pack}-icon-pack.html">{esc(name)} page</a>.</p>"""
        else:
            w6_status = f"""<h2>Coming soon on Google Play</h2>
<p>{esc(short)} is not on Google Play yet, so there is no store link today. The <a href="../{pack}-icon-pack.html">{esc(name)} page</a> has the details, and it needs a launcher with icon pack support once it arrives.</p>"""
        body = f"""<p>{esc(p["intro"])}</p>

<h2>{esc(p["style_h"])}</h2>
<p>{esc(p["style_p"])}</p>

{fig(pack, "before-after", name, f"Before and after: a home screen with {short} applied.")}

<h2>{esc(p["make_h"])}</h2>
<p>{esc(p["make_p"])}</p>

<h2>{esc(p["extra_h"])}</h2>
<p>{esc(p["extra_p"])}</p>

<h2>What is inside</h2>
<ul>
<li>{n_icons}{" generic" if pack in ip_common.WAVE6 else ""} icons in one style, in {esc(p["colours"])}.</li>
<li>Apps not drawn yet keep their own icon, shrunk onto the {esc(tile_name(p))}, where the launcher supports it.</li>
<li>Search across the whole set, and an app that goes online for icon requests, messages to the maker and their replies.</li>
<li>No ads, no analytics and no subscription: a one-time purchase of EUR {PRICE}.</li>
</ul>

{fig(pack, "preview", name, "The preview tab shows the icons before you apply them.")}

<h2>{esc(p["wall_h"])}</h2>
<p>{esc(p["wall_p"])}</p>

{fig(pack, "wallpapers", name, f"The Wallpapers tab of {short}.")}

{w6_status}
<p><strong>More icon packs:</strong> {more}.</p>"""
    elif p.get("modern") and not UPDATE_LIVE or wave:
        body = f"""<p>{esc(p["intro"])}</p>

<h2>{esc(p["style_h"])}</h2>
<p>{esc(p["style_p"])}</p>

{fig(pack, "before-after", name, f"Before and after: a home screen with {short} applied.")}

<h2>{esc(p["make_h"])}</h2>
<p>{esc(p["make_p"])}</p>

<h2>What is inside</h2>
<ul>
<li>{"3,200+"} icons in one style, in {esc(p["colours"])}.</li>
{"<li>Generic glyphs only: every drawing is ours, with no company logos and no redrawn brand icons.</li>" if w6 else BRAND_LI}
<li>For apps not drawn yet, their own icon set small on the {esc(tile_name(p))}, on launchers that let an icon pack do that.</li>
<li>{"Matching wallpapers, made to go with the icons. Set one for the home screen, the lock screen or both from the Wallpapers tab." if w6 else "12 matching wallpapers, made to go with the icons. Set one for the home screen, the lock screen or both from the Wallpapers tab."}</li>
<li>Dark and light mode, search across the whole set, and an app that goes online for icon requests, messages to the maker and their replies.</li>
<li>No ads, no analytics and no subscription: a one-time purchase of EUR {PRICE} on Google Play.</li>
</ul>

{fig(pack, "preview", name, "The preview tab shows the icons before you apply them.")}

<h2>{esc(p["wall_h"])}</h2>
<p>{esc(p["wall_p"])}</p>

{fig(pack, "wallpapers", name, f"The Wallpapers tab of {short}.")}

{status}
<p><strong>More icon packs:</strong> {more}.</p>"""
    elif p.get("modern"):
        wall_kinds = ("12 classic wallpapers, premium wallpapers and live wallpapers that move" if live
                      else "12 classic wallpapers and premium wallpapers, with a live wallpaper for this pack not available yet")
        body = f"""<p>{esc(p["intro"])}</p>

<h2>{esc(p["style_h"])}</h2>
<p>{esc(p["style_p"])}</p>

{fig(pack, "before-after", name, f"Before and after: a home screen with {short} applied.")}

<h2>{esc(p["make_h"])}</h2>
<p>{esc(p["make_p"])}</p>

<h2>What is inside</h2>
<ul>
<li>3,200+ icons in one style, in {esc(p["colours"])}.</li>
{BRAND_LI}
<li>For apps not drawn yet, their own icon set small on the {esc(tile_name(p))}, on launchers that let an icon pack do that.</li>
<li>Matching wallpapers: {wall_kinds}.</li>
<li>16 languages in the app, so the dashboard, the Apply guide and the Wallpapers tab speak your language.</li>
<li>Dark and light mode, search across the whole set, and an app that goes online for icon requests, messages to the maker and their replies.</li>
<li>No ads, no analytics and no subscription: a one-time purchase on Google Play.</li>
</ul>

{fig(pack, "preview", name, "The preview tab shows the icons before you apply them.")}

<h2>{esc(p["wall_h"])}</h2>
<p>{esc(p["wall_p_update"])}</p>

{fig(pack, "wallpapers", name, f"The Wallpapers tab of {short}.")}

<h2>Live on Google Play</h2>
<p>{esc(name)} is live on Google Play now. {esc(p["launch_p"])} Any launcher that supports icon packs will do, such as Nova Launcher, Lawnchair, Niagara, Smart Launcher, Apex Launcher or ADW Launcher: open {esc(short)}, go to the Apply tab and pick your launcher. Samsung's One UI Home has no icon pack setting of its own. Check whether Theme Park, a module of Samsung's Good Lock app, offers the pack on your phone; if it does not, use one of the launchers above.</p>

<p>You can read more on the <a href="../{pack}-icon-pack.html">{esc(name)} page</a> or go straight to <a href="{play}" target="_blank" rel="noopener">{esc(short)} on Google Play</a>. {logo_note}, so no app is promised an exact match.</p>
<p><strong>More icon packs:</strong> {more}.</p>"""
    else:
      body = f"""<p>{esc(p["intro"])}</p>

<h2>{esc(p["style_h"])}</h2>
<p>{esc(p["style_p"])}</p>

{fig(pack, "before-after", name, f"Before and after: a home screen with {short} applied.")}

<h2>{esc(p["make_h"])}</h2>
<p>{esc(p["make_p"])}</p>

<h2>What is inside</h2>
<ul>
<li>3,200+ icons in one style, in {esc(p["colours"])}.</li>
{BRAND_LI}
<li>Undrawn apps keep their own icon, made smaller on the {esc(tile_name(p))}, on launchers that let an icon pack do that, so the grid stays even.</li>
<li>12 matching wallpapers, made to go with the icons. Set one for the home screen, the lock screen or both from the Wallpapers tab.</li>
<li>Dark and light mode, with a toggle in the app or following your phone, and search across the whole set.</li>
<li>An icon request screen. The missing apps start ticked, so untick any to leave out, then tap Send: the list, plus an email if you type one, goes straight to the developer. The app goes online for icon requests, messages to the maker and their replies.</li>
<li>No ads, no analytics and no subscription. It is a one-time purchase of EUR {PRICE} on Google Play.</li>
</ul>
<p>All the symbols are our own drawings, not official logos, so no app is promised an exact match. Apps get a symbol that suits what they do, in a colour close to their own.</p>

{fig(pack, "preview", name, "The preview tab shows the icons before you apply them.")}

<h2>Twelve wallpapers to match</h2>
<p>An icon pack looks best on a wallpaper that belongs to it, so {esc(short)} comes with twelve. They share the colours and the mood of the icons, and you can set any of them from the app without installing anything else.</p>

{fig(pack, "wallpapers", name, f"The Wallpapers tab of {short}.")}

<h2>How to use it</h2>
<ol>
<li>Install a launcher that supports icon packs, such as Nova Launcher, Lawnchair, Niagara, Smart Launcher, Apex Launcher or ADW Launcher. Your current one may already.</li>
<li>Open {esc(short)} and go to the Apply tab. Pick your launcher for a one-tap apply, or open the launcher settings and choose {esc(short)} as the icon pack.</li>
<li>Later, after the pack has been updated, tap Refresh icons in the app to apply the new set again. If the launcher still shows old icons, restart it.</li>
</ol>
<p><strong>On a Samsung phone?</strong> Samsung's One UI Home has no icon pack setting of its own. Check whether Theme Park, a module of Samsung's Good Lock app, offers the pack on your phone. If it does not, install one of the launchers above and set it as your home app.</p>

<h2>Take a look</h2>
<p>You can read more on the <a href="../{pack}-icon-pack.html">{esc(name)} page</a> or go straight to <a href="{play}" target="_blank" rel="noopener">{esc(short)} on Google Play</a>. If an icon you need is missing, send us a request from the app and we will see what we can do.</p>
<p><strong>More icon packs:</strong> {more}.</p>"""
    if wave and not live_now:
        cta_text = (f"{n_icons} icons and matching wallpapers. One-time purchase of EUR {PRICE} planned, no ads, no subscription." if w6
                    else f"3,200+ icons and 12 wallpapers. One-time purchase of EUR {PRICE} planned, no ads, no subscription.")
        cta_button = '<span class="coming-soon-badge">Coming soon on Google Play</span>'
    else:
        cta_text = (("3,200+ icons, classic and premium wallpapers and 16 languages. Live on Google Play." if UPDATE_LIVE else "3,200+ icons and 12 wallpapers. Live on Google Play.")
                    if p.get("modern") else "3,200+ icons and 12 wallpapers. One-time purchase of EUR " + PRICE + ", no ads, no subscription.")
        if wave:
            cta_text = f"3,200+ icons and 12 wallpapers. One-time purchase of EUR {PRICE}, no ads, no subscription. Live on Google Play."
        cta_button = f'<a href="{play}" target="_blank" rel="noopener" class="buy-btn">Get it on Google Play</a>'
    wc = len(re.sub(r"<[^>]+>", " ", body).split())
    rt = max(3, round(wc / 220))
    ld = {
        "@context": "https://schema.org", "@type": "BlogPosting", "headline": t, "description": desc,
        "author": {"@type": "Person", "name": "Maurice Moret"},
        "publisher": {"@type": "Organization", "name": "Mortek", "logo": {"@type": "ImageObject", "url": f"{D}/icon-512.png"}},
        "datePublished": date, "dateModified": date, "url": url,
        "image": f"{D}/apps/icon-packs/{pack}/banner.webp",
        "mainEntityOfPage": {"@type": "WebPage", "@id": url}, "wordCount": wc,
        "about": {"@type": "SoftwareApplication", "name": name, "operatingSystem": "Android",
                  "url": play or f"{D}/{pack}-icon-pack.html"},
    }
    bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{D}/"},
        {"@type": "ListItem", "position": 2, "name": "Blog", "item": f"{D}/blog.html"},
        {"@type": "ListItem", "position": 3, "name": t}]}
    j = lambda o: '<script type="application/ld+json">\n' + json.dumps(o, indent=2, ensure_ascii=False) + "\n</script>\n"
    related_cards = "\n".join(
        f'      <a href="{s}" class="related-card"><span class="related-badge">Making of</span><h4>{esc(rtitle(s))}</h4></a>' for s in rel)
    page = head + j(ld) + j(bc) + f"""</head>
<body>
<a href="#main-content" class="skip-link">Skip to content</a>
<div class="scroll-progress" id="scrollProgress"></div>

""" + header_from(base) + f"""
<main id="main-content" class="blog-post">
  <div class="blog-post-header">
    <nav class="breadcrumb"><a href="/">Home</a><span>/</span><a href="../blog.html">Blog</a><span>/</span>{esc(name)}</nav>
    <h1>{esc(t)}</h1>
    <p class="post-subtitle">{esc(p["subtitle"])}</p>
    <p class="post-meta">By Maurice Moret &middot; {datetime.strptime(date, "%Y-%m-%d").strftime("%B %Y")} &middot; <span class="reading-time">{rt} min read</span></p>
    <div class="article-banner"><img src="../apps/icon-packs/{pack}/banner.webp" alt="{esc(name)} icon pack key art" width="1024" height="500" fetchpriority="high"></div>
  </div>

  <article class="blog-post-content">
{body}
  </article>

  <div class="blog-cta">
    <img src="../apps/icon-packs/{pack}/icon.webp" alt="{esc(name)} app icon" width="256" height="256" loading="lazy">
    <div class="blog-cta-text">
      <h3>{esc(name)}</h3>
      <p>{cta_text}</p>
      {cta_button}
    </div>
  </div>
  <p style="text-align:center;margin-top:20px"><a href="../{pack}-icon-pack.html" style="color:var(--accent);font-size:0.9em">About {esc(name)} &rarr;</a></p>

  <div class="related-posts">
    <h3>Keep Reading</h3>
    <div class="related-grid">
{related_cards}
      </div>
  </div>
</main>

""" + footer
    wr(f"blog/{slug}.html", page)
    return wc


def header_from(base):
    a = base.index("<header>")
    b = base.index("</header>") + len("</header>\n")
    return base[a:b]


def card(slug, t, desc, date=DATE):
    return f'''    <a href="blog/{slug}.html" class="article-card fade-in" data-type="icon-packs">
      <span class="article-badge">Making of</span><span class="article-type article-type--pack">Icon Pack</span>
      <h3>{esc(t)}</h3>
      <p>{esc(desc)}</p>
    </a>
'''


def item(slug, t, desc, date=DATE):
    d = datetime.strptime(date, "%Y-%m-%d").strftime("%a, %d %b %Y")
    return f'''  <item>
    <title>{esc(t)}</title>
    <link>{D}/blog/{slug}.html</link>
    <guid>{D}/blog/{slug}.html</guid>
    <pubDate>{d} 00:00:00 +0000</pubDate>
    <description>{esc(desc)}</description>
  </item>

'''


def refresh_old_figures(skip_slugs=()):
    """Older posts: replace the two inline screenshots (1.webp, 2.webp) by the new before/after and preview shots."""
    n = 0
    for f in glob.glob("blog/*icon-pack-story.html"):
        if os.path.basename(f)[:-5] in skip_slugs:
            continue
        t = rd(f)
        m = re.search(r'\.\./apps/icon-packs/([a-z]+)/1\.webp', t)
        if not m:
            continue
        pack = m.group(1)
        name, _ = pack_info(pack)
        short = name.split(":")[0]
        pat = re.compile(r'<figure class="article-inline article-inline--portrait"><img src="\.\./apps/icon-packs/' + pack + r'/(\d)\.webp".*?</figure>', re.S)

        def sub(mm):
            if mm.group(1) == "1":
                return fig(pack, "before-after", name, f"Before and after: a home screen with {short} applied.")
            return fig(pack, "preview", name, "The preview tab shows the icons before you apply them.")
        t2 = pat.sub(sub, t)
        if t2 != t:
            wr(f, t2)
            n += 1
    return n


def main():
    posts = json.load(open("posts-src/icon-packs/posts.json", encoding="utf-8"))
    # wave 7 and 8 posts wait until the pack page exists (the page title is the pack name)
    posts = {k: v for k, v in posts.items() if not ((k in ip_common.BIG_PACKS or v.get("wave") in (7, 8)) and not os.path.exists(f"{k}-icon-pack.html"))}
    for p in posts.values():
        if p.get("modern") and UPDATE_LIVE:
            p["description"] = p["description_update"]
    # Packs with a rewritten story in posts-src/icon-pack-stories are built (page, card, feed item, sitemap) by
    # tools/build_pack_extra_posts.py at the same URL. They are skipped here, and the card and feed item that builder
    # wrote are left alone (run it after this script).
    skip_slugs = {json.load(open(jf, encoding="utf-8"))["slug"] for jf in glob.glob("posts-src/icon-pack-stories/*/*.json")}
    all_posts = posts
    posts = {k: v for k, v in all_posts.items() if v["slug"] not in skip_slugs}
    for pack, p in posts.items():
        name, play = pack_info(pack)
        build_post(pack, p, all_posts, name, play)
    nold = refresh_old_figures(skip_slugs)

    # cards, feed items, sitemap for every icon pack post
    new_slugs = {p["slug"] for p in posts.values()}
    b = rd("posts-src/blog_cards.html")
    f = rd("feed.xml")
    keep = lambda text: any(f"blog/{s}.html" in text for s in skip_slugs)
    old_cards = re.findall(r'    <a href="blog/[^"]*icon-pack-story\.html".*?</a>\n', b, flags=re.S)
    old_cards = [c for c in old_cards if not any(f"blog/{s}.html" in c for s in new_slugs) and not keep(c)]
    b = re.sub(r'    <a href="blog/[^"]*icon-pack-story\.html".*?</a>\n', lambda m: m.group(0) if keep(m.group(0)) else "", b, flags=re.S)
    b = re.sub(r"    <!-- ICON-PACK-POSTS -->\n.*?    <!-- /ICON-PACK-POSTS -->\n", "", b, flags=re.S)
    # newest dates first; posts of the 2026-12-02 and 2026-11-25 groups keep their old relative order (by slug)
    order = sorted(posts.values(), key=lambda x: (-int(x.get("date", DATE).replace("-", "")), x["slug"]))
    new_cards = "".join(card(p["slug"], p["title"], p["description"]) for p in order)
    b = b.replace("    <!-- GAME-POSTS -->\n", "    <!-- ICON-PACK-POSTS -->\n" + new_cards + "".join(old_cards) + "    <!-- /ICON-PACK-POSTS -->\n    <!-- GAME-POSTS -->\n", 1)
    wr("posts-src/blog_cards.html", b)

    old_items = re.findall(r"  <item>\n(?:(?!</item>).)*?icon-pack-story\.html.*?</item>\n\n", f, flags=re.S)
    old_items = [i for i in old_items if not any(f"blog/{s}.html" in i for s in new_slugs) and not keep(i)]
    f = re.sub(r"  <item>\n(?:(?!</item>).)*?icon-pack-story\.html.*?</item>\n\n", lambda m: m.group(0) if keep(m.group(0)) else "", f, flags=re.S)
    f = re.sub(r"  <!-- ICON-PACK-POSTS -->\n.*?  <!-- /ICON-PACK-POSTS -->\n", "", f, flags=re.S)
    new_items = "".join(item(p["slug"], p["title"], p["description"], p.get("date", DATE)) for p in order)
    f = f.replace("  <!-- /GAME-POSTS -->\n", "  <!-- /GAME-POSTS -->\n  <!-- ICON-PACK-POSTS -->\n" + "".join(old_items) + new_items + "  <!-- /ICON-PACK-POSTS -->\n", 1)
    wr("feed.xml", f)

    s = rd("sitemap.xml")
    add = ""
    for p in posts.values():
        loc = f"{D}/blog/{p['slug']}.html"
        if loc not in s:
            add += f"  <url>\n    <loc>{loc}</loc>\n    <lastmod>{p.get("date", DATE)}</lastmod>\n    <priority>0.6</priority>\n  </url>\n"
    s = s.replace("</urlset>", add + "</urlset>")
    wr("sitemap.xml", s)
    print(f"{len(posts)} posts generated, {nold} older posts got the new screenshots, {len(old_cards)} older cards kept")


if __name__ == "__main__":
    main()
