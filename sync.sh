#!/bin/sh
# Copy the coordinator workflow (agents, skills, manual) from ~/.claude into this repo.
# Then: git add -A && git commit -m "sync" && git push
set -e
cd "$(dirname "$0")"
C="$HOME/.claude"
rm -rf agents skills
mkdir -p agents skills
cp "$C"/agents/executor.md "$C"/agents/scout.md agents/
for s in handover orchestrate pickup; do cp -R "$C/skills/$s" skills/; done
cp "$C/WORKFLOW.md" README.md
echo "synced: $(find agents skills -type f | wc -l | tr -d ' ') files + README.md"
