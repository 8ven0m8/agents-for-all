#!/usr/bin/env bash
# Copy the agent definitions into Codex. Skills come from the plugin marketplace (see README).
set -euo pipefail
cd "$(dirname "$0")"
DEST="${CODEX_HOME:-$HOME/.codex}/agents"
mkdir -p "$DEST"
n=0
for f in agents/*.toml; do
  name=$(basename "$f")
  if [ "${1:-}" != "--only" ] || printf '%s\n' "${@:2}" | grep -qx "${name%.toml}"; then cp "$f" "$DEST/$name"; n=$((n+1)); fi
done
echo "copied $n agents to $DEST"
