# Numbers update, game posts (2026-12-11)

# Numbers update: Void Swarm

Verified against /home/maurice/Projects/mortek-games/apps/void-swarm/assets (data wins over docs).

## Counts from data
- Weapons 20 base (weapons.ron has 40 ids: 20 base + 20 evolved, of which 10 are passive evolutions and 10 are hybrids).
- Passives 15 (passives.ron), sectors 20 (sectors.ron), drones 8 (drones.ron), tiers 5 (tiers.ron).
- Research nodes 216 (research.ron, 4 branches: Economy, Combat, Survival, Expedition).
- Achievements 129 (achievements.ron). Boss families 5, attack kinds 7 (bosses.ron).
- Languages 16 (assets/i18n/*.ron). Note: the game CLAUDE.md still says 12 catalogs, the folder has 16.
- Offline ad: x3 after at least 300 s away (src/meta/save.rs).
- Drones, tiers, chests, routes, Rift, weekly challenge, streak and Endless figures in the posts all match drones.ron, tiers.ron, chests.ron, routes.ron, rift.ron, challenges.ron, endless.ron.

## Changes
| File | Old claim | New claim | Source |
|---|---|---|---|
| void-swarm.html (feature card) | 10 sectors with bosses | 20 sectors with bosses | assets/data/sectors.ron |
| void-swarm.html (feature card) | chase 100 achievements | chase 129 achievements | assets/data/achievements.ron |
| posts-src/void-swarm/idle-base-offline-earnings-explained.json (description) | "...prestige and rewarded boosts explained simply." (166 chars) | "...prestige and boosts explained." (limit 165) | length rule only, no fact change |
| posts-src/void-swarm/void-swarm-beginner-tips.json (description) | "...offline earnings well." (168 chars) | "...offline earnings." | length rule only |
| posts-src/void-swarm/void-swarm-contracts-curses-rift.json (description) | "which to try first" (166 chars) | "what to try first" | length rule only |

All other posts (all 10 html and json) already matched the data: no change needed.

## Unverifiable numbers removed
None.

## Not touched
void-swarm-incrementaldb.txt has no numbers. The posts say "10 evolutions", which is correct for passive-paired evolutions; the 10 hybrid weapons (two maxed weapons merge) are not mentioned and were left alone.

# Capy Kingdom numbers update (game 1.5.11, data in apps/capy-kingdom/assets/data)

## Changes per file

SITE/capy-kingdom.html (features block)
- "10 biomes / From Hot Springs to Sky Islands, with 40 grumpy critters and 16 named bosses" -> "30 worlds / From Hot Springs to Moon Picnic, with 97 grumpy critters and 40 named bosses". Source: biomes.ron (30 entries), critters.ron (97), bosses.ron (40).
- "28 pets" -> "44 pets". Source: pets.ron (44 entries).
- "tree of 44 permanent perks" -> "74". Source: perks.ron (74 nodes, 5 branches).

posts-src/capy-kingdom/is-capy-kingdom-worth-playing.html
- "10 biomes, Hot Springs to Sky Islands, 40 critters, 16 bosses" -> "30 worlds, Hot Springs to Moon Picnic, 97 critters, 40 bosses". Source: biomes.ron, critters.ron, bosses.ron.
- "Yuzu Tree of 44" -> "74". Source: perks.ron.
- "13 hats" -> "20 hats". Source: products.ron `skins` (20 entries).

posts-src/capy-kingdom/capy-kingdom-rebirth-guide.html, idle-shooter-games-android-explained.html, capy-kingdom-what-to-upgrade-first.html
- "44 permanent perks" -> "74". Source: perks.ron.

posts-src/capy-kingdom/capy-kingdom-what-to-upgrade-first.html and .json (FAQ)
- "Buy a weapon / Buy a pet starting at 100 and 150 gems, each purchase dearer, always a random Common" -> "each costs 100 gems, the price of one crate or egg pull, same odds for a single item; the 10 + 1 pull at 900 gems is the better deal". FAQ: "give one random Common item and cost more with each purchase" -> "roll one random item for 100 gems, the price of a single pull". Source: collection.ron (pull_price 100, ten_price 900, ten_count 11), src/meta/collection/actions.rs (buy_price = pull_price, same odds as a pull).

posts-src/capy-kingdom/capy-kingdom-boss-mechanics-counters.html and .json
- "six mechanics" / "Six tricks" / subtitle and card "Six/six" -> seven (Split added in 1.5.1, counters Explosive and Pierce). Added Split to the intro list, the pairing list and the quick reference; "Explosive appears in three rows" -> "four rows"; description now "...dodger, enrage and split do..." (163 chars). Source: src/data/bosses.rs (MechanicKind, counters()), bosses.ron (Professor Bookworm).

## Verified and unchanged
30 worlds (10 x 25 stages, 20 x 100, Moon Picnic from stage 2151, stage cap 2500), 57 new critters and 24 new bosses (97-40, 40-16), five enemy behaviours, 9 shot patterns, 60 weapons, effects (Burn, Slow 2 s, Knockback, Split), counter pairings and x1.5, boss timer and stage timer (45 s base), 5 steps per stage, offline 8 h default and 24 h max at 25 percent rate, trips (stage 5/30/120, 30 min / 2 h / 8 h, 3 pets), calendar (7 days, streak milestones 7/30/100), 5 missions and 1 free reroll, Boss Rush (stage 10, 9 tiers, 5 twists), rebirth (unlock stage 60, 1 + 0.06 per Yuzu, catch-up dash 20 s and 25 stages), rarity unlock stages 10/25/60/120, merge 4 Epic, 16 languages (16 files in assets/i18n, matches the language list in the worth-playing post), incrementaldb txt (no numbers).

## Unverifiable numbers removed
None.

## Notes for the owner
- idle-shooter-games-android-explained.json description is 167 characters (limit 165); pre-existing, not changed because it is not a fact fix.
- Same stale numbers (44 perks, 28 pets, 40 critters, 16 bosses, 13 hats) also exist in the built copies SITE/blog/*.html; the builder was not run, so they update on the next build. Other site pages (games-and-apps etc.) were not searched beyond a grep for these phrases, which matched only the files above.

# Numbers update: crypto-mining-tycoon

Sources are in /home/maurice/Projects/crypto-mining-tycoon (data wins over CLAUDE.md).

## posts-src/crypto-mining-tycoon/crypto-mining-tycoon-progress-faster.html
- Old: "The tree has 28 upgrades in four branches". New: "60 nodes in four branches" (4 branches x 15, tiers 1 to 11). Source: scripts/research_system.gd NODES.
- Old: "Higher plants give more mode slots, up to 4". New: "up to 5". Source: scripts/energy_system.gd MODE_SLOTS_BY_TIER (max 5, before store bonus).

## posts-src/crypto-mining-tycoon/crypto-mining-tycoon-progress-faster.json
- faq: "has 28 upgrades across four branches" -> "has 60 nodes across four branches". Source: scripts/research_system.gd.

## posts-src/crypto-mining-tycoon/crypto-mining-tycoon-beginner-tips.html
- Old: "three daily challenges, three weekly ones and one monthly one". New: "two weekly ones". Source: scripts/challenge_system.gd (weekly_challenge_progress = [0.0, 0.0]).

## posts-src/crypto-mining-tycoon/crypto-mining-tycoon-idle-clicker-games-explained.html
- Old: "35 number suffixes, up to 1e108". New: "52 number suffixes, up to 1e159". Source: scripts/game_manager.gd NUMBER_SUFFIXES.

## posts-src/crypto-mining-tycoon/crypto-mining-tycoon-prestige-and-ascension-explained.html
- Old: milestone ladder "up to level 100, with unique rewards at 50, 75 and 100". New: "up to level 300, unique rewards at 50, 75 and 100 and then every 25 levels up to 250". Source: scripts/game_manager.gd PRESTIGE_MILESTONES_DATA, PRESTIGE_UNIQUE_MILESTONES.

## posts-src/crypto-mining-tycoon/crypto-mining-tycoon-is-it-worth-playing.html
- Old: Diamond Hands "grows up to 10 percent". New: "grows the longer you hold" (number removed). Code is logarithmic with no cap (game_manager.gd get_diamond_hands_multiplier, ~24% after a week), while the store text still says 10%. Unverifiable as a cap, so removed.

## crypto-mining-tycoon.html
- Old: "20 Upgrades ... to the Omniminer". New: "30 Upgrades ... to the Omega Nexus". Source: scripts/game_manager.gd UPGRADE_DATA (30 tiers, last omeganexus).
- Old: "3 daily + 3 weekly + 1 monthly". New: "3 daily + 2 weekly + 1 monthly". Source: challenge_system.gd.
- What's New block: v4.6.11 (May 18, 2026) -> v4.12.0 (Nov 30, 2026) with its two entries. Source: scripts/changelog_data.gd, export_presets.cfg (version/name 4.12.0).

## Verified, unchanged
16 languages (data/translations.csv header: en nl es fr de pt ja ko zh ru it tr zh_TW id pl vi); offline cap 12/24 h, comeback 25 percent after 24 h, daily allowance 24/48 h, 5 s minimum; combo cap 10x and crit 50x; first prestige 1 billion, Ascension from 10 prestige levels plus 3 each; RP 4 per prestige and 30 per Ascension; 6 managers; 8 rig slots; plants (Solar 100, Wind 200 upgrades); 6 artifact families and rarities, Exotic 1 of 996; Codex steps and rewards; 7 raid bosses, 30 s, 20 taps/s, attempts 1 + max 3 bonus (2 ads, 2 coins, 15 min each); contracts 3 slots, 6 h offers, targets and rewards; seasons 28 days, 5 goals x 200, milestones 100/250/450/700/1000, 7 day grace, 6 themes; Auto Clicker 5 taps/s; 50+ skins (52 pickaxe skins in icon_generator.gd).

## Unverifiable and left as is (flag)
- "Skin Pack with 50+ pickaxe skins": store text says 50+ but store_system.gd purchase message says "20 unique pickaxe skins". Left unchanged, owner should decide.
- Screenshot-based figures (prestige level 36, 57.79 quadrillion, +180.08 UDc/s) are example values, not game constants.
- JSON title/description lengths were not changed.

# Numbers update: tower-defense-kingdom

Source of truth: /home/maurice/Projects/tower_defense_kingdom (data files win over docs). Game is at 1.4.0 (export_presets.cfg).

## Changes

| File | Old claim | New claim | Source |
|---|---|---|---|
| posts-src/tower-defense-kingdom/what-is-tower-defense-kingdom.json (description, card, faq answer) | 100 maps | 150 maps | scripts/map_data.gd (150 entries; CLASSIC_COUNT 100 plus levels 101 to 150), store/listing/en/full.txt |
| posts-src/tower-defense-kingdom/what-is-tower-defense-kingdom.html | 100 campaign maps | 150 campaign maps | same |
| posts-src/tower-defense-kingdom/what-is-tower-defense-kingdom.html | 25 enemy types | 29 enemy types (32 defined, 3 marked hide_in_guide: Slimeling, Plague Spore, Dragon Lord boss) | scripts/enemy_data.gd, main.gd:8236 |
| posts-src/tower-defense-kingdom/progress-faster-tower-defense-kingdom.html | The campaign has 100 maps | 150 maps | scripts/map_data.gd |
| posts-src/tower-defense-kingdom/castle-income-offline-gold-gems.html | Climbing to level 10 costs 360 gems in total | 1,800 gems in total (360 is only the last step, 40 x L summed for L 1 to 9) | scripts/castle_income.gd upgrade_cost, docs/ECONOMY.md table |
| posts-src/tower-defense-kingdom/castle-income-offline-gold-gems.html | level 10 costs 360 gems and returns 120 gems a day | costs 1,800 gems, returns 120 a day, pays back in about 15 days | same |
| tower-defense-kingdom.html (meta description, og:description, twitter:description, JSON-LD description, tagline) | 100 maps | 150 maps | scripts/map_data.gd |
| tower-defense-kingdom.html (feature card) | 100 maps | 150 maps | scripts/map_data.gd |

JSON title (45-70) and description (120-165) lengths are unchanged in character count.

## Verified, no change needed

Towers (4 elements, costs 100/100/125/125, base damage and range, 5 stats plus special to level 5, 60 percent sell refund, reinforce 10), 6 fusions and their stats, min 3 levels, half carry-over, 11 combos (6 pair, 4 triple, 1 quad) with multipliers and durations, 1.5 s window, mastery 25/100/300/800/2000 and 5 percent per level, hero powers (unlock 3/5/10/20, numbers, cooldowns, refill ad 1 per battle and 5 a day), golden enemies (3 percent, max 3, 1.6x hp, 1.15x speed, 5x gold min 30, 2 gems, 5 drops a day), enemy numbers (armour, shield 55 percent, regen 3 percent, healer 15 per 2 s, hexer 170 px 6 s 5 s), castle (max level 30, 8 h cap, gold and gem curve, 25,480 for 10 to 30, 180 gems vs 190 pack), banked gold (600 start gold, 2x cap, caps 4,304 / 6,982 / 14,748 / 40,232 / 82,608 / 147,740, study margins), ads (all caps and amounts, 250 gems a day), store (4.99 for Remove Ads, VIP, Speed Boost; gem packs 0.99 to 49.99, 190 to 12,500; VIP 25 gems 250 gold), relics (24, 6 sets of 4, slots at 10/40/70/180, 2 boss drops a run, season tier 30), daily challenge (2 gems a wave to 50, streak 5 up to 7), endless (2 a wave, cap 200, boss every 10), expedition (10 stages, 20 lives, 3 offers), mutators, stars (90 / 50 percent of lives), gems 5 per star plus waves, early send bonus 30 minus 5 a second, slots 8 to 12.

Languages: scripts/localization.gd LANGUAGES has 16 entries (en, nl, es, fr, de, pt, ja, ko, zh, ru, it, tr, zh_TW, id, pl, vi). The post list of 16 matches.

## Not touched

tower-defense-kingdom-incrementaldb.txt: contains none of these numbers.

## Unverifiable numbers removed

None. One soft claim left as is: "about ten ad views" a day in ads-and-purchases (6 gem + 3 head start + ... is consistent with caps, not a hard number in code).

# Numbers update: crystal-garden

Source: Unity project in /home/maurice/Projects/mortek-games/unity/crystal-garden (Balance.cs, DailyReward.cs, BlightSystem.cs, GemShop.cs, Resources/I18n, docs/unity/crystal-garden-products.md). Source-verified, not page-only.

## Verified, unchanged
- 18 islands, 6 tiers each, 108 gems (Balance.IslandCount, TiersPerIsland, GemCount). All posts and crystal-garden.html.
- 5 x 5 board, 25 cells (BoardSize; the extra-row shop item is retired). Beginner tips, what-is, crystal-garden.html.
- Shadow blight: 3 taps (BlightHp = 3), 1 gem per cleanse, slows neighbour income, Calm garden setting exists (settings.calm). Blight, tips, what-is, gem shop posts, page.
- Daily reward: 7 day cycle, streak survives one missed day, two missed days reset (CycleLength 7, GraceDays 1). Islands post, what-is, page.
- Gem shop: cheaper seeds, tap recovery, offline cap, x2 boost, Dusk/Night/Aurora, gold/rainbow/star sparkle (GemShop.cs). Gem shop post, what-is, page.
- 16 languages with the listed names (16 I18n files incl. zh, zh-TW, id, pl, vi). what-is html and faq, page.
- Island names Sunset Meadow (isle.0) and Sakura Gardens (isle.8); Remove Ads, optional gem packs, support chat in Settings.
- Offline hours/cap: posts quote no number on purpose (source: 8 h base, 12 h, 24 h with shop levels; not added, style kept).

## Changed
- posts-src/crystal-garden/what-is-crystal-garden-idle-merge.json, description: 183 chars (over the 120-165 limit). Old: "...18 floating islands, gems that grow into crystals, offline income, goals and 16 languages..." New: "...18 floating islands, 108 gems, offline income and 16 languages..." (now under 165). Source: Balance.cs.

## Unverifiable numbers removed
- None.

## Notes
- All json titles are 45-70 chars; no em or en dashes in any file.
- Not touched: crystal-garden.html (all claims match source), sw.js, icon pack files. Builder not run, nothing committed.

# Stardust Quarry numbers update (game 0.6.5)

Verified against apps/stardust-quarry/assets/data/*.ron and assets/i18n (16 files: de en es fr id it ja ko nl pl pt ru tr vi zh zh-TW).

## posts-src/stardust-quarry/stardust-quarry-idle-miner-launch.html
- Old: "7 recipes, from 30 second coolant to 20 minute fusion cores". New: every planet has its own forge, 50 per galaxy and 100 in all, smelting ore into alloys and crafting items. Source: assets/data/materials.ron (100 forge rows, projects kindle/smelt/deep_smelt/star_smelt/craft0..3), forge-materials-0.3.0.md.
- Old: "Finish 30 Projects". New: "Finish 30 Masterworks in each galaxy". Source: assets/data/masterworks.ron (count: 30, 60 rows over both planet sets).
- Old: "100 cartoon planets in two galaxies" (bold lead). New: "100 cartoon planets, 50 in each galaxy". Source: planets.ron (100), src/data/planets.rs (catalog_id: two sets of 50 alternate), prestige.ron (8 themes then Echo galaxies).
- Forge figure alt and caption no longer mention "recipes", "coolant" or "fusion cores".

## posts-src/stardust-quarry/stardust-quarry-idle-miner-launch.json
- card: "100 cartoon planets in two galaxies" -> "100 cartoon planets, 50 per galaxy".

## posts-src/stardust-quarry/stardust-quarry-galaxy-jump-stardust-star-tree.html
- Old: "galaxy after galaxy you meet new ones". New: two sets of 50 alternate from galaxy to galaxy, each galaxy with its own theme. Source: src/data/planets.rs galaxy_set, prestige.ron.

## stardust-quarry.html
- Feature title "100 cartoon planets in two galaxies" -> "100 cartoon planets, 50 in each galaxy".
- Old: "7 alloy recipes, ... 30 permanent Projects". New: "A forge on every planet, ... 30 permanent Masterworks per galaxy".

## Verified and unchanged
Boss raid (planet 24, 30 min, 10 s lead, 40 percent cap, 25/50/75 shots, 60/90/120 s, rewards 4/9/16 shards and 5/12.5/22.5 min), events (comets 120 to 240 s, 100 s pay, 26 s life, swift/rich 1 in 9, 1 in 36 for 2 shards; supernova planet 8, 600 s first, 30 to 50 min, 40 s, 600 s pay; shower 15 min, 10 to 20 meteors, 6 to 12 s, 1/1.5/3/2/5x; swarm planet 16, 20 min, 10 to 20), crew (40 members 14/11/8/5/2, odds, pity 30/100/400, 100 and 900 shards, free every 4 h, ranks to 10, bases, 15 deck slots plus 4 tree), star tree (72 of 90 stars, 6 branches, 12 tiers, choices 3/6/9, keystones tier 11, cost x1.5), jump (16 planets, x5/x3/x2, ad x1.5), offline (40 percent, 95 cap, 2 h base, +0.5 h per Vault level, 12 h max, Time Pocket 2 h), 26 achievement lines x 4 tiers, 7 day calendar, festival 10 rewards, 16 languages.

## Unverifiable numbers removed
None.

## Not in scope, noticed
apps/stardust-quarry/store/listing/en/full.txt still says "7 recipes", "30 Projects" and "12 languages" (game has 16 languages); update it with the next listing push.

# Numbers update: prism-bastion

Checked against apps/prism-bastion (assets/data/*.ron, i18n, docs). Data wins over docs.

## Changed

- posts-src/prism-bastion/prism-bastion-idle-vault-energy-ads.html
  - Old: optional purchases are "Remove Ads, a Starter Pack and packs of prisms".
  - New: "Remove Ads, a Starter Pack, a permanent Double Speed option and packs of prisms".
  - Source: assets/data/products.ron (prism_speed_x2), assets/i18n/en.ron (product.prism_speed_x2).
  - Added (Winter Gift was missing): ad rewards are instant and free until 28 December 2026, same amounts and daily caps.
  - Source: CLAUDE.md, docs/ECONOMY.md section 4, src/platform/mod.rs (WINTER_GIFT_UNTIL 2026-12-28).

## Verified, no change needed

- 27 weapons (5 owned from start, 22 unlocks at stages 2 to 68), 6 weapons and 4 passives per run, weapon level 10: weapons.ron, progression.ron, economy.ron.
- 18 chips, 6 slots, rank x1.8, 70 percent lowest-rank drops, slot cap 25, +20 percent, first level 500, 3 chips per win (+1 Elite, +1 boss), free chest 4 h, prism chest 100, crit boost cap 20, shard costs 6 to 100, 6 passives: chips.ron, loot.ron, economy.ron, passives.ron.
- 300 stages, waves 5 / 6 (stage 11) / 7 (stage 61), 20 s waves, 3 s gap, 5 formations, 9 enemy kinds, element variants at 11/16/21/26, Elite 2.2x hp, 1.5x damage, 2x reward, 5 energy Normal and 8 Elite, bosses every 5 stages with the four named bosses, stage 300 Eclipse Prism: stages.ron, waves.ron, enemies.ron, bosses.ron, en.ron.
- Energy cap 30, 30 per hour, 8 h vault, 60 coins per hour base, +10 percent per stage, auto-run 80/70/50 percent and 10 runs, 3 ad kinds, 15 energy, 3 per day, 50 prism refill, 30 start prisms: economy.ron, ads.ron, ECONOMY.md.
- 16 languages: assets/i18n has 16 catalogs (en, nl, es, fr, de, pt, ja, ko, zh, zh-TW, ru, it, tr, id, pl, vi); the language list in the launch post matches.

## Prices

No post or page states a price (posts say the store shows the current one), so there was no price conflict to fix. Page offers price 0 (free to play) is correct.

## Unverifiable or left alone

- Launch post "out now on Google Play" and the page's Play link: store status not checkable from the repo.
- prism_auto_select: still in products.ron and shop.rs, but store/console/products.md says it was removed in feedback batch 4. Not mentioned in any post; left out on purpose.
- products.ron has 10 entries (6 prism packs); posts only say "packs of prisms", so no count claim exists.

