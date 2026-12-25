#!/usr/bin/env python3
"""Writes the album list of music.html, between the albums:begin and albums:end markers.

Run: python3 -I tools/build_music_albums.py   (add --covers to fetch every cover again)
The card banner is the real cover, whole, on a blurred copy of itself: apps/albums/<slug>.webp and <slug>-bg.webp. A missing
one is made from the 1000 px cover that the public Deezer API gives for the Deezer link below (needs Pillow and network).

Every URL was read from the service itself or from album.link on 2026-12-25 and matched on artist, album title and track
count. Never type or guess one: an album without a verified link on a service simply has no button for it.
No em dashes."""
import html
import io
import json
import os
import re
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blog_archives import rd, save  # noqa: E402

# name, release date, tracks, links (newest first)
ALBUMS = [
    ("Concrete Kingdom", "2026-11-05", 30, {"Spotify": "https://open.spotify.com/album/0MLmufe5SjWdStPrAAuosI", "Apple Music": "https://music.apple.com/nl/album/concrete-kingdom/6831130860", "YouTube Music": "https://music.youtube.com/playlist?list=OLAK5uy_nZPMQqh8J9v2f4GCQhOuqu_tgf9__aU58", "Amazon Music": "https://music.amazon.com/albums/B0HQJNS25N", "Deezer": "https://www.deezer.com/album/1139365861"}),
    ("Sol Y Luna", "2026-09-04", 30, {"Spotify": "https://open.spotify.com/album/42iZGx6fdXqy9n61XdGq1g", "Apple Music": "https://music.apple.com/nl/album/sol-y-luna/6808645167", "YouTube Music": "https://music.youtube.com/playlist?list=OLAK5uy_l6MPCui1X_SW61T89a9oqthdua8BQhp3o", "Amazon Music": "https://music.amazon.com/albums/B0HHSK3VL7", "Deezer": "https://www.deezer.com/album/1070896782"}),
    ("Celtic Dreams Music", "2026-08-03", 30, {"Spotify": "https://open.spotify.com/album/5rBTFtjv4gVSyoSZDKH2gc", "Apple Music": "https://music.apple.com/nl/album/celtic-dreams-music/6797718953", "Amazon Music": "https://music.amazon.com/albums/B0HCRK1RH4", "Deezer": "https://www.deezer.com/album/1045498482"}),
    ("Endless Summer Music", "2026-06-23", 30, {"Spotify": "https://open.spotify.com/album/6OVgS7qcMaVheqSFDhOu6Z", "Apple Music": "https://music.apple.com/nl/album/endless-summer-music/6784123146", "YouTube Music": "https://music.youtube.com/playlist?list=OLAK5uy_mAKkeZyppI5iuUUTZLDTvC33OYCWiDPIw", "Amazon Music": "https://music.amazon.com/albums/B0H6GVFK1H", "Deezer": "https://www.deezer.com/album/1012667731"}),
    ("Epic Dark Fantasy Music", "2026-06-17", 30, {"Spotify": "https://open.spotify.com/album/0e0iNftCAokY1zckYIQpg2", "Apple Music": "https://music.apple.com/nl/album/epic-dark-fantasy-music/6781901908", "YouTube Music": "https://music.youtube.com/playlist?list=OLAK5uy_ncTxAk7-RwU11qRcS7qplRwcvN5CdXNGU", "Amazon Music": "https://music.amazon.com/albums/B0H5QZPHTD", "Deezer": "https://www.deezer.com/album/1007848531"}),
    ("Epic Viking Warrior Music", "2026-05-29", 30, {"Spotify": "https://open.spotify.com/album/699ni65zU8Q152DLyCWyFa", "Apple Music": "https://music.apple.com/nl/album/epic-viking-warrior-music/6774738328", "YouTube Music": "https://music.youtube.com/playlist?list=OLAK5uy_lIRbmNFIrutCZMYWPuFVHv2gkhE8_Ma5M", "Amazon Music": "https://music.amazon.com/albums/B0H3C7Z665", "Deezer": "https://www.deezer.com/album/994088161"}),
    ("Epic Gaming Music", "2026-05-27", 30, {"Spotify": "https://open.spotify.com/album/4GC52vaIMHWmV0Hr1ZOLPC", "Apple Music": "https://music.apple.com/nl/album/epic-gaming-music/6773983464", "YouTube Music": "https://music.youtube.com/playlist?list=OLAK5uy_mjuTG_GzSsw6klLlAeFRrMxLRQlPFkE-o", "Amazon Music": "https://music.amazon.com/albums/B0H34882JX", "Deezer": "https://www.deezer.com/album/992417251"}),
    ("Epic Anime Gaming Music", "2026-04-19", 30, {"Spotify": "https://open.spotify.com/album/3kq7WZALjuj0G57OU9GuwX", "Apple Music": "https://music.apple.com/nl/album/epic-anime-gaming-music/1895108949", "YouTube Music": "https://music.youtube.com/playlist?list=OLAK5uy_l4AHNOy9Ez5nAZ1epxGPag4itzd0womM4", "Amazon Music": "https://music.amazon.com/albums/B0GXRX8M12", "Deezer": "https://www.deezer.com/album/964823011"}),
    ("Chill Anime Gaming Music", "2026-04-18", 10, {"Spotify": "https://open.spotify.com/album/4vihHtDvX0X1gMfqUk02SQ", "Apple Music": "https://music.apple.com/nl/album/chill-anime-gaming-music/1894574657", "YouTube Music": "https://music.youtube.com/playlist?list=OLAK5uy_l3NoIUFOnOvtqx3DHw2nSDH0dANv_G-cI", "Amazon Music": "https://music.amazon.com/albums/B0GXR5ZF43", "Deezer": "https://www.deezer.com/album/964670751", "Tidal": "https://listen.tidal.com/album/517221432"}),
    ("Lo-Fi Chill Collection", "2026-04-18", 10, {"Spotify": "https://open.spotify.com/album/65YbxzCtlyb2Y3DMW3oOIK", "Apple Music": "https://music.apple.com/nl/album/lo-fi-chill-collection/1895033818", "YouTube Music": "https://music.youtube.com/playlist?list=OLAK5uy_kA-cUxjvE454T6OpD9Al_oSeQ0drZRLl8", "Amazon Music": "https://music.amazon.com/albums/B0GXWBP9M2", "Deezer": "https://www.deezer.com/album/965417871", "Tidal": "https://listen.tidal.com/album/517539770"}),
]


COVERS = "apps/albums"
COVER, BG = 480, (480, 256)  # the cover is shown at about 200 px, the backdrop is blurred so it can stay small


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def fetch(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=30) as r:
        return r.read()


def make_cover(name, links, force):
    """The two pictures of an album, from the cover on Deezer. Stops when the album there has another title."""
    cover, bg = f"{COVERS}/{slug(name)}.webp", f"{COVERS}/{slug(name)}-bg.webp"
    if os.path.exists(cover) and os.path.exists(bg) and not force:
        return 0
    from PIL import Image, ImageEnhance, ImageFilter
    album = json.loads(fetch("https://api.deezer.com/album/" + links["Deezer"].rsplit("/", 1)[1]))
    if album.get("title") != name:
        sys.exit(f"{name}: Deezer answers {album.get('title')!r}, no cover made")
    im = Image.open(io.BytesIO(fetch(album["cover_xl"]))).convert("RGB")
    os.makedirs(COVERS, exist_ok=True)
    im.resize((COVER, COVER), Image.LANCZOS).save(cover, quality=82, method=6)
    h = round(im.width * BG[1] / BG[0])
    top = (im.height - h) // 2
    back = im.crop((0, top, im.width, top + h)).resize(BG, Image.LANCZOS).filter(ImageFilter.GaussianBlur(16))
    ImageEnhance.Brightness(ImageEnhance.Color(back).enhance(1.25)).enhance(0.5).save(bg, quality=70, method=6)
    return 1


def item(name, date, tracks, links):
    pic = f"{COVERS}/{slug(name)}"
    buttons = "\n".join(f'          <a href="{url}" target="_blank" rel="noopener" aria-label="{html.escape(name)} on {s}">{s}</a>'
                        for s, url in links.items())
    return (f'      <li class="album">\n        <div class="album-banner">\n'
            f'          <img class="album-bg" src="{pic}-bg.webp" alt="" width="{BG[0]}" height="{BG[1]}" loading="lazy" decoding="async">\n'
            f'          <img class="album-cover" src="{pic}.webp" alt="{html.escape(name)} album cover" width="{COVER}" height="{COVER}" loading="lazy" decoding="async">\n'
            f'          <div class="album-title">\n            <h3>{html.escape(name)}</h3>\n'
            f'            <p class="album-meta">{tracks} tracks &middot; {date[:4]}</p>\n          </div>\n        </div>\n'
            f'        <div class="album-links">\n{buttons}\n        </div>\n      </li>\n')


def main():
    made = sum(make_cover(name, links, "--covers" in sys.argv) for name, _, _, links in ALBUMS)
    block = ('<!-- albums:begin -->\n  <section class="albums" aria-labelledby="albums-title">\n'
             f'    <h2 id="albums-title">Albums</h2>\n    <p>All {len(ALBUMS)} albums, on the streaming service you use.</p>\n'
             '    <ul class="album-list">\n' + "".join(item(*a) for a in ALBUMS) + '    </ul>\n  </section>\n  <!-- albums:end -->')
    page = re.sub(r"<!-- albums:begin -->.*?<!-- albums:end -->", lambda m: block, rd("music.html"), flags=re.S)
    print(f"albums: {save('music.html', page)} files written, {made} covers made")


if __name__ == "__main__":
    main()
