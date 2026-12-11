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

echo "[deploy] pushing main"
git push origin main

echo "[deploy] updating server"
ssh atle 'cd /opt/agentic && test -z "$(git status --porcelain --untracked-files=no)" || { echo "[deploy] server checkout has local changes; aborting" >&2; git status --short; exit 1; } && ./update.sh && systemctl is-active agentic'

echo "[deploy] done: https://atle.dev"
