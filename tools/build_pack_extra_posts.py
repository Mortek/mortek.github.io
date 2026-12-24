#!/usr/bin/env python3
"""Extra icon pack blog posts, written like game posts.

Source: posts-src/icon-packs-extra/<pack>/<slug>.json + <slug>.html (body fragment, see docs/BLOG_POST_SPEC.md).
Writes blog/<slug>.html (same page template as the game posts, banner and icon from apps/icon-packs/<pack>/,
link to <pack>-icon-pack.html and the Google Play link), then rewrites the cards between the PACK-EXTRA-POSTS
markers in posts-src/blog_cards.html and the items between the same markers in feed.xml (markers are inserted after the
ICON-PACK-POSTS block when missing). The sitemap comes from generate-sitemap.sh (it scans blog/*.html).
Idempotent. Run: python3 -I tools/build_pack_extra_posts.py   No em dashes. Nothing is pushed."""
import glob, html, json, os, re, sys
from datetime import datetime
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ip_common  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
D = "https://mortek.github.io"
esc = html.escape
REQUIRED = ("slug", "title", "crumb", "subtitle", "description", "badge", "card", "date", "pack", "faq")


def rd(p):
    return open(p, encoding="utf-8").read()


tpl = rd("blog/whole.html")
head_tpl = tpl[:tpl.index('<script type="application/ld+json">')]
footer = tpl[tpl.index("<footer>"):]
shell = tpl[tpl.index("</head>"):tpl.index('<main id="main-content"')]

story = json.load(open("posts-src/icon-packs/posts.json", encoding="utf-8"))
LIVE = sorted(set(ip_common.live_pack_ids(ROOT)) | set(ip_common.LIVE_PACKS))  # the 55 older packs plus the live wave 5 packs (owner rule 2026-12-15: 3 posts per live pack)
ALL_PACKS = sorted(os.path.basename(f)[: -len("-icon-pack.html")] for f in glob.glob("*-icon-pack.html"))  # 69, wave 5 included
STORY_SRC = {}  # pack -> json of the rewritten story (posts-src/icon-pack-stories/<pack>/<slug>.json), filled below


def pack_info(pack, coming=False):
    page = rd(f"{pack}-icon-pack.html")
    name = ip_common.page_name(page)
    blurb = html.unescape(re.search(r'<meta name="description" content="([^"]*)"', page).group(1))
    return name, blurb, (f"{D}/{pack}-icon-pack.html" if coming else ip_common.PLAY_URL + pack)


def story_post(pack):
    """(slug, title) of the pack story post"""
    if pack in STORY_SRC:
        return STORY_SRC[pack]["slug"], STORY_SRC[pack]["title"]
    if pack in story:
        return story[pack]["slug"], story[pack]["title"]
    for f in glob.glob("blog/*icon-pack-story.html"):
        t = rd(f)
        if f'content="{D}/apps/icon-packs/{pack}/banner.webp"' in t:
            return os.path.basename(f)[:-5], html.unescape(re.search(r"<h1>(.*?)</h1>", t).group(1))
    return None


posts = []
# kind "extra": posts-src/icon-packs-extra (live packs only). kind "story": posts-src/icon-pack-stories, the rewritten pack
# story at its old URL (any of the 69 packs; one per pack; a pack that is not live on the site gets the Coming soon badge).
for kind, pattern in (("extra", "posts-src/icon-packs-extra/*/*.json"), ("story", "posts-src/icon-pack-stories/*/*.json")):
    for jf in sorted(glob.glob(pattern)):
        hf = jf[:-5] + ".html"
        p = json.load(open(jf, encoding="utf-8"))
        miss = [k for k in REQUIRED if k not in p]
        assert not miss, f"{jf}: missing keys {miss}"
        assert os.path.exists(hf), f"{jf}: no body file {hf}"
        assert p["pack"] == jf.split("/")[2], f"{jf}: pack key does not match the folder"
        if kind == "extra":
            assert p["pack"] in LIVE, f"{jf}: {p['pack']} is not a live pack"
        else:
            assert p["pack"] in ALL_PACKS, f"{jf}: {p['pack']} is not a pack"
            assert p["slug"].endswith("icon-pack-story"), f"{jf}: a story keeps its old slug (ends in icon-pack-story)"
            assert p["pack"] not in STORY_SRC, f"{jf}: second story source for {p['pack']}"
            STORY_SRC[p["pack"]] = p
        assert p["slug"] == os.path.basename(jf)[:-5], f"{jf}: slug differs from the file name"
        p["kind"] = kind
        p["body"] = rd(hf)
        posts.append(p)
posts.sort(key=lambda p: (p["date"], p["slug"]))
slugs = [p["slug"] for p in posts]
assert len(slugs) == len(set(slugs)), "duplicate slug"


def fix_body(b):
    def img(m):
        path = m.group(1)
        full = os.path.normpath(os.path.join("blog", path))
        assert os.path.exists(full), f"missing image {full}"
        w, h = Image.open(full).size
        return f'src="{path}" width="{w}" height="{h}"'
    return re.sub(r'src="((?:\.\./apps/icon-packs/|img/)[^"]+\.webp)"(?: width="\d+" height="\d+")?', img, b)


def words(b):
    return len(re.sub(r"<[^>]+>", " ", b).split())


for p in posts:
    pack, slug = p["pack"], p["slug"]
    coming = p["kind"] == "story" and not ip_common.is_live(pack)  # pack not on Google Play per the site flags: badge, no store link
    name, blurb, play = pack_info(pack, coming)
    if os.path.exists(f"blog/{slug}.html"):  # keep the CTA line of an existing post: the page description is the longer SEO text
        cta = re.search(r'<div class="blog-cta-text">\s*<h3>.*?</h3>\s*<p>(.*?)</p>', rd(f"blog/{slug}.html"), re.S)
        blurb = html.unescape(cta.group(1)) if cta else blurb
    modified = p.get("modified", p["date"])
    url = f"{D}/blog/{slug}.html"
    body = fix_body(p["body"])
    wc = words(body)
    rt = max(3, round(wc / 220))
    human = datetime.strptime(p["date"], "%Y-%m-%d").strftime("%B %Y")
    title, desc, faq = p["title"], p["description"], p["faq"]
    banner = f"../apps/icon-packs/{pack}/banner.webp"
    bw, bh = Image.open(banner[3:]).size
    og = f"{D}/apps/icon-packs/{pack}/banner.webp"
    head = head_tpl
    head = re.sub(r'<meta name="description" content="[^"]*">', lambda m: f'<meta name="description" content="{esc(desc)}">', head)
    head = re.sub(r"<title>.*?</title>", lambda m: f"<title>{esc(title)} | Mortek Blog</title>", head, count=1)
    head = re.sub(r'(<meta (?:property="og:title"|name="twitter:title") content=")[^"]*"', lambda m: m.group(1) + esc(title) + ' | Mortek Blog"', head)
    head = re.sub(r'(<meta (?:property="og:description"|name="twitter:description") content=")[^"]*"', lambda m: m.group(1) + esc(desc) + '"', head)
    head = head.replace("https://mortek.github.io/blog/whole.html", url).replace("https://mortek.github.io/og-books.png", og)
    head = head.replace('content="2026-04-09"', f'content="{p["date"]}"')
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": title, "description": desc,
          "author": {"@type": "Person", "name": "Maurice Moret"},
          "publisher": {"@type": "Organization", "name": "Mortek", "logo": {"@type": "ImageObject", "url": f"{D}/icon-512.png"}},
          "datePublished": p["date"], "dateModified": modified, "url": url, "image": og,
          "mainEntityOfPage": {"@type": "WebPage", "@id": url}, "wordCount": wc,
          "about": {"@type": "MobileApplication", "name": name, "url": play}}
    if coming:
        ld["about"]["offers"] = {"@type": "Offer", "availability": "https://schema.org/PreOrder"}
    bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": D + "/"},
        {"@type": "ListItem", "position": 2, "name": "Blog", "item": D + "/blog.html"},
        {"@type": "ListItem", "position": 3, "name": p["crumb"]}]}
    parts = [ld, bc]
    if faq:
        parts.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q["q"], "acceptedAnswer": {"@type": "Answer", "text": q["a"]}} for q in faq]})
    ldj = "".join(f'<script type="application/ld+json">\n{json.dumps(x, indent=2, ensure_ascii=False)}\n</script>\n' for x in parts)
    # related: other extras of the same pack, the pack story, then extras of other packs
    rel = [(q["slug"], q["badge"], q["title"]) for q in posts if q["pack"] == pack and q["slug"] != slug][:2]
    st = story_post(pack)
    if st:
        rel.append((st[0], "Making of", st[1]))
    rel = [r for r in rel if r[0] != slug]  # a story never links to itself
    others = [q for q in posts if q["pack"] != pack]
    if others and len(rel) < 3:
        q = others[sum(map(ord, slug)) % len(others)]
        rel.append((q["slug"], q["badge"], q["title"]))
    if p["kind"] == "story":  # stories fill all three slots with posts of other packs (deterministic, no repeats)
        i = sum(map(ord, slug))
        while others and len(rel) < 3 and i < sum(map(ord, slug)) + len(others) + 3:
            i += 1
            q = others[i % len(others)]
            if q["slug"] not in [r[0] for r in rel]:
                rel.append((q["slug"], q["badge"], q["title"]))
    relhtml = "".join(f'<a href="{s}.html" class="related-card"><span class="related-badge">{esc(b)}</span><h4>{esc(t)}</h4></a>\n      ' for s, b, t in rel[:3])
    faqhtml = ""
    if faq:
        faqhtml = "<h2>Frequently Asked Questions</h2>\n" + "".join(f"<h3>{esc(q['q'])}</h3>\n<p>{esc(q['a'])}</p>\n" for q in faq)
    page = head + ldj + shell + f'''<main id="main-content" class="blog-post">
  <div class="blog-post-header">
    <nav class="breadcrumb"><a href="/">Home</a><span>/</span><a href="../blog.html">Blog</a><span>/</span>{esc(p["crumb"])}</nav>
    <h1>{esc(title)}</h1>
    <p class="post-subtitle">{esc(p["subtitle"])}</p>
    <p class="post-meta">By Maurice Moret &middot; {human} &middot; <span class="reading-time">{rt} min read</span></p>
    <div class="article-banner"><img src="{banner}" alt="{esc(name)} banner" width="{bw}" height="{bh}" fetchpriority="high"></div>
  </div>

  <article class="blog-post-content">
{body}
{faqhtml}  </article>

  <div class="blog-cta">
    <img src="../apps/icon-packs/{pack}/icon.webp" alt="{esc(name)} app icon" width="256" height="256" loading="lazy">
    <div class="blog-cta-text">
      <h3>{esc(name)}</h3>
      <p>{esc(blurb)}</p>
      {'<span class="coming-soon-badge">Coming soon on Google Play</span>' if coming else f'<a href="{play}" target="_blank" rel="noopener" class="buy-btn">Get it on Google Play</a>'}
    </div>
  </div>
  <p style="text-align:center;margin-top:20px"><a href="../{pack}-icon-pack.html" style="color:var(--accent);font-size:0.9em">About {esc(name)} &rarr;</a></p>

  <div class="related-posts">
    <h3>Keep Reading</h3>
    <div class="related-grid">
      {relhtml}</div>
  </div>
</main>

''' + footer
    open(f"blog/{slug}.html", "w", encoding="utf-8").write(page)

cards = "".join(f'''    <a href="blog/{p["slug"]}.html" class="article-card fade-in" data-type="icon-packs">
      <span class="article-badge">{esc(p["badge"])}</span><span class="article-type article-type--pack">Icon Pack</span>
      <h3>{esc(p["title"])}</h3>
      <p>{esc(p["card"])}</p>
    </a>
''' for p in reversed(posts))
items = "".join(f'''  <item>
    <title>{esc(p["title"])}</title>
    <link>{D}/blog/{p["slug"]}.html</link>
    <guid>{D}/blog/{p["slug"]}.html</guid>
    <pubDate>{datetime.strptime(p["date"], "%Y-%m-%d").strftime("%a, %d %b %Y")} 00:00:00 +0000</pubDate>
    <description>{esc(p["description"])}</description>
  </item>

''' for p in posts)


def put(path, indent, body, after):
    t = rd(path)
    a, b = f"{indent}<!-- PACK-EXTRA-POSTS -->\n", f"{indent}<!-- /PACK-EXTRA-POSTS -->"
    if a not in t:
        t = t.replace(after, after + "\n" + a + b, 1)
        assert a in t, f"anchor {after!r} not found in {path}"
    t = re.sub(re.escape(a) + ".*?" + re.escape(b), lambda m: a + body + b, t, flags=re.S)
    open(path, "w", encoding="utf-8").write(t)


put("posts-src/blog_cards.html", "    ", cards, "    <!-- /ICON-PACK-POSTS -->")
put("feed.xml", "  ", items, "  <!-- /ICON-PACK-POSTS -->")

# sitemap: stories keep their old URL, so the entry normally exists; add it when missing (generate-sitemap.sh rewrites the file anyway)
sm = rd("sitemap.xml")
add = ""
for p in posts:
    loc = f"{D}/blog/{p['slug']}.html"
    if p["kind"] == "story" and loc not in sm:
        add += f"  <url>\n    <loc>{loc}</loc>\n    <lastmod>{p.get('modified', p['date'])}</lastmod>\n    <priority>0.6</priority>\n  </url>\n"
if add:
    open("sitemap.xml", "w", encoding="utf-8").write(sm.replace("</urlset>", add + "</urlset>"))
nstory = len(STORY_SRC)
print(len(posts) - nstory, "extra pack posts built,", nstory, "rewritten pack stories built")
