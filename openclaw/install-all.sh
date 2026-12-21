#!/usr/bin/env bash
# Add every agent template to your running OpenClaw gateway:  ./install-all.sh [agent ...]
set -euo pipefail
cd "$(dirname "$0")"
NAMES=("$@"); [ ${#NAMES[@]} -eq 0 ] && for d in */; do NAMES+=("${d%/}"); done
for n in "${NAMES[@]}"; do
  if openclaw templates add "./$n" >/dev/null; then echo "added: $n"; else echo "FAILED: $n (run: openclaw templates add ./$n)"; fi
done
