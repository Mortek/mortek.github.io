#!/usr/bin/env python3
"""The blog pages. Run AFTER blog_card_images.py, then build_home.py, site_pass.py and bash generate-sitemap.sh.

posts-src/blog_cards.html holds the card of every post (written by the post builders, never published). From it this makes
  blog.html                    the hub: the newest posts of each type (HUB below) and links to the archives
  blog-<type>.html, -2, -3 ..  the archives with every post, 50 cards per page
Head, header and footer of the archives are copied from blog.html. Idempotent, writes only on change. No em dashes."""
import html
import os
import re
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
DOMAIN = "https://mortek.github.io"
PER = 50
TYPES = {
    "icon-packs": ("Icon Pack Guides, Reviews and Setup Tips", "Icon pack guides",
                   "Setup guides, reviews, theme ideas and the making of our Android icon packs for Nova, Lawnchair and other launchers.",
                   "Setup guides, reviews, home screen ideas and stories behind our Android icon packs, for Nova, Lawnchair and other launchers."),
    "games": ("Idle Game Guides and Tips for Android", "Game guides",
              "Beginner tips, upgrade order, boss guides and explainers for our idle and strategy games for Android.",
              "Beginner tips, upgrade order, boss guides and explainers for the Mortek idle and strategy games on Android."),
    "books": ("Clarity Series Book Articles", "Book articles",
              "Articles from the Clarity Series self-help books on habits, stoicism, focus, money, body language and health.",
              "Articles from the Clarity Series self-help books by Maurice Moret on habits, stoicism, focus, money, body language and health."),
}
CARDS = "posts-src/blog_cards.html"
# hub sections: type, heading, chip label, number of newest posts (24 in total)
HUB = [("icon-packs", "New icon pack guides", "Icon packs", 12), ("games", "New game guides", "Games", 6), ("books", "New book articles", "Books", 6)]


def rd(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def save(p, new):
    if not os.path.exists(p) or rd(p) != new:
        with open(p, "w", encoding="utf-8") as f:
            f.write(new)
        return 1
    return 0


def meta(t, key, value):
    return re.sub(r'(<meta (?:name|property)="%s" content=")[^"]*"' % re.escape(key), lambda m: m.group(1) + html.escape(value, quote=True) + '"', t, count=1)


def all_cards():
    """[(type, card)] of every post, in the order of the builders."""
    return [(m.group(1), m.group(0)) for m in re.finditer(r'    <a href="blog/[^"]+" class="article-card fade-in" data-type="([a-z-]+)"[^>]*>.*?\n    </a>\n', rd(CARDS), re.S)]


def newest(typ, n):
    """The n newest cards of a type by the date in the post, at most one per icon pack, game or book."""
    dated = []
    for i, (t, card) in enumerate(all_cards()):
        if t != typ:
            continue
        post = rd(re.search(r'href="(blog/[^"]+)"', card).group(1))
        game = re.search(r'data-game="([^"]+)"', card)
        packs = Counter(re.findall(r'href="\.\./([a-z0-9]+)-icon-pack\.html"', post)).most_common(1)
        about = game.group(1) if game else packs[0][0] if packs else i
        dated.append((re.search(r'"datePublished": *"([0-9-]+)"', post).group(1), -i, about, card))
    out, seen = [], set()
    for _, _, about, card in sorted(dated, key=lambda x: x[:2], reverse=True):
        if about not in seen:
            seen.add(about)
            out.append(card)
    return out[:n]


def hub(counts):
    chips = "\n      ".join(f'<a class="chip" href="blog-{typ}.html">{label}<b>{counts[typ]}</b></a>' for typ, _, label, _ in HUB)
    secs = ""
    for typ, h2, label, n in HUB:
        cards = "".join(newest(typ, n)).replace(" fade-in", "")
        secs += (f'\n  <section class="blog-sec" aria-labelledby="new-{typ}">\n    <div class="home-head"><h2 id="new-{typ}">{h2}</h2>'
                 f'<a href="blog-{typ}.html">All {counts[typ]}<span class="sr-only"> {html.escape(TYPES[typ][1].lower())}</span></a></div>\n    <div class="article-grid">\n{cards}    </div>\n  </section>\n')
    return (f'<main id="main-content" class="blog-main blog-hub">\n  <h1>The <span>Blog</span></h1>\n'
            '  <p class="blog-intro">Setup guides for our Android icon packs, tips for our games and articles from the Clarity Series books, by Maurice Moret.</p>\n'
            f'  <nav aria-label="All articles by subject">\n    <div class="chip-row">\n      {chips}\n    </div>\n  </nav>\n{secs}</main>\n')


def main():
    blog = rd("blog.html")
    allcards = all_cards()
    head = blog[: blog.index('<main id="main-content"')]
    tail = blog[blog.index("</main>"):]
    changed = 0
    for typ, (h1, label, desc, og) in TYPES.items():
        mine = [c for t, c in allcards if t == typ]
        pages = max(1, -(-len(mine) // PER))
        for n in range(1, pages + 1):
            fname = f"blog-{typ}.html" if n == 1 else f"blog-{typ}-{n}.html"
            title = f"{h1} | Mortek" if n == 1 else f"{label}, Page {n} | Mortek"
            if len(title) > 60:
                title = f"{label} | Mortek" if n == 1 else f"{label}, Page {n} | Mortek"
            d = desc if n == 1 else f"{desc} Page {n} of {pages}."
            h = head
            h = re.sub(r"<title>.*?</title>", lambda m: f"<title>{html.escape(title)}</title>", h, count=1)
            for k in ("og:title", "twitter:title"):
                h = meta(h, k, title)
            for k in ("description", "og:description", "twitter:description"):
                h = meta(h, k, d)
            h = h.replace("https://mortek.github.io/blog.html", f"{DOMAIN}/{fname}")
            nav = []
            if n > 1:
                nav.append(f'<a href="{"blog-%s.html" % typ if n == 2 else "blog-%s-%d.html" % (typ, n - 1)}" rel="prev">&larr; Newer</a>')
            nav.append(" ".join(
                (f'<a href="{"blog-%s.html" % typ if i == 1 else "blog-%s-%d.html" % (typ, i)}">{i}</a>' if i != n else f"<strong>{i}</strong>") for i in range(1, pages + 1)) if pages > 1 else "")
            if n < pages:
                nav.append(f'<a href="blog-{typ}-{n + 1}.html" rel="next">Older &rarr;</a>')
            navh = ('  <p class="blog-pager" style="text-align:center;margin:28px 0;line-height:2">' + " ".join(x for x in nav if x) + "</p>\n") if pages > 1 else ""
            body = (f'<main id="main-content" class="blog-main">\n  <h1>{html.escape(h1)}</h1>\n'
                    f'  <p class="blog-intro">{html.escape(desc)} <a href="blog.html" style="color:var(--accent)">All articles</a></p>\n\n'
                    f'  <div class="article-grid">\n' + "".join(mine[(n - 1) * PER: n * PER]) + "  </div>\n" + navh + "</main>\n\n")
            changed += save(fname, h + body + tail[len("</main>\n\n"):] if tail.startswith("</main>\n\n") else h + body + tail)
    changed += save("blog.html", head + hub(Counter(t for t, _ in allcards)) + tail[len("</main>\n"):])
    print(f"blog hub and archives: {changed} files written, {len(allcards)} posts")


if __name__ == "__main__":
    main()
