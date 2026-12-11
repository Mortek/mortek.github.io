# Numbers and alt text update (packs and games), 2026-12-11

## Job 1, numbers

- 110 extra pack posts (`posts-src/icon-packs-extra/**`, html and json, 131 files): `2,900+`/`2,900` became `3,200+`/`3,200` (kawaii: `3,100`, it has 3,184 icons by design); `12 (matching) wallpapers and/plus live wallpapers` became `12 classic wallpapers, 3 premium wallpapers and 3 live wallpapers`; other `12 (matching) wallpapers` became `12 classic wallpapers`. Languages (16) and price (1.99 euro) were already correct.
- Live pack pages: set `UPDATE_LIVE = True` in `tools/build_icon_pack_pages.py` and rebuilt only the 14 modern packs (axolotl, boba, capybara, catcafe, cloudpets, cozyisland, dinos, dragons, hologram, mochi, ocean, pixel, pups, robots) with `--no-images`. Diff limited to icon count, wallpaper wording and the live wallpaper note. One unrelated store-text wording drift in `ocean-icon-pack.html` was reverted.
- Bug fixed in `build_icon_pack_pages.py` and `build_icon_pack_posts.py`: the update report now says `3 stills + 3 live`, but the code looked for `+live`, so every pack was told "no live wallpaper yet". Now checks for `live`.
- `icon-packs.html` hub: no stale numbers found.

## Unresolved

- `UPDATE_LIVE` in `tools/build_icon_pack_posts.py` stays False: running it with True rewrites about 55 old story posts in `blog/`, `blog.html` and `feed.xml`, which the story agents own. Flip it after the stories land.
- The 41 older live pack pages (not in MODERN, so not covered by the flag) still say `2,900+ icons` and `12 matching wallpapers`; the store texts (listing_seo3) also still say 2,900+. Needs a decision: edit the pages by hand or extend the generator.
- Tile colours: facts count 11 (a dark extra colourway), store texts and posts say "ten" and name ten. Kept "ten"; changing to eleven needs the 11th colour name added in every list.
- Pack screenshots show `2992`/`3219` in the app preview title in places; alts quote what the screenshot shows.

## Job 2, alt text

- Pack posts: 185 alts rewritten from the real screenshots (4 sonnet agents), 43 trimmed to 25 words at a comma. All unique within a post, 8 to 25 words.
- Games: the old alts were mostly specific already. Rewritten: 5 Stardust Quarry Forge and 6 Home alts, 7 Prism Bastion alts (old ones described a core that the screenshots do not show), and 12 over-long or short alts for Void Swarm, Capy Kingdom and Tower Defense Kingdom. The same screenshot is still reused across posts of a game, with a different alt in each post.
- Builders run, `SITE OK`, `UNIQUE OK`.

## Round 2 (2026-12-11): 3,250+ icons and brand icons

- Owner decision: every pack has 3,250 icons (Kawaii 3,219) with redrawn icons for the top 250 brands. Texts now say `3,250+` (Kawaii `3,200+`). Done at the sources: `posts-src/icon-packs-extra`, `posts-src/icon-pack-stories`, `posts-src/icon-packs/posts.json` (also exact `3,219` in non-Kawaii stories became `3,250`, Kawaii `3,184` became `3,219`, and "almost/nearly 3,000" became `3,250+`), plus `ICONS_TXT`, `icons_txt()` and the store text rewrite in `tools/build_icon_pack_pages.py`, the CTA texts in `tools/build_icon_pack_posts.py`, and the hub regex in `tools/build_icon_pack_hub.py`. Pages, posts, `blog.html`, `feed.xml` and the hub were rebuilt.
- Brand sentence: `BRAND_NOTE` in `build_icon_pack_pages.py` adds one paragraph to the About section of all 69 pack pages (own drawings, not official logos, no affiliation); the existing "no company logos" store text disclaimers were kept. `BRAND_LI` in `build_icon_pack_posts.py` is the same sentence for its "What is inside" list (no post uses that template today). The extra posts and stories have no natural inside or what's new section and were not changed.
- Not changed: the store texts in the icon pack repo (`listing_seo3`) and `tools/pack_facts.json` (generated from them, still 2,900+ in places; the pages script rewrites the number on the fly). The Play listing says "No company logos are used", which now needs the owner's wording check next to the brand icons.

## Alt text still quoting 2,900+ (image shows it, needs new screenshots)

The generated copies in `blog/` carry the same alts.

- `posts-src/icon-packs-extra/critters/critter-pals-monster-collection-phone-theme-ideas.html`
- `posts-src/icon-packs-extra/robots/anatomy-of-a-tiny-robot-icon-chest-panel-to-antenna.html`
- `posts-src/icon-packs-extra/circuit/circuit-board-home-screen-solder-mask-colours.html`
- `posts-src/icon-packs-extra/pups/dog-owner-phone-theme-ideas-pups-and-treats.html`
- `posts-src/icon-packs-extra/sakura/sakura-hanami-phone-theme-ideas.html`
- `posts-src/icon-packs-extra/papercut/is-papercut-your-style-short-buyer-guide.html`
- `posts-src/icon-packs-extra/platinum/platinum-noir-five-reasons-to-skip-and-three-to-buy.html`
- `posts-src/icon-packs-extra/nebula/deep-sky-home-screen-wallpapers-widgets-nebula.html`
- `posts-src/icon-packs-extra/ocean/ocean-buddies-vs-axolotl-bubbles-vs-cloud-pets.html`
- `posts-src/icon-packs-extra/mochi/tea-shop-tray-phone-theme-ideas-mochi.html`
- `posts-src/icon-packs-extra/dragons/is-pocket-dragons-for-you-honest-guide.html`
- `posts-src/icon-packs-extra/chrome/liquid-metal-vs-skygloss-vs-liquid-glass.html`
- `posts-src/icon-packs-extra/gilded/gilded-vs-gold-bullion-vs-gemstones-gold-looks.html`
- `posts-src/icon-packs-extra/marquetry/marquetry-wood-vs-stitched-leather-vs-cozy-island.html`
- `posts-src/icon-packs-extra/planetatlas/old-astronomy-plates-behind-planet-atlas-icons.html`
- `posts-src/icon-packs-extra/chalk/chalk-classroom-home-screen-setup.html`
