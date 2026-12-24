#!/usr/bin/env python3
"""Writes /privacy_policy.html: the current Crypto Mining: Idle Clicker policy (that old URL is in use for this app) plus
links to the policy of every other game. The text comes from the Mortek/privacy repo (../privacy), so rerun this after a
change there: python3 -I tools/build_privacy_policy.py [path to the privacy repo]"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(ROOT), "privacy")
BASE = "https://mortek.github.io/privacy/"


def rd(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


policy = rd(f"{SRC}/crypto-mining-tycoon/index.html")
body = re.search(r"<body>\n?(.*?)</body>", policy, re.S).group(1).strip()
body, n = re.subn(r"This policy is also published at .*?</a>\.", f'The main copy of this policy is at <a href="{BASE}crypto-mining-tycoon/">mortek.github.io/privacy/crypto-mining-tycoon</a>.', body)
assert n == 1, "the last line of the policy changed, check the replacement above"
index = rd(f"{SRC}/index.html")
games = [(h, t) for h, t in re.findall(r'<li><a href="([^"]+)">(.*?)</a></li>', index) if not h.endswith("-icon-pack/") and h not in ("mortek-video-uploader/", "crypto-mining-tycoon/")]
assert len(games) >= 8
items = "\n".join(f'<li><a href="{BASE}{h}">{t}</a></li>' for h, t in games)
page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Privacy Policy | Crypto Mining: Idle Clicker | Mortek</title>
<meta name="description" content="Privacy policy for the Crypto Mining: Idle Clicker Android app by Mortek, with links to the privacy policy of every other Mortek game and icon pack.">
<link rel="canonical" href="https://mortek.github.io/privacy_policy.html">
<style>
body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; max-width: 720px; margin: 0 auto; padding: 24px; line-height: 1.6; color: #222; background: #fafafa; overflow-wrap: break-word; }}
h1 {{ font-size: 1.6em; }}
h2 {{ font-size: 1.2em; margin-top: 1.5em; }}
p, li {{ font-size: 0.95em; }}
.muted {{ color: #595959; font-size: 0.9em; }}
.others {{ border: 1px solid #ccc; border-radius: 8px; padding: 4px 18px; background: #fff; }}
</style>
<link rel="icon" href="favicon.svg" type="image/svg+xml">
</head>
<body>

<div class="others">
<p><strong>This page is the privacy policy of Crypto Mining: Idle Clicker.</strong> Every other app has its own policy:</p>
<ul>
{items}
<li><a href="{BASE}">All privacy policies, icon packs included</a></li>
</ul>
</div>

{body}

</body>
</html>
'''
assert "—" not in page
with open(os.path.join(ROOT, "privacy_policy.html"), "w", encoding="utf-8") as f:
    f.write(page)
print(f"privacy_policy.html written, {len(games)} other games linked")
