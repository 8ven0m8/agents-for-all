#!/usr/bin/env bash
# Install every agent in this folder into Hermes:  ./install-all.sh [--force] [agent ...]
set -euo pipefail
cd "$(dirname "$0")"
FORCE=""; NAMES=()
for a in "$@"; do [ "$a" = --force ] && FORCE="--force" || NAMES+=("$a"); done
[ ${#NAMES[@]} -eq 0 ] && for d in */; do NAMES+=("${d%/}"); done
ok=0; fail=0
for n in "${NAMES[@]}"; do
  if hermes profile install "./$n" -y $FORCE >/dev/null 2>&1; then echo "installed: $n"; ok=$((ok+1))
  else echo "FAILED: $n (run: hermes profile install ./$n)"; fail=$((fail+1)); fi
done
echo "installed $ok, failed $fail"
echo "Optional, lets the orchestrator assign Kanban work to these agents:"
echo "  hermes config set kanban.dispatch_profiles $(ls -d */ | tr -d / | grep -vE 'chair|optimistic|skeptic|realistic|ethicist' | paste -sd, -)"
