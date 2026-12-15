#!/usr/bin/env python3
"""Adds to every *-icon-pack.html (idempotent, run AFTER build_icon_pack_pages.py, the posts builders and the hub):
  - the YouTube trailer (tools/pack_trailers.json, copied from ~/Trailers/youtube_links.json when that exists),
  - a "From the blog" block linking the pack's blog posts,
  - the .ip-back class on the "All icon packs" link (spacing).
Everything sits between <!-- ip-extra:begin --> and <!-- ip-extra:end --> right after <!-- ip:end -->."""
import glob, html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
HOME_LINKS = os.path.expanduser("~/Trailers/youtube_links.json")
REPO_LINKS = "tools/pack_trailers.json"

if os.path.exists(HOME_LINKS):
    src = json.load(open(HOME_LINKS, encoding="utf-8"))
    trailers = {p: v["url"].rsplit("/", 1)[-1].split("?")[0] for p, v in src.items() if v.get("url")}
    json.dump(trailers, open(REPO_LINKS, "w"), indent=1, sort_keys=True)
else:
    trailers = json.load(open(REPO_LINKS))

# slug -> pack from the post sources
owner = {}
for f in glob.glob("posts-src/*/*/*.json") + glob.glob("posts-src/*/*.json"):
    try:
        d = json.load(open(f, encoding="utf-8"))
    except Exception:
        continue
    if os.path.basename(f) == "posts.json" and isinstance(d, dict):   # icon-packs/posts.json: pack id -> entry
        for pk, x in d.items():
            if isinstance(x, dict) and x.get("slug"):
                owner.setdefault(x["slug"], pk)
        continue
    items = d if isinstance(d, list) else [d]
    for x in items:
        if isinstance(x, dict) and x.get("slug") and x.get("pack"):
            owner.setdefault(x["slug"], x["pack"])

by_pack = {}
for slug, pack in owner.items():
    path = f"blog/{slug}.html"
    if not os.path.exists(path):
        continue
    t = open(path, encoding="utf-8").read()
    h1 = re.search(r"<h1>(.*?)</h1>", t, re.S)
    by_pack.setdefault(pack, []).append((slug, html.unescape(h1.group(1)) if h1 else slug))

BLOG = open("blog.html", encoding="utf-8").read()


def badge_of(slug):
    m = re.search(r'<a href="blog/%s\.html" class="article-card[^>]*>\s*<span class="article-badge">(.*?)</span>' % re.escape(slug), BLOG)
    return m.group(1) if m else "Blog"


def block(pack, name):
    out = ["  <!-- ip-extra:begin -->"]
    vid = trailers.get(pack)
    if vid:
        out.append(f'''  <section class="ip-trailer fade-in" aria-label="Trailer">
    <h2>Watch the trailer</h2>
    <div class="ip-trailer-frame"><iframe src="https://www.youtube-nocookie.com/embed/{vid}" title="{html.escape(name, quote=True)} trailer" loading="lazy" allow="accelerometer; encrypted-media; picture-in-picture" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe></div>
  </section>''')
    posts = sorted(by_pack.get(pack, []), key=lambda s: (not s[0].endswith("-story"), s[0]))
    if posts:
        cards = "\n".join(f'      <a href="blog/{s}.html" class="related-card"><span class="related-badge">{html.escape(badge_of(s))}</span><h4>{html.escape(t)}</h4></a>' for s, t in posts)
        out.append(f'''  <section class="ip-posts fade-in" aria-label="Blog posts">
    <h2>From the blog</h2>
    <div class="related-grid">
{cards}
    </div>
  </section>''')
    out.append("  <!-- ip-extra:end -->")
    return "\n".join(out)


BACK_OLD = '<p><a href="icon-packs.html" style="color:var(--accent)">&larr; All icon packs</a></p>'
BACK_NEW = '<p class="ip-back"><a href="icon-packs.html" style="color:var(--accent)">&larr; All icon packs</a></p>'
n = 0
for page in sorted(glob.glob("*-icon-pack.html")):
    pack = page[: -len("-icon-pack.html")]
    t = open(page, encoding="utf-8").read()
    o = t
    t = re.sub(r"  <!-- ip-extra:begin -->.*?<!-- ip-extra:end -->\n?", "", t, flags=re.S)
    m = re.search(r"<h1>(.*?)</h1>", t, re.S)
    name = html.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip() if m else pack
    t = t.replace("<!-- ip:end -->\n", "<!-- ip:end -->\n" + block(pack, name) + "\n", 1)
    t = t.replace(BACK_OLD, BACK_NEW)
    if t != o:
        open(page, "w", encoding="utf-8").write(t)
        n += 1
print(f"{n} pack pages updated, {len(trailers)} trailers, {sum(len(v) for v in by_pack.values())} linked posts")
