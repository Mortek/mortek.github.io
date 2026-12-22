#!/bin/bash
# Auto-generates sitemap.xml by scanning HTML files in the project.
# lastmod is the date of the last git commit that touched the file (today for a file with uncommitted changes).
# Skipped: redirects and noindex pages, google verification files, and icon pack pages that still say
# "Coming soon on Google Play".
# Run: bash generate-sitemap.sh

cd "$(dirname "$0")" || exit 1

DOMAIN="https://mortek.github.io"
TODAY=$(date +%Y-%m-%d)
OUT="sitemap.xml"

cat > "$OUT" << 'HEADER'
<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"
        xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">
HEADER

# Uncommitted or untracked files are dirty: they get today's date
DIRTY=$(git status --porcelain | cut -c4- | tr -d '"')

get_lastmod() {
  local f="$1" d
  # Blog posts: the content date (dateModified, else datePublished from the Article JSON-LD), so a bulk rebuild
  # that rewrites unchanged text does not bump lastmod.
  case "$f" in
    blog/*.html)
      d=$(grep -m1 -o '"dateModified": *"[0-9-]*"' "$f" | grep -o '[0-9]\{4\}-[0-9][0-9]-[0-9][0-9]')
      [ -z "$d" ] && d=$(grep -m1 -o '"datePublished": *"[0-9-]*"' "$f" | grep -o '[0-9]\{4\}-[0-9][0-9]-[0-9][0-9]')
      if [ -n "$d" ]; then echo "$d"; return; fi ;;
  esac
  if printf '%s\n' "$DIRTY" | grep -qxF "$f"; then echo "$TODAY"; return; fi
  d=$(git log -1 --format=%cs -- "$f" 2>/dev/null)
  echo "${d:-$TODAY}"
}

# True for pages that must stay out of the sitemap
skip_page() {
  local f="$1"
  grep -qi "noindex" "$f" && return 0
  case "$f" in
    *-icon-pack.html) grep -q "Coming soon on Google Play" "$f" && return 0 ;;
  esac
  return 1
}

# Priority map
get_priority() {
  case "$1" in
    index.html)          echo "1.0" ;;
    apps.html|books.html) echo "0.8" ;;
    about.html|blog.html) echo "0.7" ;;
    music.html|music_visualizer.html) echo "0.6" ;;
    blog/*.html)         echo "0.6" ;;
    privacy_policy.html) echo "0.3" ;;
    *)                   echo "0.5" ;;
  esac
}

# Root HTML files (excluding 404)
for f in *.html; do
  [ "$f" = "404.html" ] && continue
  case "$f" in google*.html) continue ;; esac
  skip_page "$f" && continue

  if [ "$f" = "index.html" ]; then
    url="$DOMAIN/"
  else
    url="$DOMAIN/$f"
  fi

  priority=$(get_priority "$f")

  echo "  <url>" >> "$OUT"
  echo "    <loc>$url</loc>" >> "$OUT"
  echo "    <lastmod>$(get_lastmod "$f")</lastmod>" >> "$OUT"
  echo "    <priority>$priority</priority>" >> "$OUT"

  # Add image tags for books page
  if [ "$f" = "books.html" ]; then
    for cover in books/book_covers/*.jpg; do
      name=$(basename "$cover" .jpg | tr '_' ' ')
      echo "    <image:image>" >> "$OUT"
      echo "      <image:loc>$DOMAIN/$cover</image:loc>" >> "$OUT"
      echo "      <image:title>$name by Maurice Moret</image:title>" >> "$OUT"
      echo "    </image:image>" >> "$OUT"
    done
  fi

  # Add profile image for about page
  if [ "$f" = "about.html" ]; then
    echo "    <image:image>" >> "$OUT"
    echo "      <image:loc>$DOMAIN/books/profielfoto.jpeg</image:loc>" >> "$OUT"
    echo "      <image:title>Maurice Moret</image:title>" >> "$OUT"
    echo "    </image:image>" >> "$OUT"
  fi

  echo "  </url>" >> "$OUT"
done

# Terms of Service pages (terms/index.html and terms/<game>/index.html): noindex since 2026-12-22 (near identical
# boilerplate), so skip_page leaves them out; the loop stays in case a page loses its noindex tag.
for f in terms/index.html terms/*/index.html; do
  skip_page "$f" && continue
  url="$DOMAIN/${f%index.html}"
  echo "  <url>" >> "$OUT"
  echo "    <loc>$url</loc>" >> "$OUT"
  echo "    <lastmod>$(get_lastmod "$f")</lastmod>" >> "$OUT"
  echo "    <priority>0.3</priority>" >> "$OUT"
  echo "  </url>" >> "$OUT"
done

# Blog posts
for f in blog/*.html; do
  skip_page "$f" && continue
  url="$DOMAIN/$f"
  priority=$(get_priority "$f")
  echo "  <url>" >> "$OUT"
  echo "    <loc>$url</loc>" >> "$OUT"
  echo "    <lastmod>$(get_lastmod "$f")</lastmod>" >> "$OUT"
  echo "    <priority>$priority</priority>" >> "$OUT"
  echo "  </url>" >> "$OUT"
done

echo "</urlset>" >> "$OUT"

echo "Generated $OUT with $(grep -c '<url>' "$OUT") URLs ($(date))"
