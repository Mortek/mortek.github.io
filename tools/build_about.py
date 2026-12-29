#!/usr/bin/env python3
"""About page: writes the head texts, the numbers and the timeline (between the ABOUT markers) of about.html.

Run: python3 -I tools/build_about.py   (after build_games_page.py and the icon pack builders, before site_pass.py). Idempotent.

The numbers are counted from the site: games with a Play link, packs that are live (ip_common.is_live), books on
books.html, posts in blog/. SONGS is the video count of the "Complete Collection" playlist on YouTube, read by hand.
The game and icon pack dates are the "Released on" dates of the Google Play listings; the others are the dates the pages
came on this site (git log). No download or user figures. No em dashes. Nothing is pushed."""
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blog_archives  # noqa: E402  (also changes to the site root)
import build_games_page  # noqa: E402
import ip_common  # noqa: E402

SONGS = "260+"  # 2026-12-25: albums 260 tracks, linked playlists about 268 videos
APPS, BOOKS, MUSIC, GOLD = "#D97706", "#F7931A", "#F59E0B", "#FBBF24"


def main():
    rd = blog_archives.rd
    games = len(build_games_page.live())
    packs = sum(ip_common.is_live(f[: -len("-icon-pack.html")]) for f in glob.glob("*-icon-pack.html"))
    books = len(set(re.findall(r"ISBN (\d{13})", rd("books.html"))))
    posts = len(glob.glob("blog/*.html"))
    number = build_games_page.number
    timeline = [
        ("March 2026", "The start", "mortek.github.io goes online as one page about one game.", APPS),
        ("April 2026", "Books, music and a first release", f"The site grows with {number(books)} self-help books, original music and the Music Visualizer. Crypto Mining: Idle Clicker comes out on Google Play.", BOOKS),
        ("May 2026", "Shadowrealm", "Shadowrealm: Age of Darkness gets its page: a dark fantasy RPG that runs in the browser, with guilds, PvP and a player-driven economy.", GOLD),
        ("October 2026", "Void Swarm", "A lone drone against endless alien swarms.", APPS),
        ("November 2026", "Four games and the first icon packs", "Tower Defense Kingdom, Capy Kingdom, Crystal Garden and Stardust Quarry come out on Google Play, and so do the first Android icon packs.", APPS),
        ("December 2026", f"{number(games).capitalize()} games, {packs} icon packs", "Prism Bastion and Tiny Legion come out, and the icon pack collection keeps growing. Slice the Rift, our first Roblox game, is released. Arsenal Rush is in the works.", APPS),
    ]
    stats = [(games, "Android games"), (packs, "Icon packs"), (books, "Books"), (SONGS, "Songs"), (posts, "Blog articles")]
    block = ('  <h2 class="section-heading">Mortek in Numbers</h2>\n  <div class="author-stats">\n'
             + "".join(f'    <div class="stat"><span class="stat-number">{n}</span><span class="stat-label">{label}</span></div>\n' for n, label in stats)
             + '  </div>\n\n  <h2 class="timeline-heading">Journey</h2>\n  <div class="timeline">\n'
             + "".join(f"""    <div class="timeline-item">
      <div class="timeline-dot" style="background:{c}"></div>
      <div class="timeline-content">
        <span class="timeline-date">{when}</span>
        <h3>{head}</h3>
        <p>{text}</p>
      </div>
    </div>
""" for when, head, text, c in timeline) + "  </div>\n")
    t = rd("about.html")
    a, b = "  <!-- ABOUT:begin -->\n", "  <!-- ABOUT:end -->\n"
    t = t[: t.index(a) + len(a)] + block + t[t.index(b):]
    desc = f"Maurice Moret is the maker behind Mortek: {number(games)} Android games, {packs} icon packs, {number(books)} self-help books and {SONGS} songs."
    t = re.sub(r'(<meta (?:name|property)="(?:og:|twitter:)?description" content=")[^"]*"', lambda m: m.group(1) + desc + '"', t)
    t = re.sub(r'("description": ")[^"]*"', lambda m: m.group(1) + desc + '"', t, count=1)
    print(f"about page: {blog_archives.save('about.html', t)} files written ({games} games, {packs} packs, {books} books, {posts} posts)")


if __name__ == "__main__":
    main()
