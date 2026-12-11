#!/usr/bin/env bash
# Deploy atle.dev: push main to GitHub, then pull + restart on the Lightsail server.
# Requires the "atle" host entry in ~/.ssh/config (see DEPLOY.md).
set -euo pipefail

cd "$(dirname "$0")/.."

branch=$(git branch --show-current)
if [ "$branch" != "main" ]; then
  echo "[deploy] on branch '$branch', not main; merge into main first" >&2
  exit 1
fi

# The homepage links to AgentSwarm on GitHub: say so if it has commits that aren't there yet. Only reads it;
# pushing AgentSwarm stays a separate step (`git push` in that repo).
agentswarm="${AGENTSWARM_DIR:-$HOME/Projects/AgentSwarm}"
if [ -d "$agentswarm/.git" ]; then
  unpushed=$(git -C "$agentswarm" rev-list --count '@{upstream}..HEAD' 2>/dev/null || echo "?")
  if [ "$unpushed" != "0" ]; then
    echo "[deploy] note: AgentSwarm has $unpushed commit(s) not on GitHub; the homepage's links show the older code"
    echo "[deploy]       to push them: git -C $agentswarm push"
  fi
fi

# The resume PDF is printed from content/resume.md: print it again if the resume changed, and stop until the
# new PDF is committed, so the download never shows an older resume than the page.
scripts/resume-pdf.sh
if [ -n "$(git status --porcelain src/web/static/andreas-atle-resume.pdf)" ]; then
  echo "[deploy] the resume PDF was printed again from resume.md: commit it, then deploy" >&2
  exit 1
fi

# Every AgentSwarm page has its PDF beside it (printed here when missing or older than the page), and every
# swarm document in tutorials.json its Markdown (from the run's document.md, by scripts/tutorial-markdown.py):
# stop until both are committed.
scripts/tutorial-pdfs.sh
missing=$(python3 -c '
import json, pathlib
for item in json.load(open("src/web/tutorials.json")):
    page = pathlib.Path("src/web" + item["href"])
    if page.suffix == ".html" and not page.with_suffix(".md").is_file():
        print(page.name, end=" ")
')
if [ -n "$(git status --porcelain src/web/static/agentswarm)" ] || [ -n "$missing" ]; then
  [ -z "$missing" ] || echo "[deploy] no Markdown beside: $missing (scripts/tutorial-markdown.py)" >&2
  echo "[deploy] commit the AgentSwarm pages' PDFs and Markdown, then deploy" >&2
  exit 1
fi

echo "[deploy] pushing main"
git push origin main

echo "[deploy] updating server"
ssh atle 'cd /opt/agentic && test -z "$(git status --porcelain --untracked-files=no)" || { echo "[deploy] server checkout has local changes; aborting" >&2; git status --short; exit 1; } && ./update.sh && systemctl is-active agentic'

echo "[deploy] done: https://atle.dev"
