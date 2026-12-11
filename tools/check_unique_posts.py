#!/usr/bin/env python3
"""Uniqueness gate for blog posts. Scans blog/*.html and the posts-src sources and exits 1 on:
 * duplicate slug (a file name, or a posts-src slug used twice, or a source slug without a built page)
 * duplicate or near-duplicate title (normalised; also the same first 5 words inside one game or pack)
 * duplicate meta description
 * the same H2 heading in more than 3 posts of one game or pack (the FAQ heading is exempt)
 * body similarity: word 6-gram shingle Jaccard above 0.25 for any two posts, above 0.15 for two posts of
   the same game or pack
Always prints the 10 most similar pairs. Run: python3 -I tools/check_unique_posts.py   No em dashes."""
import glob, html, itertools, json, os, re, sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
D = "https://mortek.github.io"
ANY_MAX, SAME_MAX, H2_MAX, N = 0.25, 0.15, 3, 6
EXEMPT_H2 = {"frequently asked questions"}
errors = []


def rd(p):
    return open(p, encoding="utf-8").read()


def norm(s):
    return re.sub(r"[^a-z0-9 ]+", "", html.unescape(s).lower().replace("-", " ")).split()


posts = {}  # slug -> dict
for f in sorted(glob.glob("blog/*.html")):
    slug = os.path.basename(f)[:-5]
    t = rd(f)
    m = re.search(r'<article class="blog-post-content">(.*?)</article>', t, re.S)
    if not m:
        continue  # blog/whole.html style templates or non post pages
    title = html.unescape(re.search(r"<h1>(.*?)</h1>", t, re.S).group(1))
    dm = re.search(r'<meta name="description" content="([^"]*)"', t)
    desc = html.unescape(dm.group(1)) if dm else ""
    og = re.search(r'<meta property="og:image" content="([^"]*)"', t)
    og = og.group(1) if og else ""
    g = re.search(r"/apps/icon-packs/([^/]+)/banner\.webp", og)
    k = re.search(r"/blog/img/([^/]+)/banner\.webp", og)
    group = ("pack:" + g.group(1)) if g else (("game:" + k.group(1)) if k else None)
    body = m.group(1)
    h2s = [norm(" ".join(norm(h))) and " ".join(norm(h)) for h in re.findall(r"<h2[^>]*>(.*?)</h2>", re.sub(r"<[^>]+>", lambda x: x.group(0) if x.group(0).startswith("<h2") or x.group(0) == "</h2>" else "", body), re.S)]
    text = html.unescape(re.sub(r"<[^>]+>", " ", body))
    posts[slug] = dict(slug=slug, title=title, desc=desc, group=group, h2=h2s, words=norm(text))

# sources: slug uniqueness and consistency
src_slugs = defaultdict(list)
for jf in (sorted(glob.glob("posts-src/*/*.json")) + sorted(glob.glob("posts-src/icon-packs-extra/*/*.json"))
           + sorted(glob.glob("posts-src/icon-pack-stories/*/*.json"))):
    if not os.path.exists(jf[:-5] + ".html"):
        continue
    j = json.load(open(jf, encoding="utf-8"))
    src_slugs[j["slug"]].append(jf)
    if j["slug"] != os.path.basename(jf)[:-5]:
        errors.append(f"slug differs from file name: {jf} ({j['slug']})")
    if j["slug"] not in posts:
        errors.append(f"source without built page (run the builders): {jf}")
for s, fs in src_slugs.items():
    if len(fs) > 1:
        errors.append(f"duplicate slug {s}: {', '.join(fs)}")
for s, fs in itertools.groupby(sorted(glob.glob("blog/*.html"), key=lambda f: f.lower()), key=lambda f: os.path.basename(f).lower()):
    if len(list(fs)) > 1:
        errors.append(f"duplicate slug (case): {s}")

plist = list(posts.values())
# titles and descriptions
seen_t, seen_d, seen_5 = {}, {}, {}
for p in plist:
    nt = " ".join(norm(p["title"]))
    if nt in seen_t:
        errors.append(f"duplicate title: {p['slug']} == {seen_t[nt]}: {p['title']}")
    seen_t[nt] = p["slug"]
    nd = " ".join(norm(p["desc"]))
    if nd and nd in seen_d:
        errors.append(f"duplicate meta description: {p['slug']} == {seen_d[nd]}")
    seen_d[nd] = p["slug"]
    if p["group"]:
        key = (p["group"], " ".join(norm(p["title"])[:5]))
        if key in seen_5:
            errors.append(f"same first 5 title words in {p['group']}: {p['slug']} and {seen_5[key]}")
        seen_5[key] = p["slug"]
# near duplicate titles (word set Jaccard >= 0.8)
tsets = [(p["slug"], set(norm(p["title"]))) for p in plist]
for (a, sa), (b, sb) in itertools.combinations(tsets, 2):
    if sa and sb and len(sa & sb) / len(sa | sb) >= 0.8 and " ".join(sorted(sa)) != " ".join(sorted(sb)):
        errors.append(f"near duplicate titles: {a} / {b}")
# repeated H2 per group
cnt = defaultdict(lambda: defaultdict(set))
for p in plist:
    if p["group"]:
        for h in set(p["h2"]):
            if h and h not in EXEMPT_H2:
                cnt[p["group"]][h].add(p["slug"])
for gname, hs in cnt.items():
    for h, ss in hs.items():
        if len(ss) > H2_MAX:
            errors.append(f"H2 '{h}' repeated in {len(ss)} posts of {gname}: {', '.join(sorted(ss))}")
# similarity
sh = {}
for p in plist:
    w = p["words"]
    sh[p["slug"]] = {tuple(w[i:i + N]) for i in range(len(w) - N + 1)}
pairs = []
for a, b in itertools.combinations(plist, 2):
    sa, sb = sh[a["slug"]], sh[b["slug"]]
    if not sa or not sb:
        continue
    inter = len(sa & sb)
    if not inter:
        continue
    j = inter / (len(sa) + len(sb) - inter)
    same = a["group"] is not None and a["group"] == b["group"]
    pairs.append((j, a["slug"], b["slug"], same))
    if j > ANY_MAX or (same and j > SAME_MAX):
        errors.append(f"similar bodies {j:.2f} ({'same ' + a['group'] if same else 'different groups'}): {a['slug']} / {b['slug']}")
pairs.sort(reverse=True)
print(f"{len(plist)} posts checked. Top 10 most similar pairs (6-gram Jaccard):")
print(f"{'jaccard':>8}  {'same':<5} pair")
for j, a, b, same in pairs[:10]:
    print(f"{j:>8.3f}  {'yes' if same else 'no':<5} {a}  /  {b}")
def key(e):
    return re.sub(r"bodies \d\.\d+", "bodies", e)


BASE = "tools/unique_posts_baseline.txt"
if "--write-baseline" in sys.argv:
    open(BASE, "w", encoding="utf-8").write("".join(sorted({key(e) + "\n" for e in errors})))
    print(f"baseline written: {len({key(e) for e in errors})} legacy findings")
    sys.exit(0)
legacy = set(rd(BASE).splitlines()) if os.path.exists(BASE) else set()
new = [e for e in errors if key(e) not in legacy]
print(f"{len(errors) - len(new)} legacy findings ignored (tools/unique_posts_baseline.txt, the old templated posts); {len(new)} new")
if new:
    print(f"\nUNIQUE FAIL: {len(new)} problem(s)")
    for e in new:
        print(" -", e)
    sys.exit(1)
print("UNIQUE OK")
