#!/usr/bin/env bash
# The resume as a PDF, from the same src/web/content/resume.md the /me page shows, printed by headless Chrome.
# Printed again only when resume.md is newer than the PDF; deploy.sh runs it so the two never drift apart.
set -euo pipefail
cd "$(dirname "$0")/.."
source=src/web/content/resume.md
pdf=src/web/static/andreas-atle-resume.pdf
if [ -f "$pdf" ] && [ "$pdf" -nt "$source" ]; then exit 0; fi
chrome="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cat > "$work/style.html" <<'CSS'
<style>
@page{size:Letter;margin:0.45in 0.6in}
body{font:9.8pt/1.28 -apple-system,"Helvetica Neue",Arial,sans-serif;color:#1d1d1b;max-width:none}
h1{font-size:20pt;margin:0 0 4pt}h2{font-size:12.5pt;margin:10pt 0 3pt;color:#2f6f5e}
h3{font-size:11pt;margin:10pt 0 2pt}p,li{margin:2pt 0}ul{padding-left:16pt;margin:3pt 0}
hr{border:0;border-top:1px solid #ccc;margin:6pt 0}a{color:#2f6f5e;text-decoration:none}
h2,h3{break-after:avoid}li{break-inside:avoid}
</style>
CSS
# a rule straight after a list item would join the item as a dash: give every rule a blank line before it
# and the page's "Resume - " before the name is left out of the PDF, which is the resume itself; the site's own
# links (/work/...) are made whole, since a PDF has no site to resolve them against
sed -e 's/^---$/\
---/' -e 's/^# Resume - /# /' -e 's|](/|](https://atle.dev/|g' "$source" > "$work/resume.md"
pandoc "$work/resume.md" -f markdown -t html5 --standalone --metadata title="Resume - Andreas Atle" \
  --include-in-header="$work/style.html" -V pagetitle="Resume - Andreas Atle" -o "$work/resume.html"
# pandoc's standalone title block would repeat the resume's own heading
sed -i '' '/<header id="title-block-header">/,/<\/header>/d' "$work/resume.html"
"$chrome" --headless=new --disable-gpu --no-pdf-header-footer --print-to-pdf="$PWD/$pdf" \
  "file://$work/resume.html" 2>/dev/null
echo "[pdf] $pdf"
