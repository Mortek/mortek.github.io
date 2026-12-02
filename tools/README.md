# Site tools

- `build_icon_pack_pages.py`: rebuilds the 27 `<pack>-icon-pack.html` pages from the icon pack repo (store texts in `packs/<p>/store/listing_seo/en`, English screenshots `out/screenshots/<p>/en`, wallpapers `out/wallpapers/<p>`, feature graphics `out/feature/<p>/en.png`), writes WebP to `apps/icon-packs/<p>/`. Re-run after screenshots or texts change: `python3 -I tools/build_icon_pack_pages.py [--force] [pack ...]`.
- `build_icon_pack_posts.py`: generates the icon pack blog posts from `posts-src/icon-packs/posts.json`, refreshes the screenshots in the older posts, rebuilds the cards (blog.html), feed items and sitemap entries. Run the pages script first.
- `build_game_posts.py`: game blog posts (separate marker block in blog.html and feed.xml).
- `check_site.py`: offline link, sitemap, redirect and price check, prints `SITE OK`.

After any run: bump `CACHE` in `sw.js` and the `?v=` of `style.min.css`.

## Update flag (December 2026 big update)

`UPDATE_LIVE = False` at the top of `build_icon_pack_pages.py` and `build_icon_pack_posts.py` keeps the 14 newer packs (axolotl to robots) saying only what is live on Google Play production: 2,900+ icons and 12 matching wallpapers. After the 1.1.2 update is promoted, set both to `True` and rerun the pages script, then the posts script, then `build_icon_pack_hub.py`: the pages and posts then say 3,200+ icons, premium wallpapers, live wallpapers where `packs_update_report.md` shows a live clip, and (posts) 16 languages. The 27 older pages and posts are not covered by the flag and still need a manual pass at that point.
