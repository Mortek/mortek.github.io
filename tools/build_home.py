#!/usr/bin/env python3
"""Home page: writes everything above the testimonials in index.html (between the HOME markers). The testimonials block is
hand-written and stays as it is.

Run: python3 -I tools/build_home.py   (after build_icon_pack_hub.py, seo_pass.py, blog_archives.py and build_media.py,
before site_pass.py, which adds the Play referrers). Idempotent.

Everything comes from what exists already: the games, their texts and order from build_games_page.py, the packs from
icon-packs.html, the guides from the blog cards. A game without a Play link stays off the home page. The choices are the
lists below.
No em dashes. Nothing is pushed."""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blog_archives  # noqa: E402  (also changes to the site root)
import build_games_page  # noqa: E402
import ip_common  # noqa: E402

LAUNCHER = ["liquidglass", "sakura", "pixel", "neon", "goldbullion", "capybara", "nebula", "stained", "vaporwave", "woolly", "boba", "origami"]
PACKS = ["axolotl", "frosted", "cozyisland", "platinum", "sushi", "memphis80s", "leather", "inkwash"]
BOOKS = ["Stop Overthinking", "The Stoic Mind", "Dopamine Detox", "The Discipline Blueprint"]
MUSIC = ["PLeP3KCnW1vyjTZAIb_Bc1vK6wdTlios6D", "PLeP3KCnW1vygHn1YMhNqFlXHCqOJ2Thah"]  # epic anime gaming, lo-fi beats

rd = blog_archives.rd


def short(name):
    return re.sub(r"( Icon Pack)?(:.*)?$", "", name)


def app(href, icon, label):
    return f'<li><a href="{href}"><img src="{icon}" alt="" width="72" height="72" decoding="async"><span>{label}</span></a></li>'


def game_card(slug, g):
    name, text, play = g
    b = build_games_page.banner(slug)
    return f"""      <article class="home-game">
        <a class="ip-link" href="{slug}.html"><img src="{b}-360.webp" srcset="{b}-360.webp 360w, {b}-720.webp 720w" sizes="(max-width:960px) 46vw, 280px" alt="" width="1024" height="500" loading="lazy" decoding="async"><h3>{name}</h3></a>
        <p>{re.split(r'(?<=[.!]) ', text)[0]}</p>
        <a class="ip-play" href="{play}" target="_blank" rel="noopener" aria-label="Get {name} on Google Play">Google Play</a>
      </article>
"""


def build():
    gs, packs = build_games_page.live(), ip_common.parse_cards(rd("icon-packs.html"))
    n = len(packs)
    n_games = build_games_page.number(len(gs))
    launcher = "\n          ".join(app(f"{p}-icon-pack.html", f"apps/icon-packs/{p}/icon.webp", short(packs[p][0])) for p in LAUNCHER)
    guides = ""
    for typ in ("icon-packs", "games", "books"):
        for c in blog_archives.newest(typ, 2):
            get = lambda rx: re.search(rx, c, re.S).group(1)
            picture = ip_common.card_img(get('article-card-img" src="([^"]+)"'))
            guides += (f'      <a href="{get(r"href=.(blog/[^ ]+html)")}" class="related-card">{picture}'
                       f'<span class="related-badge">{get(r"article-type--[a-z]+.>(.*?)</span>")}</span>'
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
    </div>
  </section>

  <section class="home-sec" aria-labelledby="home-games">
    <div class="home-head"><h2 id="home-games">Games</h2><a href="games-and-apps.html">All games</a></div>
    <div class="home-games">
{"".join(game_card(s, g) for s, g in gs.items())}    </div>
    <p class="home-more">Rather play in the browser? <a href="shadowrealm.html">Shadowrealm: Age of Darkness</a> is our online dark fantasy RPG.</p>
  </section>

  <section class="home-sec" aria-labelledby="home-roblox">
    <div class="home-head"><h2 id="home-roblox">New on Roblox</h2><a href="games-and-apps.html#roblox-games">Roblox games</a></div>
{"".join(build_games_page.roblox_card(s) for s in build_games_page.ROBLOX)}  </section>

  <section class="home-sec" aria-labelledby="home-realmkeep">
    <div class="home-head"><h2 id="home-realmkeep">Realmkeep</h2><a href="https://realmkeep.gg/" target="_blank" rel="noopener">realmkeep.gg</a></div>
    <div class="home-realm">
      <a class="home-realm-banner" href="https://realmkeep.gg/" target="_blank" rel="noopener" tabindex="-1" aria-hidden="true"><picture><source media="(max-width:640px)" srcset="apps/realmkeep-banner-800-tall.webp" width="800" height="685"><img src="apps/realmkeep-banner-1200.webp" srcset="apps/realmkeep-banner-1200.webp 1200w, apps/realmkeep-banner-2400.webp 2400w" sizes="(max-width:1200px) 96vw, 1160px" alt="" width="1200" height="336" loading="lazy" decoding="async"></picture></a>
      <img class="home-realm-mark" src="apps/realmkeep-mark.webp" alt="" width="72" height="72" loading="lazy" decoding="async">
      <p>Our monthly toplist of browser and online games, ranked by player votes. The race starts fresh on the first of every month, and you can list your own game for free.</p>
      <a class="btn" href="https://realmkeep.gg/" target="_blank" rel="noopener">Visit Realmkeep</a>
    </div>
  </section>

  <section class="home-sec" aria-labelledby="home-packs">
    <div class="home-head"><h2 id="home-packs">Icon packs</h2><a href="icon-packs.html">All {n} packs</a></div>
    <p>For Nova, Lawnchair and other launchers that support icon packs. Every pack has 3,300+ icons, matching wallpapers and 16 languages.</p>
    <div class="ip-grid">
{"".join(ip_common.pack_card(p, *packs[p], ind="      ") for p in PACKS)}    </div>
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
    # the head's meta descriptions are hand written: keep their pack count current
    count = len(ip_common.parse_cards(rd("icon-packs.html")))
    new = re.sub(r"\b\d+(?= Android icon packs)", str(count), new)
    print(f"home page: {blog_archives.save('index.html', new)} files written")
