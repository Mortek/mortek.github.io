#!/usr/bin/env python3
"""Style landing pages: glass, cute, kawaii, neon and dark icon packs, with hand-written text.

Run after seo_pass.py (head, header, footer and the pack cards are copied from icon-packs.html):
    python3 -I tools/build_style_pages.py
Idempotent, writes only on change. Only live packs get a card. No em dashes. Nothing is pushed.
"""
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ip_common  # noqa: E402

DOMAIN = "https://mortek.github.io"
esc = html.escape

# Pack choice per page was checked against the pack art (home screen shots), not only the family lists.
PAGES = {
    "glass-icon-packs.html": {
        "nav": "Glass",
        "title": "Glass Icon Packs for Android: Frosted and Stained | Mortek",
        "desc": "Seven glass icon packs for Android, from frosted crystal and stained glass to glossy bubbles and holograms. EUR 1,99 each, matching wallpapers, no ads.",
        "h1": "Glass Icon Packs",
        "packs": ["liquidglass", "frosted", "stained", "terrarium", "frutiger", "opalpearl", "hologram"],
        "intro": [
            "Glass icon packs turn app icons into translucent, glossy or glowing tiles, so the home screen gets depth without getting busy. The seven packs here each read glass in their own way. Liquid Glass and Frosted Crystal are soft and milky and let the colours behind them bleed through. Stained Glass builds each icon from coloured panes and dark lead lines, like a chapel window.",
            "Skygloss goes back to the glossy bubble look of the late 2000s, Opal Pearl adds a shifting pearl sheen, Terrarium puts a small planted jar behind each glyph and Hologram floats bright symbols over dark projector tiles.",
            "Glass looks best on a wallpaper with some colour and soft shapes, so every pack comes with its own. Choose a pale pack for a light, airy phone, or Stained Glass and Hologram when you prefer a dark background. Each pack is a single purchase of EUR 1,99 on Google Play.",
        ],
        "faq": [
            ("Which glass icon pack is the calmest?", "Liquid Glass and Frosted Crystal. Both use soft, pale tiles that leave the wallpaper in charge."),
            ("Do glass icons work on a dark wallpaper?", "Yes. Stained Glass and Hologram are made for dark backgrounds, and every pack app has a light and dark toggle."),
            ("Do I need a special launcher?", "You need a launcher that supports icon packs, such as Lawnchair or Nova. Each pack page lists more and explains the Samsung case."),
        ],
    },
    "cute-icon-packs.html": {
        "nav": "Cute animal",
        "title": "Cute Animal Icon Packs for Android | Mortek",
        "desc": "Cute icon packs for Android with axolotls, capybaras, cats, puppies, dragons, baby dinos and more. EUR 1,99 each, matching wallpapers, no ads.",
        "h1": "Cute Animal Icon Packs",
        "packs": ["axolotl", "capybara", "catcafe", "pups", "dragons", "dinos", "ocean", "critters", "cloudpets"],
        "intro": [
            "A cute icon pack gives every app a friendly face. These nine are all about animals and creatures, so pick the one you would be happy to see a hundred times a day.",
            "Axolotl Bubbles and Ocean Buddies are watery and round. Capybara Spa Day is the calm choice, in warm browns. Cat Cafe and Pups and Treats suit people who already fill their camera roll with a pet. Pocket Dragons and Dino Tots are brighter and more playful, Critter Pals collects small friendly monsters, and Cloud Pets is the palest of the group, all soft white fluff.",
            "Each pack is drawn in one style, so folders and the app drawer look like one set and not a mix of downloads. Matching wallpapers are included, and each pack is a single purchase of EUR 1,99 on Google Play, with no ads and no subscription.",
        ],
        "faq": [
            ("Which cute icon pack is good for children's phones?", "All of them are friendly drawings with no ads. Dino Tots and Pocket Dragons are the most playful."),
            ("What happens with apps that have no icon in the pack?", "They keep their own icon, shrunk onto a matching tile, on launchers that let an icon pack do that, and you can send an icon request from the pack's app."),
            ("Is there a free version?", "No. Each pack is a paid app at EUR 1,99, once, without ads or in-app purchases to unlock icons."),
        ],
    },
    "kawaii-icon-packs.html": {
        "nav": "Kawaii and chibi",
        "title": "Kawaii and Chibi Icon Packs for Android | Mortek",
        "desc": "Kawaii and chibi icon packs for Android: idols, knights, witches, astronauts, mochi, boba and fruit with faces. EUR 1,99 each, no ads.",
        "h1": "Kawaii and Chibi Icon Packs",
        "packs": ["kawaii", "sakura", "mochi", "boba", "fruitfaces", "kitchenfriends", "cactuspals", "chibiidolband",
                  "chibiwitches", "chibiknights", "chibiastronauts", "chibimecha", "robots"],
        "intro": [
            "Kawaii is the Japanese idea of cute: round shapes, small faces and soft colours. Chibi is the drawing style with a big head and a tiny body. This page gathers our packs built on both.",
            "For pastel sweetness there are Kawaii Friends, Sakura Anime, Mochi Friends and Bubble Tea Buddies. Fruit Faces, Kitchen Friends and Cactus Pals give everyday things a personality. The chibi set is for people who like characters with a role: an idol band, witches, knights, astronauts, mecha pilots and little robots.",
            "Several of these have busy, story-like wallpapers that are fun on a lock screen. If your home screen is full of apps, use a plainer wallpaper there so the icons stay easy to find. Every pack is a single purchase of EUR 1,99, with matching wallpapers, no ads and an app in 16 languages.",
        ],
        "faq": [
            ("What is the difference between kawaii and chibi?", "Kawaii means cute in general. Chibi is a drawing style with oversized heads and small bodies, often used for anime characters."),
            ("Are the characters from an existing anime?", "No. They are our own drawings, made for these packs."),
            ("Which one is the most pastel?", "Kawaii Friends, Mochi Friends and Sakura Anime have the softest colours."),
        ],
    },
    "neon-icon-packs.html": {
        "nav": "Neon and retro",
        "title": "Neon and Retro Icon Packs for Android | Mortek",
        "desc": "Neon and retro icon packs for Android: glowing tubes, vaporwave sunsets, pixel art, 1980s confetti and more. EUR 1,99 each, no ads.",
        "h1": "Neon and Retro Icon Packs",
        "packs": ["neon", "vaporwave", "heatsignature", "overspray", "memphis80s", "atomiclounge", "pixel", "voxel"],
        "intro": [
            "These packs are loud on purpose. Some glow and some look back a few decades, and all of them change the mood of a phone at a glance.",
            "Neon draws each symbol as a bent glass tube on black, and Heat Signature shows white-hot glyphs on cold dark tiles. Vaporwave is pink and violet metal in front of striped sunsets, and Overspray pushes bright spray paint through stencils. For the retro side, Memphis Pop brings 1980s confetti shapes, Atomic Lounge copies the off-register print of a mid-century advert, Pixel Pets is built from chunky pixels and Voxel World from little blocks.",
            "Glowing icons need a dark or quiet background to stand out, so start with the wallpapers that come with the pack. Each one is a single purchase of EUR 1,99 on Google Play, with no ads and no subscription.",
        ],
        "faq": [
            ("Which pack has a real neon tube look?", "Neon: Glowing Tube Icons. Every symbol is drawn as a lit tube on a black tile."),
            ("Are neon icons hard to read?", "They are bright against dark tiles, so shapes stand out well. On a busy wallpaper they compete, so keep the background quiet."),
            ("Which pack feels like an old video game?", "Pixel Pets for flat pixel art, Voxel World for blocky three-dimensional tiles."),
        ],
    },
    "dark-icon-packs.html": {
        "nav": "Dark and AMOLED",
        "title": "Dark Icon Packs for Android and AMOLED Screens | Mortek",
        "desc": "Dark icon packs for Android: black and deep backgrounds with bright or metallic symbols, from neon tubes to platinum. EUR 1,99 each, no ads.",
        "h1": "Dark Icon Packs",
        "packs": ["platinum", "neon", "obsidianember", "deepsea", "nebula", "darkacademia", "chalk", "heatsignature", "slowmelt"],
        "intro": [
            "These icon packs are built around black and deep tiles, so the symbols stand out on a dark home screen. That suits people who keep their phone in dark mode and do not want pale icons shining back at night.",
            "Platinum Noir is the quietest, with thin silver lines. Dark Academia uses brass and leather, and Chalk looks like drawing on slate. Neon, Heat Signature, Slow Melt and Obsidian Ember put strong light on dark tiles. Deep Sea Glow and Nebula Galaxy sit in between, with deep blue and purple and soft glowing shapes.",
            "On an AMOLED screen, pure black pixels are switched off. To make use of that, pair a pack with a black wallpaper. The included wallpapers are chosen to match the icons and are not all pure black. Each pack is a single purchase of EUR 1,99 on Google Play.",
        ],
        "faq": [
            ("Will a dark icon pack save battery?", "Icons cover only a small part of the screen, so the effect is small. A black wallpaper on an AMOLED screen matters more."),
            ("Which dark pack is the most subtle?", "Platinum Noir, followed by Dark Academia."),
            ("Do the icons change when my phone switches to light mode?", "The icons keep their dark tiles. The pack's app itself has a light and dark toggle."),
        ],
    },
}


def rd(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def main():
    os.chdir(ROOT)
    hub = rd("icon-packs.html")
    cards = {}
    for m in re.finditer(r'    <article class="ip-card">\n.*?\n    </article>\n', hub, re.S):
        pk = re.search(r'href="([a-z0-9]+)-icon-pack\.html"', m.group(0)).group(1)
        cards[pk] = m.group(0)
    head_tpl = hub[: hub.index("<title>")]
    header = hub[hub.index("<body"): hub.index('<main id="main-content"')]
    footer = hub[hub.index("<footer>"):]
    changed = 0
    for fname, p in PAGES.items():
        packs = [k for k in p["packs"] if ip_common.is_live(k)]
        missing = [k for k in packs if k not in cards]
        assert not missing, f"{fname}: no card on icon-packs.html for {missing}"
        url = f"{DOMAIN}/{fname}"
        head = head_tpl
        for key, val in (("description", p["desc"]), ("og:description", p["desc"]), ("twitter:description", p["desc"]),
                         ("og:title", p["title"]), ("twitter:title", p["title"]), ("og:url", url)):
            head = re.sub(r'(<meta (?:name|property)="%s" content=")[^"]*"' % key, lambda m: m.group(1) + esc(val, quote=True) + '"', head, count=1)
        head = re.sub(r'(<link rel="canonical" href=")[^"]*"', lambda m: m.group(1) + url + '"', head, count=1)
        ld = [
            {"@context": "https://schema.org", "@type": "CollectionPage", "name": p["h1"], "url": url, "description": p["desc"],
             "mainEntity": {"@type": "ItemList", "itemListElement": [
                 {"@type": "ListItem", "position": i + 1, "url": f"{DOMAIN}/{k}-icon-pack.html"} for i, k in enumerate(packs)]}},
            {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": DOMAIN + "/"},
                {"@type": "ListItem", "position": 2, "name": "Icon packs", "item": DOMAIN + "/icon-packs.html"},
                {"@type": "ListItem", "position": 3, "name": p["h1"], "item": url}]},
            {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in p["faq"]]},
        ]
        scripts = "".join('<script type="application/ld+json">\n' + json.dumps(d, indent=2, ensure_ascii=False) + "\n</script>\n" for d in ld)
        first, rest = p["h1"].rsplit(" Icon ", 1)
        intro = "\n".join(f'    <p style="margin-bottom:14px">{esc(x, quote=False)}</p>' for x in p["intro"])
        faq = "\n".join(f'    <h3 style="margin:18px 0 6px">{esc(q, quote=False)}</h3>\n    <p>{esc(a, quote=False)}</p>' for q, a in p["faq"])
        others = " &middot; ".join(f'<a href="{f}" style="color:var(--accent)">{o["nav"]}</a>' for f, o in PAGES.items() if f != fname)
        page = (head + f"<title>{esc(p['title'])}</title>\n" + scripts + "</head>\n" + header
                + f'''<main id="main-content" class="ip-main">
  <div class="ip-hero">
    <h1>{esc(first)} <span>Icon {esc(rest)}</span></h1>
  </div>

  <section style="max-width:760px;margin:0 auto 32px;line-height:1.7">
{intro}
  </section>

  <div class="ip-grid">
{"".join(cards[k] for k in packs)}  </div>

  <section style="max-width:760px;margin:48px auto 0;line-height:1.7">
    <h2>Questions</h2>
{faq}
  </section>

  <p style="text-align:center;margin-top:32px;line-height:2">More styles: {others} &middot; <a href="icon-packs.html" style="color:var(--accent)">All icon packs</a></p>
</main>

''' + footer)
        if not os.path.exists(fname) or rd(fname) != page:
            with open(fname, "w", encoding="utf-8") as f:
                f.write(page)
            changed += 1
        words = len(" ".join(p["intro"]).split())
        print(f"{fname}: {len(packs)} packs, {words} intro words, title {len(p['title'])}, description {len(p['desc'])}")
    print(f"style pages: {changed} files written")


if __name__ == "__main__":
    main()
