#!/usr/bin/env python3
"""Writes the seven book pages (<slug>-book.html). Head, header and footer are copied from books.html.

All texts come from the site: title, subtitle and ISBN from the book cards of books.html, the description from the book
box of the launch article (blog/<slug>.html), the facts from the books.html FAQ, the articles from
posts-src/blog_cards.html. Run after the post builders and blog_card_images.py, before site_pass.py. No em dashes."""
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blog_archives import meta, rd, save  # noqa: E402

DOMAIN = "https://mortek.github.io"
BOOKS = ["stop-overthinking", "the-stoic-mind", "dopamine-detox", "the-discipline-blueprint",
         "wealth-without-permission", "read-people-like-a-book", "whole"]
FACTS = [("&#128214;", "40 to 50 pages", "Designed to be read in one or two focused sittings"),
         ("&#9989;", "9 to 10 chapters", "With practical exercises you can start immediately"),
         ("&#128241;", "Kindle and paperback", "Available as a Kindle eBook and a paperback on Amazon"),
         ("&#128218;", "Completely standalone", "Part of The Clarity Series, readable in any order")]


def one(pattern, text):
    return re.search(pattern, text, re.S).group(1)


def book(slug, hub):
    cover = re.search(r'<img src="books/book_covers/([A-Za-z_]+)\.jpg"', rd(f"blog/{slug}.html").replace('="../', '="')).group(1)
    part = hub[hub.index(f'<img src="books/book_covers/{cover}.jpg"'):]
    post = rd(f"blog/{slug}.html")
    cta = post[post.index('<div class="blog-cta">'):]
    cards = [(m.group(0), m.group(1)) for m in re.finditer(r'    <a href="(blog/[^"]+)" class="article-card[^>]*>.*?\n    </a>\n', rd("posts-src/blog_cards.html"), re.S)]
    mine = [c for c, href in cards if href == f"blog/{slug}.html"] + [c for c, _ in cards if f'data-game="book-{slug}"' in c]
    return {
        "slug": slug,
        "cover": cover,
        "width": one(r'width="(\d+)"', part[:200]),
        "name": html.unescape(one(r'alt="([^"]+)"', part[:200])),
        "subtitle": one(r'<p class="(?:book|featured)-subtitle">(.*?)</p>', part),
        "isbn": one(r'ISBN (\d{13})', part),
        "text": one(r'<div class="blog-cta-text">.*?<p>(.*?)</p>', cta),
        "amazon": one(r'href="(https://www\.amazon\.com/dp/[A-Z0-9]+)"', cta),
        "cards": "".join(mine).replace(" fade-in", ""),
    }


def page(b, hub):
    url = f"{DOMAIN}/{b['slug']}-book.html"
    image = f"{DOMAIN}/books/book_covers/{b['cover']}.jpg"
    name, sub = html.unescape(b["name"]), html.unescape(b["subtitle"])
    title = f"{name}: Book by Maurice Moret | Mortek"
    desc = f"{name} by Maurice Moret. {sub}. Kindle eBook and paperback on Amazon."
    if len(desc) > 155:
        desc = f"{name} by Maurice Moret. {sub}."

    head = hub[: hub.index('<script type="application/ld+json">')]
    head = re.sub(r"<title>.*?</title>\n?", "", head, flags=re.S)
    head = head.replace('<style>.streaming-links', '<style>.streaming-links', 1)
    head = re.sub(r"\n<style>\.streaming-links.*?</style>", "", head, flags=re.S)
    for k in ("og:title", "twitter:title"):
        head = meta(head, k, title)
    for k in ("description", "og:description", "twitter:description"):
        head = meta(head, k, desc)
    for k in ("og:image", "twitter:image"):
        head = meta(head, k, image)
    # the cover is portrait, not the 1200x630 of the hub image
    head = re.sub(r'<meta property="og:image:(?:width|height)" content="\d+">\n', "", head)
    head = meta(head, "twitter:card", "summary")
    head = meta(head, "og:type", "book")
    head = head.replace(f"{DOMAIN}/books.html", url)

    ld = [{"@context": "https://schema.org", "@type": "Book", "name": name, "alternativeHeadline": sub,
           "description": html.unescape(b["text"]), "author": {"@type": "Person", "name": "Maurice Moret"},
           "image": image, "isbn": b["isbn"], "url": url},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": i, "name": n, "item": u} for i, (n, u) in enumerate(
                  [("Home", f"{DOMAIN}/"), ("Books", f"{DOMAIN}/books.html"), (name, url)], 1)]}]
    scripts = "".join(f'<script type="application/ld+json">\n{json.dumps(x, indent=2)}\n</script>\n' for x in ld)

    body = hub[hub.index("</head>"): hub.index('<main id="main-content"')]
    tail = hub[hub.index("</main>") + len("</main>"):]
    facts = "".join(f'    <div class="feature fade-in">\n      <div class="emoji" aria-hidden="true">{e}</div>\n'
                    f'      <strong>{h}</strong>\n      <p>{p}</p>\n    </div>\n' for e, h, p in FACTS)
    e = html.escape
    main = f"""<main id="main-content" class="apps-main book-main">
  <picture class="book-hero">
    <source srcset="books/book_covers/{b['cover']}.webp" type="image/webp">
    <img src="books/book_covers/{b['cover']}.jpg" alt="{e(name)} book cover" width="{b['width']}" height="600" fetchpriority="high">
  </picture>
  <h1>{e(name)}</h1>
  <p class="tagline">{e(sub)}<br>By Maurice Moret &middot; The Clarity Series</p>
  <p class="book-desc">{b['text']}</p>
  <a class="btn" href="{b['amazon']}" target="_blank" rel="noopener">Buy on Amazon</a>
  <p class="book-isbn">ISBN {b['isbn']}</p>

  <div class="features">
{facts}  </div>

  <section class="ip-posts book-posts" aria-labelledby="book-posts">
    <h2 id="book-posts">Articles from {e(name)}</h2>
    <div class="article-grid">
{b['cards']}    </div>
  </section>

  <p class="ip-back"><a href="books.html" style="color:var(--accent)">All 7 books in The Clarity Series</a></p>
</main>"""
    return f"{head}<title>{e(title)}</title>\n{scripts}{body}{main}{tail}"


def main():
    hub = rd("books.html")
    # the second button of every book on books.html leads to its page, the article is linked from there
    for s in BOOKS:
        hub = hub.replace(f'<a href="blog/{s}.html" class="buy-btn buy-btn--outline">Read Article</a>',
                          f'<a href="{s}-book.html" class="buy-btn buy-btn--outline">Book Details</a>')
    save("books.html", hub)
    changed = sum(save(f"{s}-book.html", page(book(s, hub), hub)) for s in BOOKS)
    print(f"book pages: {changed} files written")


if __name__ == "__main__":
    main()
