# Blog post spec (game posts and extra icon pack posts)

Posts are written as two files and built by a script. Never edit `blog/<slug>.html`, `blog.html` cards or `feed.xml` items by hand for these posts. No em dashes and no en dashes anywhere (text, titles, json, captions). Hyphens inside words are fine.

## Where files go

| Kind | Folder | Builder |
|---|---|---|
| Game post (7 live games) | `posts-src/<game>/<slug>.html` + `<slug>.json` | `python3 -I tools/build_game_posts.py` |
| Extra icon pack post (55 live packs) | `posts-src/icon-packs-extra/<pack>/<slug>.html` + `<slug>.json` | `python3 -I tools/build_pack_extra_posts.py` |

Live games: void-swarm, capy-kingdom, crypto-mining-tycoon, tower-defense-kingdom, crystal-garden, stardust-quarry, prism-bastion. Not live: tiny-legion, arsenal-rush (never write posts or link store pages for them). Shadowrealm posts exist but are not part of this batch. Live packs: every `<pack>-icon-pack.html` page except the 14 wave 5 packs (`WAVE5` in `tools/ip_common.py`); `<pack>` is the id in the page file name (for example `kawaii`).

The file name is the slug: `<slug>.html` and `<slug>.json` with `"slug": "<slug>"`. Slugs are lower case words with hyphens, globally unique across all of `blog/`. Do not end a slug in `icon-pack-story` (reserved for the generated pack stories).

After writing: run the builder for your kind (the game builder first if you wrote game posts), then `python3 -I tools/check_unique_posts.py` (must print `UNIQUE OK`), then `python3 -I tools/check_site.py` (must print `SITE OK`). Both builders are idempotent. `bash generate-sitemap.sh` picks the pages up. Nothing in `sw.js` changes per post.

## The json file

Keys, all required except `game`:

```
slug         same as the file name without extension
title        h1 and <title>, 45 to 70 characters, unique
crumb        short breadcrumb label (2 to 5 words)
subtitle     one sentence under the title
description  meta description, 120 to 165 characters, unique across the site
badge        small label on cards: Guide, Tips, Explained, Making of, Update, Review (reuse what exists)
card         one or two sentences for the card in blog.html
date         YYYY-MM-DD (cards and feed are sorted by it; do not use a future date)
faq          list of {"q": "...", "a": "..."}; 3 to 5 entries, plain text only (no html), answers one to three sentences
pack         extra pack posts only: the pack id, must equal the folder name
```

The game is taken from the folder name for game posts, so no `game` key is needed. FAQ questions must be real questions a player would type. Do not copy a FAQ answer from another post.

## The html body

A fragment, no `<html>`, no `<h1>` (the template writes the h1, subtitle, banner, FAQ, call to action and "Keep Reading"). Allowed tags only: `<h2>`, `<p>`, `<ul>`/`<li>`, `<figure>`, `<a>`, `<strong>`, `<em>`. No `<h3>` in the body, no inline styles, no tables, no scripts. Do not write a FAQ section in the body (the json `faq` becomes the "Frequently Asked Questions" h2).

* Length 700 to 900 words (excluding FAQ). 5 to 8 `<h2>` sections. First paragraph is the hook and mentions the game or pack by name with a link.
* Every post needs its own angle (a task, a question or a decision a reader has), not a rewording of the launch post or the pack story. Check existing titles in `blog.html` before choosing.
* Do not reuse generic section headings across posts of the same game or pack ("Try it", "Conclusion", "Final thoughts"). `check_unique_posts.py` fails when one h2 appears in more than 3 posts of a game or pack.
* End with a short, concrete closing paragraph or checklist, not a sales line.

## Figures

```
<figure class="article-inline article-inline--portrait"><img src="img/<game>/<file>.webp" alt="describing what is on screen" loading="lazy"><figcaption>One plain sentence.</figcaption></figure>
```

* Use only images listed in `tools/blog_assets.json` (regenerate with `python3 -I tools/build_blog_assets.py` when assets change). Copy the `src` string exactly. The builder fills width and height and fails on a missing file.
* Games: `img/<game>/<file>.webp`. Phone screenshots are portrait: use `article-inline article-inline--portrait`. Tower Defense Kingdom images are landscape: use `article-inline` only. Do not add the banner (the builder adds it).
* Packs: `../apps/icon-packs/<pack>/shots/<name>-540.webp` (names such as preview, before-after, wallpapers, drawer, home, apply, folder, request), all 540x960 portrait, plus `wp/NN.webp` wallpapers. Banner and icon are added by the builder.
* Use 1 to 3 figures per post, each close to the text that talks about it. Alt text says what the screenshot shows; never claim something the image does not show. Never invent new image files; if a screenshot you need is missing, leave it out and mention it in your hand-off.

## Links

* The first mention of the game or pack links to its page: games `../<game>.html`, packs `../<pack>-icon-pack.html` (note `../`, posts live in `blog/`). Elsewhere link at most once per target.
* Other posts: `<slug>.html` (same folder). Only link slugs that exist in `blog/`.
* Google Play: the builder adds the store button; in the body link the store only through the page, not directly.
* No external links except official docs where unavoidable. No competitor names beyond launchers already named in existing posts (Nova, Lawnchair, Smart, Apex, ADW, Action).
* Pages of tiny-legion or arsenal-rush must not be linked.

## Tone

* First person singular, the solo developer ("I make", "I wanted"). Not "we".
* Plain language, short sentences, honest about limits ("it does not cover every app", "this part is slow early on"). No hype words, no exclamation marks, no emoji, no "ultimate", "revolutionary", "game changing".
* Say what is free and what costs money exactly as the game page says. Icon packs are paid apps (one payment, no ads, no subscription); never call a pack free.
* Facts only from the repos: no invented numbers, rankings, release dates, player counts, reviews or features. If a fact is not in the sources below, leave it out.
* No em dashes (U+2014), no en dashes (U+2013). Write ranges as "1 to 5". Use ", " or two sentences instead of a dash.
* Avoid copy-paste boilerplate between posts. Shared facts (language count, no ads) must be worded differently each time.

## Fact sources

* Games: `/home/maurice/Projects/mortek-games/apps/<game>/` (`CLAUDE.md`, `docs/`, `store/`) for void-swarm, capy-kingdom, stardust-quarry, prism-bastion. Crypto Mining Tycoon: `/home/maurice/Projects/crypto-mining-tycoon`. Tower Defense Kingdom: `/home/maurice/Projects/tower_defense_kingdom`. Crystal Garden: no repo found next to the others; use `crystal-garden.html`, the existing post in `posts-src/crystal-garden/` and ask the orchestrator for more. The game page on this site (`<game>.html`) is also a fact source. Existing posts show what is already said.
* Packs: `/home/maurice/Projects/mortek-icon-packs/packs/<pack>/` (`config.json` for name, colours, tagline and about; `store/listing_seo3/en/full.txt`, `title.txt`, `short.txt`), plus the pack page `<pack>-icon-pack.html` and its story post in `blog/`. Icon count, colours and wallpaper counts must match those files.

## What the builder produces

`blog/<slug>.html` with the shared post template, the banner (`blog/img/<game>/banner.webp` or `apps/icon-packs/<pack>/banner.webp`), JSON-LD (Article, BreadcrumbList, FAQPage), reading time from the word count, the call to action card with the Google Play button, a link to the game or pack page, and three "Keep Reading" links. Cards go between `<!-- GAME-POSTS -->` markers (games) or `<!-- PACK-EXTRA-POSTS -->` markers (extra pack posts) in `blog.html`, items between the same markers in `feed.xml`.

## Uniqueness gate

`tools/check_unique_posts.py` fails on duplicate slug, title, first five title words within a game or pack, meta description, an h2 repeated in more than 3 posts of one game or pack, and body similarity (6-word shingles, Jaccard above 0.25 for any two posts, above 0.15 within one game or pack). It prints the 10 most similar pairs. The old templated pack stories (they share a template and overlap 0.3 to 0.4) are listed in `tools/unique_posts_baseline.txt` and ignored; new posts are never added to that file. Reword the post instead of touching the baseline.
