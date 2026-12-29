#!/usr/bin/env python3
"""Games page: writes the head texts, the structured data and everything inside <main> of games-and-apps.html.

Run: python3 -I tools/build_games_page.py   (after build_media.py, before build_home.py and site_pass.py, which adds the
Play referrers). Idempotent.

GAMES below is the one list of our games; build_home.py reads the names and texts from it too (the home page shows the
first sentence). The Play link comes from the game's own page: a game without one is listed under Coming soon, so a
game that goes live only needs its page changed and a banner in blog/img/<game>/banner.webp. Banners are never cropped.
Icon packs are not on this page, they have icon-packs.html.
No em dashes. Nothing is pushed."""
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blog_archives  # noqa: E402  (also changes to the site root)
import ip_common  # noqa: E402

D = "https://mortek.github.io"
# slug: (name, text). The order is the order on the games page and on the home page.
GAMES = {
    "tower-defense-kingdom": ("Tower Defense Kingdom: Idle TD", "Defend your kingdom across 150 maps with elemental towers, fusion and relics."),
    "capy-kingdom": ("Capy Kingdom: Idle Shooter", "A calm capybara hero shoots on its own. Upgrade, merge and earn even offline."),
    "tiny-legion": ("Tiny Legion: Idle Horde", "Tap to spawn a tiny army, march down the lane and smash the doodle horde! 600 battles in 12 worlds."),
    "void-swarm": ("Void Swarm: Idle Survivor", "Pilot a lone drone against endless alien swarms. 20 weapons, 8 drones and a base that grows while you are away."),
    "crystal-garden": ("Crystal Garden: Idle Merge", "Merge gems into crystals on 18 floating islands. A calm idle garden with 108 gems that pays offline."),
    "crypto-mining-tycoon": ("Crypto Mining: Idle Clicker", "Tap to mine, buy upgrades, prestige for multipliers, and build the ultimate crypto empire. 20 upgrades, artifacts and leaderboards."),
    "stardust-quarry": ("Stardust Quarry: Idle Miner", "Idle space miner: 100 cartoon planets, a crew, comets and forge alloys. Earns offline too."),
    "prism-bastion": ("Prism Bastion: Idle Defense", "Slide your crystal core, pick glass weapons and hold the line. 27 weapons and 300 stages."),
    "arsenal-rush": ("Arsenal Rush: Idle Merge RPG", "Merge swords into glowing rarities and crush endless monster swarms."),
}
# Coming soon games that have no page yet: a card without a link. Icon: apps/<slug with spaces>/app_icon.png.
SOON = {
    "hearthfield": ("Hearthfield: Village Builder", "A cosy offline village builder: grow fields, train troops and explore a hex world."),
    "runeblade-run": ("Runeblade Run: Idle Anime RPG", "A turn-based anime RPG with idle rewards: shape your rider, forge your gear and raise a capybara."),
}
# Roblox games have no Google Play link, so they are not in GAMES: a wide card on the games and home pages.
ROBLOX = {
    "slice-the-rift": ("Slice the Rift [Incremental]", "Cut through rifts, forge Heat, hatch pets and fight bosses. For now only for players aged 16 and older.",
                       "https://www.roblox.com/games/129810235216604"),
}
# New banner art gets a new file name, so no browser cache shows the old picture.
BANNERS = {"tiny-legion": "banner_v2"}
NUMBERS ="zero one two three four five six seven eight nine ten eleven twelve".split()
rd, esc = blog_archives.rd, html.escape


def play_url(slug):
    m = re.search(r'href="(https://play\.google\.com/store/apps/details\?id=[A-Za-z0-9_.]+)', rd(f"{slug}.html"))
    return m and m.group(1)


def live():
    """{slug: (name, text, play)} of the games that are on Google Play, in page order."""
    return {s: (n, t, play_url(s)) for s, (n, t) in GAMES.items() if play_url(s)}


def number(n):
    return NUMBERS[n] if n < len(NUMBERS) else str(n)


def banner(slug):
    """Path of a game banner without size suffix and extension."""
    return f"blog/img/{slug}/{BANNERS.get(slug, 'banner')}"


def title(slug, name):
    head, sub = name.split(": ", 1)
    return (f'<div class="game-title"><img src="{ip_common.game_icon(slug, 160)}" alt="" width="56" height="56" loading="lazy" decoding="async">'
            f'<div><h3>{esc(head)}</h3><small>{esc(sub)}</small></div></div>')


def card(slug, g, first):
    name, text, play = g
    b = banner(slug)
    load = 'fetchpriority="high"' if first else 'loading="lazy"'
    return f"""      <article class="game">
        <a class="ip-link" href="{slug}.html"><img class="game-art" src="{b}-720.webp" srcset="{b}-360.webp 360w, {b}-720.webp 720w, {b}.webp 1024w" sizes="(max-width:760px) calc(100vw - 34px), 560px" alt="" width="1024" height="500" {load} decoding="async">{title(slug, name)}</a>
        <p>{esc(text)}</p>
        <a class="ip-play" href="{play}" target="_blank" rel="noopener" aria-label="Get {esc(name)} on Google Play">Google Play</a>
      </article>
"""


def roblox_card(slug):
    name, text, play = ROBLOX[slug]
    head, sub = name.split(" [")
    icon = ip_common.game_icon(slug, 160)
    return f"""    <article class="game game--wide">
      <a class="ip-link" href="{slug}.html"><img class="game-art" src="{banner(slug)}-720.webp" srcset="{banner(slug)}-360.webp 360w, {banner(slug)}-720.webp 720w, {banner(slug)}.webp 1024w" sizes="(max-width:760px) calc(100vw - 34px), 670px" alt="" width="1024" height="500" loading="lazy" decoding="async"><div class="game-title"><img src="{icon}" alt="" width="56" height="56" loading="lazy" decoding="async"><div><h3>{esc(head)}</h3><small>{esc(sub.rstrip("]"))}</small></div></div></a>
      <p>{esc(text)}</p>
      <a class="ip-play" href="{play}" target="_blank" rel="noopener" aria-label="Play {esc(name)} on Roblox">Play on Roblox</a>
    </article>
"""


def main_html(gs):
    soon = "".join(f"""      <article class="game game--soon">
        <a class="ip-link" href="{s}.html">{title(s, n)}</a>
        <p>{esc(t)}</p>
      </article>
""" for s, (n, t) in GAMES.items() if s not in gs)
    soon += "".join(f"""      <article class="game game--soon">
        {title(s, n)}
        <p>{esc(t)}</p>
      </article>
""" for s, (n, t) in SOON.items())
    return f"""<main id="main-content" class="home-main games-main">
  <h1>Games by <span>Mortek</span></h1>
  <p class="games-intro">{number(len(gs)).capitalize()} idle and strategy games for Android, free to play and in 16 languages. Plus an incremental game on Roblox and a dark fantasy RPG for your browser.</p>

  <section id="games" aria-labelledby="games-h">
    <h2 class="sr-only" id="games-h">Android games</h2>
    <div class="game-list">
{"".join(card(s, g, i == 0) for i, (s, g) in enumerate(gs.items()))}    </div>
  </section>

  <section class="home-sec" id="roblox-games" aria-labelledby="roblox-h">
    <div class="home-head"><h2 id="roblox-h">On Roblox</h2></div>
{"".join(roblox_card(s) for s in ROBLOX)}  </section>

  <section class="home-sec" id="browser-games" aria-labelledby="browser-h">
    <div class="home-head"><h2 id="browser-h">In your browser</h2></div>
    <article class="game game--wide">
      <a class="ip-link" href="shadowrealm.html"><img class="game-art" src="blog/img/shadowrealm/banner.webp" alt="" width="1200" height="454" loading="lazy" decoding="async">{title("shadowrealm", "Shadowrealm: Age of Darkness")}</a>
      <p>A dark fantasy RPG with nothing to install. Build your character, forge gear, join a guild and conquer four cities.</p>
      <a class="ip-play" href="https://www.playshadowrealm.com" target="_blank" rel="noopener" aria-label="Play Shadowrealm in your browser">Play in browser</a>
    </article>
  </section>

  <section class="home-sec" id="coming-soon" aria-labelledby="soon-h">
    <div class="home-head"><h2 id="soon-h">Coming soon</h2></div>
    <div class="game-soon">
{soon}      <article class="game game--soon"><h3>Steam games</h3><p>Games for PC on Steam are on the way.</p></article>
    </div>
    <p class="home-more" id="icon-packs">Looking for our icon packs? <a href="icon-packs.html">See all icon packs</a></p>
  </section>
</main>"""


def build(t):
    gs = live()
    n = number(len(gs)).capitalize()
    head = "Android, Roblox and Browser Games | Mortek"
    desc = f"{n} idle and strategy games for Android by Mortek, free on Google Play in 16 languages, plus Slice the Rift on Roblox and the browser RPG Shadowrealm."
    t = re.sub(r"<title>.*?</title>", f"<title>{head}</title>", t, count=1)
    for key, val in (("og:title", head), ("twitter:title", head), ("description", desc), ("og:description", desc), ("twitter:description", desc)):
        t = re.sub(rf'(<meta (?:name|property)="{key}" content=")[^"]*"', lambda m, v=val: m.group(1) + esc(v) + '"', t, count=1)
    pages = [(name, f"{D}/{s}.html") for s, (name, _, _) in [*gs.items(), *ROBLOX.items()]] + [("Shadowrealm: Age of Darkness", f"{D}/shadowrealm.html")]
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Games | Mortek", "url": f"{D}/games-and-apps.html", "description": desc,
          "author": {"@type": "Organization", "name": "Mortek"},
          "mainEntity": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i, "name": a, "url": u} for i, (a, u) in enumerate(pages, 1)]}}
    t = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda _: '<script type="application/ld+json">\n' + json.dumps(ld, indent=2) + "\n</script>", t, count=1, flags=re.S)
    return re.sub(r'<main id="main-content".*?</main>', lambda _: main_html(gs), t, count=1, flags=re.S)


if __name__ == "__main__":
    print(f"games page: {blog_archives.save('games-and-apps.html', build(rd('games-and-apps.html')))} files written")
