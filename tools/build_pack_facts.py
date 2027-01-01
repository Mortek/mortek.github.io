#!/usr/bin/env python3
"""Current facts for the 69 icon packs, for the writers of posts-src/icon-pack-stories/<pack>/<slug>.{html,json}.

Reads the icon pack repo (ICONPACKS_REPO, default ~/Projects/mortek-icon-packs) and this site, writes tools/pack_facts.json.
Every pack entry has a "sources" object saying where each number came from. A number that cannot be determined from files is
null and its key is listed in the pack's "unknown" array (and in the top level "unknown" map). Nothing is guessed.
Run: python3 -I tools/build_pack_facts.py [pack ...]      No em dashes. With pack names only those entries are
(re)written and every other entry is kept.

Keys per pack: pack, page_name, page_file, story_slug, story_file, legacy_date, wave (null, 4 or 5), live_play (the 55 live packs,
ip_common.live_pack_ids), site_live (ip_common.is_live: what the site pages and the story template show; wave 4 packs are
still "Coming soon" there while LIVE_PACKS is empty), app_name, pack_title, play_title, tagline, version_name, version_code,
icon_noun, tile_name, icons, components, tile_colours, tile_colour_names, tile_styles, classic_wallpapers, premium_wallpapers,
live_wallpapers, languages, price_eur, icon_v3, texts (title, short, full, release_notes from store/listing_seo3/en).
"""
import ast, glob, html, importlib.util, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ip_common  # noqa: E402

SITE = os.path.dirname(HERE)
os.chdir(SITE)
REPO = os.environ.get("ICONPACKS_REPO", os.path.expanduser("~/Projects/mortek-icon-packs"))
sys.path.insert(1, REPO)  # packs/<p>/colourways.py of some packs import shared.*
OUT = os.path.join(HERE, "pack_facts.json")
NOT_ICONS = ("iconback", "iconmask", "iconupon")
D = "https://mortek.github.io"
POSTS_DATE = "2026-11-25"  # DATE in build_icon_pack_posts.py, used for generated posts without a date key


def rd(p):
    return open(p, encoding="utf-8").read()


def rel(p):
    return p.replace(REPO, "<repo>").replace(SITE, "<site>")


def story_index():
    """pack -> (story file, datePublished) read from the story pages as they are now."""
    out = {}
    for f in sorted(glob.glob("blog/*icon-pack-story.html")):
        t = rd(f)
        m = re.search(r'property="og:image" content="' + re.escape(D) + r'/apps/icon-packs/([^/]+)/banner\.webp"', t)
        if not m:
            continue
        d = re.search(r'"datePublished": "([0-9-]+)"', t)
        out[m.group(1)] = (f, d.group(1) if d else None)
    return out


def source_story_index():
    out = {}
    for jf in glob.glob("posts-src/icon-pack-stories/*/*.json"):
        j = json.load(open(jf, encoding="utf-8"))
        out[j["pack"]] = j
    return out


def read_text(p):
    return rd(p).strip() if os.path.exists(p) else None


def main():
    live_ids = set(ip_common.live_pack_ids(SITE))
    all_ids = sorted(os.path.basename(f)[: -len("-icon-pack.html")] for f in glob.glob("*-icon-pack.html"))
    posts = json.load(open("posts-src/icon-packs/posts.json", encoding="utf-8"))
    stories = story_index()
    src_stories = source_story_index()
    old = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {"packs": {}}
    facts, unknown_all = {}, {}
    only = sys.argv[1:]
    for pack in only or all_ids:
        pdir = os.path.join(REPO, "packs", pack)
        build = os.path.join(REPO, "build", pack)
        src, unk = {}, []
        e = {"pack": pack}

        page = rd(f"{pack}-icon-pack.html")
        e["page_file"] = f"{pack}-icon-pack.html"
        e["page_name"] = ip_common.page_name(page)
        src["page_name"] = f"<h1> of {pack}-icon-pack.html"
        wave = next((n for n, w in ((4, ip_common.WAVE4), (5, ip_common.WAVE5), (7, ip_common.WAVE7), (8, ip_common.WAVE8), (9, ip_common.WAVE9), (10, ip_common.WAVE10)) if pack in w), None)
        e["wave"] = wave
        e["live_play"] = pack in live_ids
        src["live_play"] = "ip_common.live_pack_ids (every pack page except WAVE5)"
        e["site_live"] = ip_common.is_live(pack)
        src["site_live"] = "ip_common.is_live (LIVE_PACKS); false means the site shows Coming soon on Google Play"

        # legacy story
        if pack in src_stories:
            e["story_slug"] = src_stories[pack]["slug"]
            src["story_slug"] = "posts-src/icon-pack-stories json (already rewritten)"
        elif pack in posts:
            e["story_slug"] = posts[pack]["slug"]
            src["story_slug"] = "posts-src/icon-packs/posts.json"
        elif pack in stories:
            e["story_slug"] = os.path.basename(stories[pack][0])[:-5]
            src["story_slug"] = "blog/*icon-pack-story.html whose og:image is this pack banner (older hand-made post)"
        else:
            e["story_slug"] = None
            unk.append("story_slug")
        e["story_file"] = f"blog/{e['story_slug']}.html" if e["story_slug"] else None
        prev = old.get("packs", {}).get(pack, {}).get("legacy_date")
        if prev:
            e["legacy_date"] = prev
            src["legacy_date"] = "kept from the previous pack_facts.json (the original publish date)"
        elif pack in posts and posts[pack].get("date"):
            e["legacy_date"] = posts[pack]["date"]
            src["legacy_date"] = "posts.json date"
        elif pack in stories and stories[pack][1]:
            e["legacy_date"] = stories[pack][1]
            src["legacy_date"] = "datePublished of the existing story page"
        elif pack in posts:
            e["legacy_date"] = POSTS_DATE
            src["legacy_date"] = "build_icon_pack_posts.py DATE default (posts.json has no date)"
        else:
            e["legacy_date"] = None
            unk.append("legacy_date")

        # config
        cfg_p = os.path.join(pdir, "config.json")
        cfg = json.load(open(cfg_p, encoding="utf-8")) if os.path.exists(cfg_p) else {}
        for k_out, k_cfg in (("app_name", "app_name"), ("pack_title", "pack_title"), ("play_title", "play_title"), ("tagline", "tagline"),
                             ("version_name", "version_name"), ("version_code", "version_code"), ("icon_noun", "icon_noun"),
                             ("tile_name", "tile_name"), ("price_eur", "price_eur")):
            v = cfg.get(k_cfg)
            e[k_out] = v
            if v is None:
                unk.append(k_out)
            else:
                src[k_out] = f"{rel(cfg_p)} {k_cfg}"
        if e["play_title"] is None and "play_title" in unk:
            unk.remove("play_title")
            e["play_title"] = read_text(os.path.join(pdir, "store", "listing_seo3", "en", "title.txt"))
            src["play_title"] = "store/listing_seo3/en/title.txt (config.json has no play_title)"
        if e["price_eur"] is None:
            e["price_eur"] = "1.99"  # studio price for every pack (site CLAUDE/spec: paid, one payment); config of older packs omits it
            unk.remove("price_eur")
            src["price_eur"] = "studio price for all icon packs (config.json has no price_eur for this pack)"
        e["icon_v3"] = os.path.exists(os.path.join(pdir, "icon_v3.png"))
        src["icon_v3"] = f"{rel(pdir)}/icon_v3.png exists"

        # languages
        i18n = os.path.join(pdir, "i18n.json")
        if os.path.exists(i18n):
            e["languages"] = len(json.load(open(i18n, encoding="utf-8")))
            src["languages"] = f"{rel(i18n)} top level keys"
        else:
            e["languages"] = None
            unk.append("languages")

        # icons (same rule as scripts/check_pack_counts.py) from the built resources
        draw = os.path.join(build, "res", "drawable-nodpi")
        icons_txt = os.path.join(build, "assets", "icons.txt")
        af = os.path.join(build, "res", "xml", "appfilter.xml")
        if os.path.isdir(draw) and os.path.exists(icons_txt):
            icons = {f[:-5] for f in os.listdir(draw) if f.endswith(".webp") and not f.startswith(NOT_ICONS)}
            txt = {l.split("|")[0] for l in rd(icons_txt).split("\n") if l}
            e["icons"] = len(icons)
            src["icons"] = f"{rel(draw)} webp count without iconback/iconmask/iconupon (as scripts/check_pack_counts.py); icons.txt agrees: {txt == icons}"
            if os.path.exists(af):
                e["components"] = len(re.findall(r'<item component="', rd(af)))
                src["components"] = f"{rel(af)} item count"
            else:
                e["components"] = None
                unk.append("components")
        else:
            e["icons"], e["components"] = None, None
            unk += ["icons", "components"]
            src["icons"] = f"no build output at {rel(build)}; check_pack_counts.py cannot count it"

        # tile colours
        cwp = os.path.join(pdir, "colourways.py")
        names = []
        if os.path.exists(cwp):
            try:
                spec = importlib.util.spec_from_file_location("cw_" + pack, cwp)
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                names = [c.get("name") for c in mod.CW]
            except Exception as ex:  # data module of the pack repo; null when it does not load
                src["tile_colours_error"] = repr(ex)[:100] + " (fell back to parsing the CW list with ast)"
                try:
                    for node in ast.parse(rd(cwp)).body:
                        if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "CW" for t in node.targets) and isinstance(node.value, ast.List):
                            for el in node.value.elts:
                                kw = {k.arg: k.value.value for k in getattr(el, "keywords", []) if isinstance(k.value, ast.Constant)}
                                names.append(kw.get("name"))
                except Exception:
                    names = []
        if names:
            e["tile_colours"] = len(names)
            e["tile_colour_names"] = names
            src["tile_colours"] = (f"len(CW) of {rel(cwp)}: every colourway including a dark extra one such as onyx; the store text may "
                                   "word it as ten plus one (see texts.full), so quote the colour count the way the text does")
        else:
            e["tile_colours"], e["tile_colour_names"] = None, None
            unk.append("tile_colours")
        if os.path.exists(cwp):
            m = re.search(r"^TILES\s*=\s*\[(.*?)\]", rd(cwp), re.M)
            e["tile_styles"] = re.findall(r'"([^"]+)"', m.group(1)) if m else None
            src["tile_styles"] = f"{rel(cwp)} TILES"
        else:
            e["tile_styles"] = None

        # wallpapers
        wp = os.path.join(pdir, "wallpapers", "manifest.json")
        if os.path.exists(wp):
            m = json.load(open(wp, encoding="utf-8"))
            e["premium_wallpapers"] = len(m.get("still", []))
            e["live_wallpapers"] = len(m.get("live", []))
            src["premium_wallpapers"] = f"{rel(wp)} still entries"
            src["live_wallpapers"] = f"{rel(wp)} live entries"
        else:
            e["premium_wallpapers"], e["live_wallpapers"] = None, None
            unk += ["premium_wallpapers", "live_wallpapers"]
        wpd = f"apps/icon-packs/{pack}/wp"
        n = len(glob.glob(wpd + "/*.webp"))
        if n:
            e["classic_wallpapers"] = n
            src["classic_wallpapers"] = f"<site>/{wpd}/*.webp (the 12 classic stills shown on the pack page)"
        else:
            e["classic_wallpapers"] = None
            unk.append("classic_wallpapers")

        # store texts
        td = os.path.join(pdir, "store", "listing_seo3", "en")
        texts = {k: read_text(os.path.join(td, k + ".txt")) for k in ("title", "short", "full", "release_notes")}
        e["texts"] = texts
        src["texts"] = f"{rel(td)}/*.txt"
        for k, v in texts.items():
            if v is None:
                unk.append("texts." + k)

        e["sources"] = src
        e["unknown"] = unk
        facts[pack] = e
        if unk:
            unknown_all[pack] = unk
    if only:  # add or refresh just these packs, keep every other entry as it was written
        facts = {**old["packs"], **facts}
        unknown_all = {p: f["unknown"] for p, f in facts.items() if f["unknown"]}
    out = {"note": "Generated by tools/build_pack_facts.py. null means not determinable from files; see unknown.",
           "summary": {"packs": len(facts), "live_play": sum(1 for f in facts.values() if f["live_play"]),
                       "wave5": sum(1 for f in facts.values() if f["wave"] == 5)},
           "unknown": unknown_all, "packs": facts}
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1, ensure_ascii=False)
        fh.write("\n")
    print(f"{len(facts)} packs written to tools/pack_facts.json; unknown facts in {len(unknown_all)} packs")


main()
