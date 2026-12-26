#!/usr/bin/env python3
"""What the icon packs ship since the December 2026 big update, applied to pack text.

The update: 3,300+ icons in every pack, 3 wallpapers and 3 live wallpapers (the 12 classic and the premium ones are
gone, nothing more is announced) and redrawn icons for popular apps in every pack, so "no brand logos" style claims
became "not official logos". Store texts and older sources still say otherwise, so the builders pass pack text through
current_claims().

Run: python3 -I tools/pack_claims.py    applies it to every icon pack file in place (idempotent).
Only icon pack text goes through here: numbers of games and books must not be touched. No em dashes.
"""
import glob
import os
import re

COUNT = re.compile(r"(?<![\d,.])(?:2,900|3,100|3,184|3,200|3,219|3,250)(?!,?\d)")

# whole phrases, replaced before the patterns below
PHRASES = [
    # wallpapers
    ("Classic, premium and live wallpapers are in the app: 12 classic ones, premium ones and live ones", "Still and live wallpapers are in the app: 3 still ones and 3 live ones"),
    ("Alongside the 12 classic wallpapers, the Wallpapers tab has premium wallpapers and live ones that move", "Alongside the 3 wallpapers, the Wallpapers tab has 3 live ones that move"),
    ("The Wallpapers tab sorts the matching wallpapers into Classic, Premium and Live", "The Wallpapers tab has the matching wallpapers and live wallpapers"),
    ("The pack ships classic and premium wallpapers made to go with the cups", "The pack ships wallpapers and live wallpapers made to go with the cups"),
    ("The Tiny Robots wallpapers, classic and live.", "The Tiny Robots wallpapers, still and live."),
    ("The app also has a wallpaper page with 12 matching wallpapers made for the pack, and three wallpapers are shown below. There are also 3 premium wallpapers and 3 live wallpapers.",
     "The app also has a wallpaper page with 3 matching wallpapers and 3 live wallpapers made for the pack, and three of them are shown below."),
    ("There are also 3 premium wallpapers and 3 live wallpapers.", "There are also 3 live wallpapers."),
    (", along with 12 classic ones,", ","),
    ("3 premium wallpapers, 3 live wallpapers and 12 classic ones", "3 wallpapers and 3 live wallpapers"),
    ("The plan is for the pack to include wallpapers made to match", "The pack includes wallpapers made to match"),
    (", which is why the listing says that more are coming", ""),
    (", and keep an eye out for more wallpapers, which are coming soon", ""),
    (" The listing itself says more wallpapers are coming soon, so judge the current set as a beginning.", ""),
    (" A live wallpaper for Bubble Tea Buddies is not available yet, so for now the pack is a still, sweet affair.", ""),
    (" A live wallpaper for this pack is not available yet, so the island stays gently still for now.", ""),
    (" A live wallpaper for Pups and Treats is not available yet.", ""),
    (" The listing says more are on their way.", ""),
    (" I have said that more are coming, but I will not give a date.", ""),
    ("Wallpapers are a work in progress.", "Wallpaper choice is small."),
    ("Wallpapers and live wallpapers are included and you can set them from the app, yet the listing says more are on the way. If you buy mainly for wallpapers, wait and watch for updates.",
     "The pack has 3 wallpapers and 3 live wallpapers, and you can set them from the app. If you buy mainly for wallpapers, that may not be enough."),
    ("3,300+ generic icons", "3,300+ icons"),
    ("3,200+ generic icons", "3,300+ icons"),
    # planned wording on packs that are on Google Play
    ("Yes. The plan is a paid app at 1.99 euro", "Yes. It is a paid app at 1.99 euro"),
    ("The plan is a paid app at 1.99 euro", "It is a paid app at 1.99 euro"),
    # popular apps are redrawn in every pack: say "not official logos", never "no logos"
    ("nothing in the set copies a company logo or a famous character", "nothing in the set is an official logo or a famous character"),
    ("All drawings are original generic glyphs by Mortek.", "All drawings are by Mortek; popular apps get redrawn icons that are not official logos."),
    ("Every icon in the pack is an original generic glyph, built by hand from simple shapes.", "Every icon in the pack is our own drawing, built by hand from simple shapes."),
    ("Since every symbol is an original generic glyph and not a logo", "Since most symbols are plain drawings of an object and not a logo"),
    ("All drawings are ours, assembled from simple shapes, with no logos or mascots.", "All drawings are ours, assembled from simple shapes, with no official logos or mascots."),
    ("free of company logos and famous characters", "with no official logos or famous characters"),
    ("with no trademarks or famous characters.", "with no official logos or famous characters."),
    ("Company logos and famous characters stay out entirely", "Official logos and famous characters stay out entirely"),
    ("Company logos and well known characters are left out", "Official logos and well known characters are left out"),
    ("Brand logos and famous characters stay out", "Official logos and famous characters stay out"),
    ("Brand marks and well known cartoon figures stay out", "Official brand marks and well known cartoon figures stay out"),
    ("Trademarks and famous characters are left out", "Official logos and famous characters are left out"),
    ("Logos and famous characters are absent", "Official logos and famous characters are absent"),
    ("There are no brand logos and no famous characters", "There are no official logos and no famous characters"),
    ("There are no logos and no famous characters", "There are no official logos and no famous characters"),
    ("There are no logos or famous characters", "There are no official logos or famous characters"),
    ("There are no corporate logos", "There are no official logos"),
    ("You will find no corporate logos", "You will find no official logos"),
    ("with no corporate logos", "with no official logos"),
    ("There are no trademarks or famous characters", "There are no official logos or famous characters"),
    ("You will find no trademarks or famous characters", "You will find no official logos or famous characters"),
    ("No trademarks or famous characters are used", "No official logos or famous characters are used"),
    ("No trademark or famous character is inside", "No official logo or famous character is inside"),
    ("No trademark and no famous character is inside", "No official logo and no famous character is inside"),
    ("No logos, no mascots and no copied artwork.", "No official logos, no mascots and no copied artwork."),
    ("carries no brand logo and no famous character", "is not an official logo or a famous character"),
    ("none of them copies a brand logo or a famous character", "none of them is an official logo or a famous character"),
    ("so you will not meet company emblems or cartoon celebrities anywhere", "so you will not meet official emblems or cartoon celebrities anywhere"),
    ("You will not meet a company emblem or a cartoon celebrity anywhere in the set", "You will not meet an official company emblem or a cartoon celebrity anywhere in the set"),
    ("so you will not find company emblems or cartoon characters in the pack", "so you will not find official emblems or cartoon characters in the pack"),
    ("Apps that need a symbol get a generic glyph that fits their category.", "Other apps get a glyph that fits their category."),
    ("They are generic glyphs chosen to match an app's category", "Most are glyphs chosen to match an app's category"),
    ("The symbols are generic drawings chosen for what an app does", "Most symbols are drawings chosen for what an app does"),
    ("These are generic symbols drawn for this pack, not copies of anyone's logo.", "These are symbols drawn for this pack, not official logos."),
    ("The pack uses its own generic symbols and is not affiliated with any app maker.", "The pack uses its own drawings and is not affiliated with any app maker."),
    ("They are original symbols that fit what an app does, with no brand logos.", "They are our own drawings, not official logos; most are symbols that fit what an app does."),
    ("The pack deliberately holds no brand logos.", "The pack deliberately holds no official logos."),
    ("which is also why there are no brand logos: each app gets a generic symbol that fits what it does", "which is also why there are no official logos: most apps get a symbol that fits what they do"),
    ("Why there are no logos", "Why there are no official logos"),
    ("Hand drawn, with no logos", "Hand drawn, with no official logos"),
    ("Finding Apps Without Logos:", "Finding Apps Without Official Logos:"),
    ("No logos, no problem:", "No official logos, no problem:"),
    ("Built by hand, logo free", "Built by hand, no official logos"),
    ("Hand made, no brand marks", "Hand made, no official logos"),
    ("Drawn by hand, no brand marks", "Drawn by hand, no official logos"),
    ('"a": "No. Every symbol is drawn by hand from simple shapes.', '"a": "No official logos. Every symbol is drawn by hand from simple shapes.'),
]

W = r"(?: wallpapers| ones)?"
# (pattern, replacement), in order
PATTERNS = [
    (r"12 matching classic wallpapers, plus 3 premium wallpapers and 3 live wallpapers", "3 matching wallpapers and 3 live wallpapers"),
    (r"\b12 classic ones, 3 premium(?: ones)? and 3 live", "3 still ones and 3 live"),
    (rf"\b12 classic wallpapers, 3 premium{W} and 3 live wallpapers", "3 wallpapers and 3 live wallpapers"),
    (r"\b12 classic, 3 premium and 3 live", "3 still and 3 live"),
    (r"\b12 classic ones, premium ones and live ones", "3 still ones and 3 live ones"),
    (r"\b12 classic wallpapers, plus (?:premium(?: wallpapers)? and )?live wallpapers", "3 wallpapers, plus 3 live wallpapers"),
    (r"\b12 classic wallpapers, along with premium wallpapers and live wallpapers", "3 wallpapers, along with 3 live wallpapers"),
    (r"\b12 classic wallpapers, premium wallpapers and live wallpapers", "3 wallpapers and 3 live wallpapers"),
    (r"\b12 classic wallpapers and premium wallpapers", "3 wallpapers and 3 live wallpapers"),
    (r"\b12 classic wallpapers, live wallpapers", "3 wallpapers, 3 live wallpapers"),
    (r"\b12 classic wallpapers made to go with the icons, and live wallpapers too", "3 wallpapers made to go with the icons, and 3 live wallpapers too"),
    (r"\b12 classic wallpapers", "3 wallpapers"),
    (r"\b[Cc]lassic wallpapers, premium wallpapers and live wallpapers", "wallpapers and live wallpapers"),
    (r"\bclassic and premium wallpapers", "wallpapers and live wallpapers"),
    (r"\bmatching premium and live wallpapers", "matching wallpapers and live wallpapers"),
    (r"\bpremium wallpapers and live wallpapers", "live wallpapers"),
    (r"\b12 matching ones\b", "3 matching ones"),
    (r"\b12 that come with\b", "3 that come with"),
    (r"\b12 ((?:matching |hushed pastel |hushed |pearly |included )?)wallpapers", r"3 \1wallpapers"),
    (r"\bTwelve wallpapers", "Three wallpapers"),
    # nothing more is announced: drop the clause, then whole sentences
    (r",? (?:and|with) (?:the listing says )?more(?: wallpapers)?(?: are)?(?: (?:marked|announced) as)? (?:coming soon|coming|planned)(?=[.\"<])", ""),
    (r"(?:(?<=[.!?]) |(?<=>)|(?<=\"))(?:More wallpapers are|Additional wallpapers are|More are (?:marked as )?(?=coming|planned)|"
     r"The listing (?:also |itself )?(?:says|mentions|notes|adds)(?: that)? more(?: wallpapers)? are)[^.<>\"]*(?:coming|planned)[^.<>\"]*\.", ""),
]
PATTERNS = [(re.compile(p), r) for p, r in PATTERNS]


def current_claims(text):
    for old, new in PHRASES:
        text = text.replace(old, new)
    for pat, new in PATTERNS:
        text = pat.sub(new, text)
    text = re.sub(r"[ \t]*<p>\s*</p>\n?", "", text)
    return COUNT.sub("3,300", text)


def pack_files(root):
    """Every file with icon pack text: pages, style pages, hub, home, post sources, posts, cards and the feed."""
    pats = ["*-icon-pack.html", "*-icon-packs.html", "icon-packs.html", "index.html", "about.html", "blog.html",
            "blog-icon-packs*.html", "feed.xml", "posts-src/blog_cards.html", "blog/*.html", "posts-src/icon-packs/*.json",
            "posts-src/icon-packs-extra/**/*", "posts-src/icon-pack-stories/**/*"]
    files = {f for p in pats for f in glob.glob(os.path.join(root, p), recursive=True) if os.path.isfile(f)}
    other = ("crypto-mining", "shadowrealm", "wealth-without", "dopamine-detox", "whole", "stoic", "discipline",
             "read-people", "stop-overthinking", "void-swarm", "capy-kingdom", "stardust", "tiny-legion",
             "tower-defense", "prism-bastion", "crystal-garden")
    return sorted(f for f in files if not os.path.basename(f).startswith(other))


if __name__ == "__main__":
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    n = 0
    for f in pack_files(root):
        with open(f, encoding="utf-8") as h:
            old = h.read()
        new = current_claims(old)
        if new != old:
            with open(f, "w", encoding="utf-8") as h:
                h.write(new)
            n += 1
    print(n, "files changed")
