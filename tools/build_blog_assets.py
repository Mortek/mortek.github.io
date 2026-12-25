#!/usr/bin/env python3
"""Generate tools/blog_assets.json: the images a blog post may reference, per live game and live icon pack.
Paths are the exact src strings to use in a post body (relative to blog/). Run: python3 -I tools/build_blog_assets.py
No em dashes."""
import json, os, sys
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ip_common  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
GAMES = ["void-swarm", "capy-kingdom", "crypto-mining-tycoon", "tower-defense-kingdom", "crystal-garden", "stardust-quarry", "prism-bastion"]


def size(p):
    w, h = Image.open(p).size
    return f"{w}x{h}"


def current_shots(p):
    """Older packs: the current screenshots, plus the old Apply tab shot (it has no newer version)."""
    now = {k: ip_common.shot_now(p, k) for k in ip_common.NOW_ALT}
    out = {k: f"../{v[0]}" for k, v in now.items() if v}
    if out and os.path.exists(f"apps/icon-packs/{p}/shots/apply-540.webp"):
        out["apply"] = f"../apps/icon-packs/{p}/shots/apply-540.webp"
    return out


out = {"_note": "src values are relative to blog/. Game images: figure class article-inline (landscape) or article-inline--portrait. Pack shots are portrait, 480x853 or 540x960: use the size of the file.", "games": {}, "packs": {}}
for g in GAMES:
    d = f"blog/img/{g}"
    out["games"][g] = {f: {"src": f"img/{g}/{f}", "size": size(f"{d}/{f}")} for f in sorted(os.listdir(d)) if f.endswith(".webp")}
    # a banner is always added by the builder, do not repeat it in the body
    out["games"][g].pop("banner.webp", None)
import json as _j
story = _j.load(open("posts-src/icon-packs/posts.json", encoding="utf-8"))
for p in ip_common.live_pack_ids(ROOT):
    d = f"apps/icon-packs/{p}"
    shots = sorted(f for f in os.listdir(f"{d}/shots") if f.endswith("-540.webp"))
    out["packs"][p] = {
        "page": f"{p}-icon-pack.html",
        "shots": current_shots(p) or {f[:-9]: f"../{d}/shots/{f}" for f in shots},
        "wallpapers": [f"../{d}/wp/{f}" for f in sorted(os.listdir(f"{d}/wp")) if f.endswith(".webp")] if os.path.isdir(f"{d}/wp") else [],
        "note": "banner and icon are added by the builder, do not repeat them in the body",
    }
json.dump(out, open("tools/blog_assets.json", "w", encoding="utf-8"), indent=1)
print(len(out["games"]), "games,", len(out["packs"]), "packs")
