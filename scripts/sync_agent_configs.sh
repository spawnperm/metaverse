#!/usr/bin/env bash
# Синхронизация конфигураций агентов из metaverse/configs/ в их runtime directories.
# Usage: ./sync_agent_configs.sh [--dry-run] [--agent NAME]
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DRY_RUN=false
TARGET_AGENT=""

while [[ $# -gt 0 ]]; do
    case $1 in
        --dry-run) DRY_RUN=true; shift ;;
        --agent) TARGET_AGENT="$2"; shift 2 ;;
        *) shift ;;
    esac
done

echo "=== Agent Config Sync ==="
echo "Source: $ROOT/configs/"
$DRY_RUN && echo "(dry-run mode)" || true
echo

sync_config() {
    local src="$1" dest="$2" label="$3"
    if [ ! -f "$src" ]; then
        echo "⚠️  skip $label: source not found ($src)"
        return
    fi
    mkdir -p "$(dirname "$dest")"
    if $DRY_RUN; then
        echo "📋 would copy: $src → $dest ($label)"
    else
        cp "$src" "$dest"
        echo "✅ synced: $label"
    fi
}

# Map: config file → agent runtime destination
declare -A CONFIG_MAP=(
    ["opencode.json"]="${HOME}/.config/opencode/opencode.json|OpenCode"
    ["pi-models.json"]="${HOME}/.pi/agent/models.json|Pi models"
    ["pi-mcp.json"]="${HOME}/.pi/agent/mcp.json|Pi MCP"
    ["dsh-cordis-patch.yml"]="${HOME}/.dsh/profiles/headless/cordis.patch.yml|DSH patch"
    ["hermes-config.yaml"]="${HOME}/.hermes/config.yaml|Hermes config"
)

for cfg in "${!CONFIG_MAP[@]}"; do
    IFS='|' read -r dest label <<< "${CONFIG_MAP[$cfg]}"
    # Если указан конкретный агент — фильтруем
    if [ -n "$TARGET_AGENT" ]; then
        case "$TARGET_AGENT" in
            opencode) [[ "$cfg" == opencode* ]] || continue ;;
            pi) [[ "$cfg" == pi* ]] || continue ;;
            dsh) [[ "$cfg" == dsh* ]] || continue ;;
            hermes) [[ "$cfg" == hermes* ]] || continue ;;
            *) echo "❌ unknown agent: $TARGET_AGENT (use: opencode/pi/dsh/hermes)"; exit 1 ;;
        esac
    fi
    sync_config "$ROOT/configs/$cfg" "$dest" "$label"
done

echo
echo "=== Done ==="
$DRY_RUN && echo "(no changes made — dry-run)" || echo "Configs synchronized. Run wiki-health to verify."
