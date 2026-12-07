#!/usr/bin/env python3
"""Icon pack overview: add the live packs missing from the hubs, mark every live pack with a 'Live on Google Play'
badge, and list the incoming (not yet on Google Play) packs in an 'Incoming' section on icon-packs.html.

Run: python3 -I tools/build_icon_pack_hub.py     (idempotent; run build_icon_pack_pages.py first)

* icon-packs.html: cards between <!-- LIVE-CARDS --> markers, the Incoming section (ip-incoming) is rebuilt every run.
* games-and-apps.html: the newer live packs are added to the icon pack grid, counts are updated.
* Incoming packs (tools/ip_common.py, new waves not in LIVE_PACKS) get a card that links to their page and keeps the
  Incoming badge, but has no Google Play link. Packs added to LIVE_PACKS move to the live cards on the next run.
No em dashes. Nothing is pushed.
"""
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ip_common  # noqa: E402  (WAVE lists and the LIVE_PACKS flag)

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.environ.get("ICONPACKS_REPO", os.path.expanduser("~/Projects/mortek-icon-packs"))
os.chdir(SITE)
esc = html.escape
NEW_LIVE = ["axolotl", "boba", "capybara", "catcafe", "cloudpets", "cozyisland", "dinos", "dragons",
            "hologram", "mochi", "ocean", "pixel", "pups", "robots"]  # December update packs, live
# New-wave packs (tools/ip_common.py): live ones get live cards, the rest go to the Incoming section with a page link.
WAVE_LIVE = [p for p in ip_common.NEW_WAVES if ip_common.is_live(p)]
INCOMING = ip_common.incoming()
N_LIVE = 27 + len(NEW_LIVE) + len(WAVE_LIVE)
PLAY = ip_common.PLAY_URL
BADGE_IMG = "https://play.google.com/intl/en_us/badges/static/images/badges/en_badge_web_generic.png"
CSS = (".ip-live,.ip-soon{align-self:flex-start;font-size:.7em;font-weight:700;letter-spacing:.06em;text-transform:uppercase;"
       "padding:3px 10px;border-radius:20px;margin-bottom:12px}"
       ".ip-live{color:#4ade80;background:#1a2e1a;border:1px solid #2d5a2d}"
       ".ip-soon{color:var(--apps-color);border:1px solid var(--apps-color)}"
       ".ip-incoming h2{text-align:center;margin:48px 0 12px}"
       ".ip-incoming>p{max-width:640px;margin:0 auto 24px;color:var(--text-muted);line-height:1.6;text-align:center}"
       ".ip-card.ip-card-soon{opacity:.92;border-style:dashed}")


def rd(p):
    return open(p, encoding="utf-8").read()


def wr(p, t):
    open(p, "w", encoding="utf-8").write(t)


def cfg(pack):
    return json.load(open(os.path.join(REPO, "packs", pack, "config.json"), encoding="utf-8"))


def store_title(pack):
    if pack in ip_common.WAVE5:  # same name as the page (config pack_title), not the 30 character Play title
        return cfg(pack)["pack_title"]
    for f in ("listing_seo2", "listing_seo", "listing"):
        p = os.path.join(REPO, "packs", pack, "store", f, "en", "title.txt")
        if os.path.exists(p):
            return rd(p).strip()


def tag(pack):
    t = cfg(pack)["tagline"]
    return t[0].upper() + t[1:]


def live_card(pack, h="h2", style=""):
    name = esc(store_title(pack))
    desc = f"      <p>{esc(tag(pack))}</p>\n" if h == "h2" else ""
    price = '      <span class="ip-price">EUR 1.99 one-time</span>\n' if h == "h2" else ""
    ind = "    " if h == "h2" else "      "
    return f"""{ind}<article class="ip-card">
{ind}  {'<span class="ip-live">Live on Google Play</span>' if h == "h2" else ""}
{ind}  <a href="{pack}-icon-pack.html" aria-label="View {name}"><img class="ip-icon" src="apps/icon-packs/{pack}/icon.webp" alt="{name}" width="112" height="112" loading="lazy"></a>
{ind}  <{h}{style}>{name}</{h}>
{desc.replace("      ", ind + "  ") if desc else ""}{price.replace("      ", ind + "  ") if price else ""}{ind}  <div class="ip-actions">
{ind}    <a class="ip-play" href="{PLAY}{pack}" target="_blank" rel="noopener" aria-label="Get {name} on Google Play"><img src="{BADGE_IMG}" alt="Get it on Google Play" width="646" height="250" loading="lazy"></a>
{ind}    <a class="ip-details" href="{pack}-icon-pack.html">Details</a>
{ind}  </div>
{ind}</article>
"""


def incoming_card(pack):
    """Card of a pack that is not on Google Play yet: links to its page, keeps the Incoming badge, no Play link."""
    name = esc(store_title(pack))
    return f"""    <article class="ip-card ip-card-soon">
      <span class="ip-soon">Incoming</span>
      <a href="{pack}-icon-pack.html" aria-label="View {name}"><img class="ip-icon" src="apps/icon-packs/{pack}/icon.webp" alt="{name}" width="112" height="112" loading="lazy"></a>
      <h3 style="font-size:1.1em;color:#fff;margin-bottom:6px">{name}</h3>
      <p>{esc(tag(pack))}</p>
      <span class="ip-price">EUR 1.99 one-time</span>
      <div class="ip-actions"><span class="coming-soon-badge">Coming soon on Google Play</span><a class="ip-details" href="{pack}-icon-pack.html">Details</a></div>
    </article>
"""


def add_missing_live_cards(t, marker, h="h2", style=""):
    """Insert a live card for every live new-wave pack whose card is not in the page yet (after `marker`)."""
    new = "".join(live_card(p, h=h, style=style) for p in WAVE_LIVE if f'<a href="{p}-icon-pack.html" aria-label="View' not in t)
    if h != "h2":
        new = re.sub(r"\n[ ]+\n", "\n", new)
    return t.replace(marker, marker + new, 1) if new else t


def hub_icon_packs():
    t = rd("icon-packs.html")
    if "<!-- LIVE-CARDS -->" not in t:
        # first run: put markers around the existing 27 cards, add the badge to each, prepend the new ones
        a = t.index('  <div class="ip-grid">') + len('  <div class="ip-grid">\n')
        b = t.index("  </div>\n\n  <section", a)
        cards = t[a:b]
        cards = cards.replace('    <article class="ip-card">\n', '    <article class="ip-card">\n      <span class="ip-live">Live on Google Play</span>\n')
        new = "".join(live_card(p) for p in NEW_LIVE)
        t = t[:a] + "    <!-- LIVE-CARDS -->\n" + new + cards + "    <!-- /LIVE-CARDS -->\n" + t[b:]
        t = t.replace(".ip-details:hover{", CSS + ".ip-details:hover{", 1)
        t = t.replace("27 hand-made icon styles", f"{N_LIVE} hand-made icon styles, all live on Google Play,")
    t = re.sub(r"\n  <section class=\"ip-incoming.*?</section>\n", "", t, flags=re.S)  # incoming section is rebuilt below
    t = add_missing_live_cards(t, "    <!-- LIVE-CARDS -->\n")
    inc = "".join(incoming_card(p) for p in INCOMING)
    section = f"""
  <section class="ip-incoming" id="incoming">
    <h2>Incoming icon packs</h2>
    <p>{len(INCOMING)} more styles are on their way to Google Play. Each already has a page with its wallpapers and details, but they are not available yet, so there is no store link: check back here or follow the blog.</p>
    <div class="ip-grid">
{inc}    </div>
  </section>
""" if INCOMING else ""
    t = t.replace('\n  <section style="max-width:760px;margin:48px auto 0;text-align:left">\n    <h2 style="text-align:center;margin-bottom:16px">Read the stories', section + '\n  <section style="max-width:760px;margin:48px auto 0;text-align:left">\n    <h2 style="text-align:center;margin-bottom:16px">Read the stories', 1)
    # item list in the JSON-LD: live packs only
    wanted = NEW_LIVE + WAVE_LIVE
    missing = [p for p in wanted if f'"url": "https://mortek.github.io/{p}-icon-pack.html"' not in t]
    if missing:
        pos = t.count('"@type": "ListItem"')  # in this page the ItemList holds the only ListItems
        items = ",\n".join(
            '      {\n        "@type": "ListItem",\n        "position": %d,\n        "url": "https://mortek.github.io/%s-icon-pack.html",\n        "name": "%s"\n      }' % (pos + 1 + i, p, store_title(p))
            for i, p in enumerate(missing))
        k = t.index('"url": "https://mortek.github.io/spellbook-icon-pack.html"')
        k = t.index("      }\n", k) + len("      }")
        t = t[:k] + ",\n" + items + t[k:]
    t = re.sub(r"\d+ hand-made icon styles, all live on Google Play,", f"{N_LIVE} hand-made icon styles, all live on Google Play,", t)
    t = re.sub(r"\d+ hand-made styles with almost 3,000 icons each", f"{N_LIVE} hand-made styles with almost 3,000 icons each", t)
    wr("icon-packs.html", t)


def hub_games():
    t = rd("games-and-apps.html")
    t = re.sub(r"\d+ Android icon packs", f"{N_LIVE} Android icon packs", t)
    more = f", and {len(INCOMING)} more incoming" if INCOMING else ""
    t = re.sub(r'<p class="hub-intro">\d+ icon packs for Android launchers[^.]*\.',
               f'<p class="hub-intro">{N_LIVE} icon packs for Android launchers, all live on Google Play{more}.', t, count=1)
    if f"{NEW_LIVE[0]}-icon-pack.html" not in t:
        a = t.index('<div class="ip-grid fade-in">\n') + len('<div class="ip-grid fade-in">\n')
        new = "".join(live_card(p, h="h3", style=' style="font-size:1.05em;color:#fff;margin-bottom:12px"') for p in NEW_LIVE)
        new = re.sub(r"\n[ ]+\n", "\n", new)
        t = t[:a] + new + t[a:]
    t = add_missing_live_cards(t, '<div class="ip-grid fade-in">\n', h="h3", style=' style="font-size:1.05em;color:#fff;margin-bottom:12px"')
    wr("games-and-apps.html", t)


def hub_home():
    t = rd("index.html")
    wr("index.html", re.sub(r"\d+ Android icon packs", f"{N_LIVE} Android icon packs", t))


if __name__ == "__main__":
    hub_icon_packs()
    hub_games()
    hub_home()
    print("hubs updated")
