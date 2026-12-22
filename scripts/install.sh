#!/usr/bin/env bash
set -euo pipefail
ROOT="$(dirname "$(dirname "${BASH_SOURCE[0]}")")"
echo "=== metaverse setup ==="
SK="${HOME}/.agents/skills"; mkdir -p "$SK"
for d in "$ROOT"/skills/*/; do cp -r "$d" "$SK/" && echo "skill: $(basename $d)"; done
W="${HOME}/UnslothWiki"
[ ! -d "$W" ] && cp -r "$ROOT/wiki" "$W" && echo "wiki copied"
command -v python3 >/dev/null && python3 "$W/build_index.py" 2>/dev/null && echo "index built" || true
echo "Done. Set your API key first."
