#!/usr/bin/env python3
"""Icon pack overview: writes the pack cards of both hubs (template: ip_common.pack_card), adds the live packs that are
missing and lists the packs that are not on Google Play yet in the 'Coming soon' section of icon-packs.html.

Run: python3 -I tools/build_icon_pack_hub.py     (idempotent; run build_icon_pack_pages.py first, seo_pass.py after it)

* icon-packs.html: new live cards go between the <!-- LIVE-CARDS --> markers, seo_pass.py sorts them into the style
  sections. The Coming soon section (ip-incoming) is rebuilt every run.
* games-and-apps.html: the same cards, the counts are updated. The home page is built by build_home.py.
* Packs of new waves that are not in LIVE_PACKS (tools/ip_common.py) get a card without a Google Play link. Packs added
  to LIVE_PACKS move to the live cards on the next run.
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
INCOMING = [p for p in ip_common.incoming() if os.path.exists(f"{p}-icon-pack.html")]  # a pack without a built page is not listed yet
N_LIVE = 27 + len(NEW_LIVE) + len(WAVE_LIVE)


def rd(p):
    return open(p, encoding="utf-8").read()


def wr(p, t):
    open(p, "w", encoding="utf-8").write(t)


def cfg(pack):
    return json.load(open(os.path.join(REPO, "packs", pack, "config.json"), encoding="utf-8"))


def store_title(pack):
    for f in ("listing_seo2", "listing_seo", "listing"):
        p = os.path.join(REPO, "packs", pack, "store", f, "en", "title.txt")
        if os.path.exists(p):
            return rd(p).strip()


def tag(pack):
    t = cfg(pack)["tagline"]
    return t[0].upper() + t[1:]


def live_card(pack, ind="    "):
    return ip_common.pack_card(pack, esc(store_title(pack)), esc(tag(pack)), ind)


def refresh_live_cards(t, first, ind="    "):
    """Write every live card again from ip_common.pack_card (name and tagline as they are in the page) and add a card
    for every live new-wave pack that has none yet, after the marker `first`."""
    have = ip_common.parse_cards(t)
    t = re.sub(ip_common.CARD_RE, lambda m: ip_common.pack_card(*[(p, *v) for p, v in ip_common.parse_cards(m.group(0)).items()][0], ind), t, flags=re.S)
    new = "".join(live_card(p, ind) for p in NEW_LIVE + WAVE_LIVE if p not in have)
    return t.replace(first, first + new, 1) if new else t


def hub_icon_packs():
    t = rd("icon-packs.html")
    t = re.sub(r"\n  <section class=\"ip-incoming.*?</section>\n", "", t, flags=re.S)  # incoming section is rebuilt below
    t = refresh_live_cards(t, "    <!-- LIVE-CARDS -->\n")
    inc = "".join(live_card(p) for p in INCOMING)
    section = f"""
  <section class="ip-incoming" id="incoming">
    <h2>Coming soon</h2>
    <p>{len(INCOMING)} more styles are on their way to Google Play. Each already has a page with its details, but they are not available yet, so there is no store link: check back here or follow the blog.</p>
    <div class="ip-grid">
{inc}    </div>
  </section>
""" if INCOMING else ""
    stories = '\n  <section style="max-width:760px;margin:48px auto 0;text-align:left">\n    <h2 style="text-align:center;margin-bottom:16px">Read the stories'
    assert stories in t, "icon-packs.html: no stories section to put the coming soon packs before"
    t = t.replace(stories, section + stories, 1)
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
    t = re.sub(r"\d+ hand-made styles with (?:almost 3,000|3,250\+|3,100\+) icons each", f"{N_LIVE} hand-made styles with 3,100+ icons each", t)
    wr("icon-packs.html", t)


def hub_games():
    t = rd("games-and-apps.html")
    t = re.sub(r"\d+ Android icon packs", f"{N_LIVE} Android icon packs", t)
    more = f", and {len(INCOMING)} more incoming" if INCOMING else ""
    t = re.sub(r'<p class="hub-intro">\d+ icon packs for Android launchers[^.]*\.',
               f'<p class="hub-intro">{N_LIVE} icon packs for Android launchers, all live on Google Play{more}.', t, count=1)
    t = refresh_live_cards(t, '<div class="ip-grid">\n', "      ")
    wr("games-and-apps.html", t)


if __name__ == "__main__":
    hub_icon_packs()
    hub_games()
    print("hubs updated")
