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
