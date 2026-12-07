# Site tools

- `build_icon_pack_pages.py`: rebuilds the 27 `<pack>-icon-pack.html` pages from the icon pack repo (store texts in `packs/<p>/store/listing_seo/en`, English screenshots `out/screenshots/<p>/en`, wallpapers `out/wallpapers/<p>`, feature graphics `out/feature/<p>/en.png`), writes WebP to `apps/icon-packs/<p>/`. Re-run after screenshots or texts change: `python3 -I tools/build_icon_pack_pages.py [--force] [pack ...]`.
- `build_icon_pack_posts.py`: generates the icon pack blog posts from `posts-src/icon-packs/posts.json`, refreshes the screenshots in the older posts, rebuilds the cards (blog.html), feed items and sitemap entries. Run the pages script first.
- `build_game_posts.py`: game blog posts (separate marker block in blog.html and feed.xml).
- `check_site.py`: offline link, sitemap, redirect and price check, prints `SITE OK`.

- `ip_common.py`: shared by the three icon pack generators: the wave lists (`WAVE4`, `WAVE5`, joined in `NEW_WAVES`) and the `LIVE_PACKS` flag. Import it with `sys.path.insert(0, <tools dir>)` because `-I` drops the script folder from the path.

After any run: bump `CACHE` in `sw.js` and the `?v=` of `style.min.css` (currently `mortek-v169` and `?v=87`). Wave 5 (14 packs, in `WAVE5`, date `WAVE5_DATE`) has no screenshots yet: its pages omit the gallery and the posts omit the figures until `out/screenshots/<p>/en` exists (then rerun pages without arguments for those packs, posts and hub); its banner falls back to `packs/<p>/store/feature_1024x500.png` and its page names come from the config `pack_title`.

## New icon pack waves, and going live

Packs listed in `NEW_WAVES` (`ip_common.py`) are created from the Sushi page. Their images come from the icon pack repo: screenshots `out/screenshots/<p>/en`, feature graphic `out/feature/<p>/en.png`, icon `packs/<p>/store/icon_512.png`, wallpapers `out/wallpapers/<p>`; texts from `packs/<p>/store/listing_seo2/en` (same as `listing/en` for wave 4), the pack's config `tagline` for the cards. Wave 4 (14 packs) is in `WAVE4`; to add wave 5: fill `WAVE5`, add one entry per pack to `posts-src/icon-packs/posts.json` (copy a wave 4 entry; keys `"wave": 5` and `"date"`; keep the text free of any live or coming soon wording, the template adds it), run pages (give the pack names as arguments, a bare run also rewrites the 27 older pages from the current store texts, which drifts from what is committed), then posts, then hub, then `check_site.py`. The wave date used for sitemap entries of pages is `WAVE4_DATE` in `ip_common.py` (add a wave 5 date if it differs).

Packs of `NEW_WAVES` that are not in `LIVE_PACKS` have no Google Play link anywhere: pages and posts show a "Coming soon on Google Play" badge, the JSON-LD url is the page itself (offer availability PreOrder), and icon-packs.html lists them in the Incoming section with a card that links to the page. After a pack is published on Google Play: add it to `LIVE_PACKS`, rerun pages (`--no-images` is enough), posts and hub. The page and the post then get the Play badge and link, the card moves to the live cards, and the counts ("N icon packs ... all live") go up. Nothing else needs editing.

## Update flag (December 2026 big update)

`UPDATE_LIVE = False` at the top of `build_icon_pack_pages.py` and `build_icon_pack_posts.py` keeps the 14 newer packs (axolotl to robots) saying only what is live on Google Play production: 2,900+ icons and 12 matching wallpapers. After the 1.1.2 update is promoted, set both to `True` and rerun the pages script, then the posts script, then `build_icon_pack_hub.py`: the pages and posts then say 3,200+ icons, premium wallpapers, live wallpapers where `packs_update_report.md` shows a live clip, and (posts) 16 languages. The 27 older pages and posts are not covered by the flag and still need a manual pass at that point.
