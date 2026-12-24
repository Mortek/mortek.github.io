#!/usr/bin/env python3
"""Home page: writes everything above the testimonials in index.html (between the HOME markers). The testimonials block is
hand-written and stays as it is.

Run: python3 -I tools/build_home.py   (after build_icon_pack_hub.py, seo_pass.py, blog_archives.py and build_media.py,
before site_pass.py, which adds the Play referrers). Idempotent.

Everything comes from pages that exist already: the games and their texts from games-and-apps.html, the Play link from the
game's own page, the packs from icon-packs.html, the guides from the blog cards. A game that is marked Coming Soon on
games-and-apps.html, or has no Play link, stays off the home page. The choices are the lists below.
No em dashes. Nothing is pushed."""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blog_archives  # noqa: E402  (also changes to the site root)
import ip_common  # noqa: E402

GAME_ORDER = ["tower-defense-kingdom", "capy-kingdom", "tiny-legion", "void-swarm", "crystal-garden", "crypto-mining-tycoon", "stardust-quarry", "prism-bastion"]
LAUNCHER = ["liquidglass", "sakura", "pixel", "neon", "goldbullion", "capybara", "nebula", "stained", "vaporwave", "woolly", "boba", "origami"]
DOCK = ["void-swarm", "capy-kingdom", "tower-defense-kingdom", "tiny-legion"]
PACKS = ["axolotl", "frosted", "cozyisland", "platinum", "sushi", "memphis80s", "leather", "inkwash"]
BOOKS = ["Stop Overthinking", "The Stoic Mind", "Dopamine Detox", "The Discipline Blueprint"]
MUSIC = ["PLeP3KCnW1vyjTZAIb_Bc1vK6wdTlios6D", "PLeP3KCnW1vygHn1YMhNqFlXHCqOJ2Thah"]  # epic anime gaming, lo-fi beats
NUMBERS = "zero one two three four five six seven eight nine ten eleven twelve".split()

rd = blog_archives.rd


def games():
    """{slug: (name, text, icon, play)} of the games that are on Google Play."""
    out = {}
    for m in re.finditer(r'<a href="([a-z-]+)\.html" class="game-card".*?</a>', rd("games-and-apps.html"), re.S):
        slug, c = m.group(1), m.group(0)
        play = re.search(r'href="(https://play\.google\.com/store/apps/details\?id=[A-Za-z0-9_.]+)', rd(f"{slug}.html"))
        if play and "coming-soon-badge" not in c:
            out[slug] = (re.search(r"<h2>(.*?)</h2>", c).group(1), re.search(r"<p>(.*?)</p>", c, re.S).group(1), re.search(r'src="([^"]+)"', c).group(1), play.group(1))
    return {s: out[s] for s in [g for g in GAME_ORDER if g in out] + [g for g in out if g not in GAME_ORDER]}


def short(name):
    return re.sub(r"( Icon Pack)?(:.*)?$", "", name)


def app(href, icon, label):
    return f'<li><a href="{href}"><img src="{icon}" alt="" width="72" height="72" decoding="async"><span>{label}</span></a></li>'


def game_card(slug, g):
    name, text, _, play = g
    b = f"blog/img/{slug}/banner"
    return f"""      <article class="home-game">
        <a class="ip-link" href="{slug}.html"><img src="{b}-360.webp" srcset="{b}-360.webp 360w, {b}-720.webp 720w" sizes="(max-width:960px) 46vw, 280px" alt="" width="1024" height="500" loading="lazy" decoding="async"><h3>{name}</h3></a>
        <p>{re.split(r'(?<=[.!]) ', text)[0]}</p>
        <a class="ip-play" href="{play}" target="_blank" rel="noopener" aria-label="Get {name} on Google Play">Google Play</a>
      </article>
"""


def build():
    gs, packs = games(), ip_common.parse_cards(rd("icon-packs.html"))
    n = len(packs)
    n_games = NUMBERS[len(gs)] if len(gs) < len(NUMBERS) else str(len(gs))
    launcher = "\n          ".join(app(f"{p}-icon-pack.html", f"apps/icon-packs/{p}/icon.webp", short(packs[p][0])) for p in LAUNCHER)
    dock = "\n          ".join(app(f"{g}.html", gs[g][2], short(gs[g][0])) for g in DOCK)
    chips = "\n      ".join(f'<a class="chip" href="icon-packs.html#{k}">{v[0]}</a>' for k, v in ip_common.FAMILIES.items())
    guides = ""
    for typ in ("icon-packs", "games", "books"):
        for c in blog_archives.newest(typ, 2):
            get = lambda rx: re.search(rx, c, re.S).group(1)
            guides += (f'      <a href="{get(r"href=.(blog/[^ ]+html)")}" class="related-card"><span class="related-badge">{get(r"article-type--[a-z]+.>(.*?)</span>")}</span>'
                       f'<h3>{get(r"<h3>(.*?)</h3>")}</h3></a>\n')
    books = "".join(f'<img src="books/book_banners_and_square_images/{b.replace(" ", "%20")}%201000x1000-256.webp" alt="{b}" width="256" height="256" loading="lazy" decoding="async">' for b in BOOKS)
    music = "".join(f'<img src="apps/video-posters/v-{m}.webp" alt="" width="640" height="360" loading="lazy" decoding="async">' for m in MUSIC)
    return f"""  <section class="home-hero">
    <div>
      <h1>Android games and icon packs by <span>Mortek</span></h1>
      <p>{n_games.capitalize()} idle and strategy games and {n} icon packs, all on Google Play. An icon pack is &euro;1.99, paid once, with no ads and no subscription.</p>
      <div class="home-cta"><a class="btn" href="icon-packs.html">See icon packs</a><a class="btn btn--ghost" href="games-and-apps.html">See games</a></div>
    </div>
    <div class="launcher">
      <ul aria-label="Some of our icon packs">
          {launcher}
      </ul>
      <ul class="dock" aria-label="Some of our games">
          {dock}
      </ul>
    </div>
  </section>

  <section class="home-sec" aria-labelledby="home-games">
    <div class="home-head"><h2 id="home-games">Games</h2><a href="games-and-apps.html">All games</a></div>
    <div class="home-games">
{"".join(game_card(s, g) for s, g in gs.items())}    </div>
    <p class="home-more">Rather play in the browser? <a href="shadowrealm.html">Shadowrealm: Age of Darkness</a> is our online dark fantasy RPG.</p>
  </section>

  <section class="home-sec" aria-labelledby="home-packs">
    <div class="home-head"><h2 id="home-packs">Icon packs</h2><a href="icon-packs.html">All {n} packs</a></div>
    <p>For Nova, Lawnchair and other launchers that support icon packs. Every pack has 3,100+ icons, matching wallpapers and 16 languages.</p>
    <div class="ip-grid">
{"".join(ip_common.pack_card(p, *packs[p], ind="      ") for p in PACKS)}    </div>
    <nav class="chip-row chip-row--scroll" aria-label="Icon packs by style">
      {chips}
    </nav>
  </section>

  <section class="home-sec" aria-labelledby="home-guides">
    <div class="home-head"><h2 id="home-guides">New on the blog</h2><a href="blog.html">All articles</a></div>
    <div class="home-guides">
{guides}    </div>
  </section>

  <div class="home-sec home-duo">
    <section class="home-panel" aria-labelledby="home-books">
      <h2 id="home-books">Books</h2>
      <p>Self-help books by Maurice Moret on clarity, discipline and personal growth. <a href="books.html">See the books</a></p>
      <div class="home-strip">{books}</div>
    </section>
    <section class="home-panel" aria-labelledby="home-music">
      <h2 id="home-music">Music</h2>
      <p>Original music, from epic anime gaming to lo-fi beats. <a href="music.html">Listen</a> or try the <a href="music_visualizer.html">visualizer</a>.</p>
      <div class="home-strip home-strip--music">{music}</div>
    </section>
  </div>
"""


if __name__ == "__main__":
    page = rd("index.html")
    a, b = "  <!-- HOME:begin -->\n", "  <!-- HOME:end -->\n"
    new = page[: page.index(a) + len(a)] + build() + page[page.index(b):]
    print(f"home page: {blog_archives.save('index.html', new)} files written")
