#!/usr/bin/env python3
"""Build game blog posts from posts-src/<game>/<slug>.json + <slug>.html (body fragment).
Writes blog/<slug>.html, then rewrites the game cards between the GAME-POSTS markers in posts-src/blog_cards.html,
the feed items between the GAME-POSTS markers in feed.xml. Run: python3 -I tools/build_game_posts.py"""
import json, glob, os, re, html
from datetime import datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
import sys
sys.path.insert(0, os.path.join(ROOT, "tools"))
import build_games_page  # BANNERS, the games with renamed banner art
# Flip to True when Crystal Garden is live on Google Play (tools/crystal_garden_live.py does it).
CG_LIVE = True
CG_PLAY = "https://play.google.com/store/apps/details?id=com.mortek.crystalgarden"
GAMES = {
 "void-swarm": dict(name="Void Swarm: Idle Survivor", short="Void Swarm", url="https://play.google.com/store/apps/details?id=com.mortek.voidswarm", btn="Get it on Google Play", icon="apps/void swarm/app_icon.png", page="void-swarm.html", blurb="Pilot a lone drone against endless alien swarms. Upgrade your base while idle, with 20 weapons, 8 drones and 16 languages."),
 "crypto-mining-tycoon": dict(name="Crypto Mining: Idle Clicker", short="Crypto Mining", url="https://play.google.com/store/apps/details?id=com.mortek.cryptominingtycoon", btn="Get it on Google Play", icon="apps/crypto mining tycoon/app_icon.png", page="crypto-mining-tycoon.html", blurb="Tap to mine, buy upgrades, prestige for multipliers and build the ultimate crypto empire. An idle incremental game for Android."),
 "capy-kingdom": dict(name="Capy Kingdom: Idle Shooter", short="Capy Kingdom", url="https://play.google.com/store/apps/details?id=com.mortek.capykingdom", btn="Get it on Google Play", icon="apps/capy kingdom/app_icon.png", page="capy-kingdom.html", blurb="A calm capybara hero shoots on its own. Upgrade, merge and earn even offline."),
 "tower-defense-kingdom": dict(name="Tower Defense Kingdom: Idle TD", short="Tower Defense Kingdom", url="https://play.google.com/store/apps/details?id=com.mortek.towerdefensekingdom", btn="Get it on Google Play", icon="apps/tower defense kingdom/app_icon.png", page="tower-defense-kingdom.html", blurb="Defend your kingdom across 150 maps with elemental towers, fusion and relics."),
 "shadowrealm": dict(name="Shadowrealm: Age of Darkness", short="Shadowrealm", url="https://www.playshadowrealm.com", btn="Play free at playshadowrealm.com", icon=None, page="shadowrealm.html", blurb="A dark fantasy RPG played entirely in your browser. Build your character, forge gear, battle rivals and conquer four cities."),
}
D = "https://mortek.github.io"
GAMES["crystal-garden"] = dict(name="Crystal Garden: Idle Merge", short="Crystal Garden", url=CG_PLAY if CG_LIVE else D + "/crystal-garden.html", btn="Get it on Google Play" if CG_LIVE else "See the game page", icon="apps/crystal garden/app_icon.png", page="crystal-garden.html", blurb="Merge gems into crystals on 18 floating islands. A calm idle garden that pays offline." + ("" if CG_LIVE else " Coming soon to Google Play."))
GAMES["prism-bastion"] = dict(name="Prism Bastion: Idle Defense", short="Prism Bastion", url="https://play.google.com/store/apps/details?id=com.mortek.prismbastion", btn="Get it on Google Play", icon="apps/prism bastion/app_icon.png", page="prism-bastion.html", blurb="Slide your crystal core, pick glass weapons and hold the line. Earn while idle.")
# Tiny Legion is live on Google Play (checked 2026-12-16).
TL_LIVE = True
GAMES["tiny-legion"] = dict(name="Tiny Legion: Idle Horde", short="Tiny Legion", url="https://play.google.com/store/apps/details?id=com.mortek.tinylegion" if TL_LIVE else D + "/tiny-legion.html", btn="Get it on Google Play" if TL_LIVE else "See the game page", icon="apps/tiny legion/app_icon_v2.png", page="tiny-legion.html", blurb="Tap to spawn a tiny army, march down the lane and smash the doodle horde. 600 battles, 12 worlds, earns offline." + ("" if TL_LIVE else " Coming soon to Google Play."))
GAMES["hearthfield"] = dict(name="Hearthfield: Village Builder", short="Hearthfield", url="https://play.google.com/store/apps/details?id=com.mortek.hearthfield", btn="Get it on Google Play", icon="apps/hearthfield/app_icon_v2.png", page="hearthfield.html", blurb="A cozy village builder with light strategy. Gather, build, train troops and explore, also offline.")
GAMES["arsenal-rush"] = dict(name="Arsenal Rush: Idle Merge RPG", short="Arsenal Rush", url="https://play.google.com/store/apps/details?id=com.mortek.arsenalrush", btn="Get it on Google Play", icon="apps/arsenal rush/app_icon.png", page="arsenal-rush.html", blurb="Merge swords into 50 rarities and let your little knight fight. Earns while you are away.")
GAMES["stardust-quarry"] =dict(name="Stardust Quarry: Idle Miner", short="Stardust Quarry", url="https://play.google.com/store/apps/details?id=com.mortek.stardustquarry", btn="Get it on Google Play", icon="apps/stardust quarry/app_icon.png", page="stardust-quarry.html", blurb="Idle space miner: 100 planets, crew, comets, forge alloys, earn offline.")
# The Clarity Series books: posts-src/<folder>/ like a game, with kind="book" (card type Book, Amazon button, Book schema).
BOOKS = {
 "book-stop-overthinking": ("Stop Overthinking", "B0GHQQH4TY", "Stop Overthinking", "Stop Overthinking 1000x1000", "A practical guide to quieting your mind."),
 "book-the-stoic-mind": ("The Stoic Mind", "B0D32FRDHK", "The Stoic Mind", "The Stoic Mind 1000x1000", "Ancient wisdom for anxiety, distraction and the chaos of modern life."),
 "book-dopamine-detox": ("Dopamine Detox", "B0D8XJPTY9", "Dopamine Detox", "Dopamine Detox 1000x1000", "Reclaim your brain, focus and energy in a world designed to distract you."),
 "book-the-discipline-blueprint": ("The Discipline Blueprint", "B0G4XHM75Y", "The Discipline Blueprint", "The Discipline Blueprint 1000x1000", "Building unbreakable habits in a distracted world."),
 "book-wealth-without-permission": ("Wealth Without Permission", "B0DSZLWYSP", "Wealth Without Permission", "Wealth Without Permissions 1000x1000", "A practical guide to financial freedom for ordinary people."),
 "book-read-people-like-a-book": ("Read People Like a Book", "B0GHM7MDY4", "Read People Like a Book", "Read People Like a Book 1000x1000", "Understanding human behavior, body language and what people really mean."),
 "book-whole": ("Whole", "B0D8JTZCHP", "Whole", "Whole 1000x1000", "A practical guide to physical, mental, emotional, social, spiritual and environmental health."),
}
for _k, (_t, _asin, _short, _sq, _blurb) in BOOKS.items():
    GAMES[_k] = dict(kind="book", name=_t, short=_short, url=f"https://www.amazon.com/dp/{_asin}", btn="Buy on Amazon",
                     icon=f"books/book_banners_and_square_images/{_sq}.webp", page="books.html", blurb=_blurb + " By Maurice Moret.")

tpl = open("blog/whole.html", encoding="utf-8").read()
head_tpl = tpl[:tpl.index('<script type="application/ld+json">')]
footer = tpl[tpl.index("<footer>"):]
esc = html.escape

def banner_img(g, post):
    return f"../blog/img/{g}/{post.get('banner','banner')}.webp".replace("../blog/","")

posts = []
for jf in sorted(glob.glob("posts-src/*/*.json")):
    if not os.path.exists(jf[:-5] + ".html"): continue  # icon-packs/posts.json belongs to build_icon_pack_posts.py
    p = json.load(open(jf, encoding="utf-8")); g = jf.split("/")[1]
    p["game"] = g; p["body"] = open(jf[:-5] + ".html", encoding="utf-8").read()
    posts.append(p)
posts.sort(key=lambda p: (p["date"], p["slug"]))

def fix_body(b):
    # figures: <figure class="article-inline" ...> authored with src="img/<game>/x.webp"; make width/height real
    def img(m):
        src = m.group(1)
        path = "blog/" + src
        assert os.path.exists(path), f"missing image {path}"
        w, h = Image.open(path).size
        return f'src="{src}" width="{w}" height="{h}"'
    return re.sub(r'src="(img/[^"]+\.webp)"(?: width="\d+" height="\d+")?', img, b)
from PIL import Image

def words(b): return len(re.sub(r"<[^>]+>", " ", b).split())

for p in posts:
    g = GAMES[p["game"]]; slug = p["slug"]; url = f"{D}/blog/{slug}.html"
    body = fix_body(p["body"]); wc = words(body); rt = max(3, round(wc / 220))
    dt = datetime.strptime(p["date"], "%Y-%m-%d"); human = dt.strftime("%B %Y")
    title, desc = p["title"], p["description"]
    name = build_games_page.BANNERS.get(p['game'], 'banner')  # new art, new file name
    og = f"{D}/blog/img/{p['game']}/{name}.webp"
    banner = f"img/{p['game']}/{name}.webp"; bw, bh = Image.open("blog/" + banner).size
    related = [q for q in posts if q["slug"] != slug and q["game"] == p["game"]][:2]
    other = [q for q in posts if q["game"] != p["game"]]
    related.append(other[(hash(slug) % len(other))] if False else other[sum(map(ord, slug)) % len(other)])
    faq = p.get("faq", [])
    head = head_tpl
    head = re.sub(r'<meta name="description" content="[^"]*">', lambda m: f'<meta name="description" content="{esc(desc)}">', head)
    # by pattern, not by the template's text: seo_pass.py shortens the template page's own title
    head = re.sub(r"<title>.*?</title>", lambda m: f"<title>{esc(title)} | Mortek Blog</title>", head, count=1)
    head = re.sub(r'(<meta (?:property="og:title"|name="twitter:title") content=")[^"]*"', lambda m: m.group(1) + esc(title) + ' | Mortek Blog"', head)
    assert f"<title>{esc(title)} | Mortek Blog</title>" in head, "template title not replaced"
    head = re.sub(r'(<meta (?:property="og:description"|name="twitter:description") content=")[^"]*"', lambda m: m.group(1) + esc(desc) + '"', head)
    head = head.replace("https://mortek.github.io/blog/whole.html", url).replace("https://mortek.github.io/og-books.png", og)
    head = head.replace('content="2026-04-09"', f'content="{p["date"]}"')
    head = head.replace("style.min.css?v=84", "style.min.css?v=84")
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": title, "description": desc,
          "author": {"@type": "Person", "name": "Maurice Moret"},
          "publisher": {"@type": "Organization", "name": "Mortek", "logo": {"@type": "ImageObject", "url": f"{D}/icon-512.png"}},
          "datePublished": p["date"], "dateModified": p["date"], "url": url, "image": og,
          "mainEntityOfPage": {"@type": "WebPage", "@id": url}, "wordCount": wc, "about": {"@type": "Book" if g.get("kind") == "book" else "VideoGame", "name": g["name"], "url": g["url"]}}
    bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": D + "/"},
        {"@type": "ListItem", "position": 2, "name": "Blog", "item": D + "/blog.html"},
        {"@type": "ListItem", "position": 3, "name": p.get("crumb", title)}]}
    ldj = "".join(f'<script type="application/ld+json">\n{json.dumps(x, indent=2, ensure_ascii=False)}\n</script>\n' for x in [ld, bc] + (
        [{"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q["q"], "acceptedAnswer": {"@type": "Answer", "text": q["a"]}} for q in faq]}] if faq else []))
    shell = tpl[tpl.index("</head>"):tpl.index('<main id="main-content"')]
    cta_icon = f'<img src="../{g["icon"]}" alt="{esc(g["name"])} app icon" width="256" height="256" loading="lazy">' if g["icon"] else f'<img src="img/shadowrealm/banner.webp" alt="Shadowrealm: Age of Darkness" width="960" height="608" loading="lazy">'
    rel = "".join(f'<a href="{q["slug"]}.html" class="related-card"><span class="related-badge">{esc(q["badge"])}</span><h4>{esc(q["title"])}</h4></a>\n      ' for q in related)
    faqhtml = ""
    if faq:
        faqhtml = "<h2>Frequently Asked Questions</h2>\n" + "".join(f"<h3>{esc(q['q'])}</h3>\n<p>{esc(q['a'])}</p>\n" for q in faq)
    more = f'<p style="text-align:center;margin-top:20px"><a href="../{g["page"]}" style="color:var(--accent);font-size:0.9em">About {esc(g["name"])} &rarr;</a></p>' if g["page"] else ""
    page = head + ldj + shell + f'''<main id="main-content" class="blog-post">
  <div class="blog-post-header">
    <nav class="breadcrumb"><a href="/">Home</a><span>/</span><a href="../blog.html">Blog</a><span>/</span>{esc(p.get("crumb", title))}</nav>
    <h1>{esc(title)}</h1>
    <p class="post-subtitle">{esc(p["subtitle"])}</p>
    <p class="post-meta">By Maurice Moret &middot; {human} &middot; <span class="reading-time">{rt} min read</span></p>
    <div class="article-banner"><img src="{banner}" alt="{esc(g["name"])} key art" width="{bw}" height="{bh}" fetchpriority="high"></div>
  </div>

  <article class="blog-post-content">
{body}
{faqhtml}  </article>

  <div class="blog-cta">
    {cta_icon}
    <div class="blog-cta-text">
      <h3>{esc(g["name"])}</h3>
      <p>{esc(g["blurb"])}</p>
      <a href="{g["url"]}" target="_blank" rel="noopener" class="buy-btn">{esc(g["btn"])}</a>
    </div>
  </div>
  {more}

  <div class="related-posts">
    <h3>Keep Reading</h3>
    <div class="related-grid">
      {rel}</div>
  </div>
</main>

''' + footer
    open(f"blog/{slug}.html", "w", encoding="utf-8").write(page)

# blog cards (newest first) between markers
cards = "".join(f'''    <a href="blog/{p["slug"]}.html" class="article-card fade-in" data-type="{"books" if GAMES[p["game"]].get("kind") == "book" else "games"}" data-game="{p["game"]}">
      <span class="article-badge">{esc(p["badge"])}</span><span class="article-type article-type--{"book" if GAMES[p["game"]].get("kind") == "book" else "game"}">{"Book" if GAMES[p["game"]].get("kind") == "book" else "Game"}</span>
      <h3>{esc(p["title"])}</h3>
      <p>{esc(p["card"])}</p>
    </a>
''' for p in reversed(posts))
b = open("posts-src/blog_cards.html", encoding="utf-8").read()
b = re.sub(r"(<!-- GAME-POSTS -->\n).*?(    <!-- /GAME-POSTS -->)", lambda m: m.group(1) + cards + m.group(2), b, flags=re.S)
open("posts-src/blog_cards.html", "w", encoding="utf-8").write(b)

items = "".join(f'''  <item>
    <title>{esc(p["title"])}</title>
    <link>{D}/blog/{p["slug"]}.html</link>
    <guid>{D}/blog/{p["slug"]}.html</guid>
    <pubDate>{datetime.strptime(p["date"], "%Y-%m-%d").strftime("%a, %d %b %Y")} 00:00:00 +0000</pubDate>
    <description>{esc(p["description"])}</description>
  </item>

''' for p in posts)
f = open("feed.xml", encoding="utf-8").read()
f = re.sub(r"(  <!-- GAME-POSTS -->\n).*?(  <!-- /GAME-POSTS -->)", lambda m: m.group(1) + items + m.group(2), f, flags=re.S)
open("feed.xml", "w", encoding="utf-8").write(f)
print(len(posts), "posts built")
