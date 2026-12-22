#!/usr/bin/env python3
"""Type archives of the blog: blog-icon-packs.html, blog-games.html, blog-books.html (50 cards per page, pages 2 and up
are blog-<type>-<n>.html). Run AFTER blog_card_images.py (it copies the finished cards of blog.html), then
bash generate-sitemap.sh. Also writes the "Browse by type" block into blog.html (between BLOG-ARCHIVES markers).
Idempotent, writes only on change. No em dashes."""
import glob
import html
import os
import re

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


def main():
    blog = rd("blog.html")
    cards = re.findall(r'    <a href="blog/[^"]+" class="article-card fade-in" data-type="([a-z-]+)"[^>]*>.*?\n    </a>\n', blog, re.S)
    allcards = [(m.group(1), m.group(0)) for m in re.finditer(r'    <a href="blog/[^"]+" class="article-card fade-in" data-type="([a-z-]+)"[^>]*>.*?\n    </a>\n', blog, re.S)]
    head = blog[: blog.index('<main id="main-content"')]
    tail = blog[blog.index("</main>"):]
    changed = 0
    links = []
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
            navh = ('  <p class="blog-pager" style="text-align:center;margin:28px 0;line-height:2">' + " &middot; ".join(x for x in nav if x) + "</p>\n") if pages > 1 else ""
            body = (f'<main id="main-content" class="blog-main">\n  <h1>{html.escape(h1)}</h1>\n'
                    f'  <p class="blog-intro">{html.escape(desc)} <a href="blog.html" style="color:var(--accent)">All articles</a></p>\n\n'
                    f'  <div class="article-grid">\n' + "".join(mine[(n - 1) * PER: n * PER]) + "  </div>\n" + navh + "</main>\n\n")
            changed += save(fname, h + body + tail[len("</main>\n\n"):] if tail.startswith("</main>\n\n") else h + body + tail)
        links.append(f'<a href="blog-{typ}.html" class="related-card"><span class="related-badge">{len(mine)} articles</span><h4>{html.escape(h1)}</h4></a>')
    block = ('  <!-- BLOG-ARCHIVES:begin -->\n  <nav class="ip-posts" aria-label="Browse the blog by type">\n    <h2 style="text-align:center">Browse by type</h2>\n    <div class="related-grid">\n      '
             + "\n      ".join(links) + "\n    </div>\n  </nav>\n  <!-- BLOG-ARCHIVES:end -->\n")
    new = re.sub(r"  <!-- BLOG-ARCHIVES:begin -->.*?<!-- BLOG-ARCHIVES:end -->\n\n", "", blog, flags=re.S)
    new = new.replace('  <div class="blog-filters blog-filters--type"', block + '\n  <div class="blog-filters blog-filters--type"', 1)
    changed += save("blog.html", new)
    print(f"blog archives: {changed} files written")


if __name__ == "__main__":
    main()
