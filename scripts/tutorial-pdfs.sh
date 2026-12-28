#!/usr/bin/env bash
# A PDF beside every tutorial page in src/web/static/agentswarm/, printed by headless Chrome so the maths
# (KaTeX, loaded by the page) is rendered. Only pages newer than their PDF are printed again.
set -euo pipefail
cd "$(dirname "$0")/../src/web/static/agentswarm"
chrome="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
# on screen a wide table scrolls sideways; on paper its last columns were cut off, so it is fitted to the page
print='<style>@media print{table{display:table;width:100%;font-size:.7rem;overflow:visible}th,td{padding:.25rem .3rem;overflow-wrap:break-word}thead{display:table-header-group}tr{break-inside:avoid}}</style>'
copy=".print-copy.html"  # beside the page, so its links and styles still resolve
trap 'rm -f "$copy"' EXIT
for page in *.html; do
  pdf="${page%.html}.pdf"
  # not "PDF newer than page": written in the same second, as add-tutorial.py does, neither is newer
  if [ -f "$pdf" ] && ! [ "$page" -nt "$pdf" ]; then continue; fi
  { cat "$page"; echo "$print"; } > "$copy"
  "$chrome" --headless=new --disable-gpu --no-pdf-header-footer --virtual-time-budget=15000 \
    --print-to-pdf="$PWD/$pdf" "file://$PWD/$copy" 2>/dev/null
  echo "[pdf] $pdf"
done
