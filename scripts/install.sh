#!/usr/bin/env bash
# Установка экосистемы metaverse v0.2.0 (пакетная архитектура)
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

echo "=== metaverse v0.2.0 setup ==="

# 1. Пакет wiki-core (ядро + CLI)
PIP="${PIP:-pip3}"
$PIP install -e "$ROOT[dev]" 2>/dev/null || $PIP install --user -e "$ROOT[dev]"
echo "[ok] wiki-core package installed"

# 2. Навыки
SK="${HOME}/.agents/skills"; mkdir -p "$SK"
for d in "$ROOT"/skills/*/; do
    [ -d "$d" ] && cp -r "$d" "$SK/" && echo "[ok] skill: $(basename "$d")"
done

# 3. Wiki (если отсутствует)
WIKI="${HOME}/UnslothWiki"
if [ ! -d "$WIKI" ]; then
    cp -r "$ROOT/wiki" "$WIKI" && echo "[ok] wiki -> $WIKI"
else
    python3 "$ROOT/scripts/migrate_wiki.py" "$ROOT/wiki" "$WIKI" --dry-run | tail -1
fi

# 4. Индекс
python3 -m wiki_core.cli.index "$WIKI" 2>/dev/null && echo "[ok] index built" || echo "[warn] index skipped"

# 5. Конфиги агентов (не перезаписываем существующие)
declare -A MAP=(
    ["configs/opencode.json"]="${HOME}/.config/opencode/opencode.json"
    ["configs/pi-models.json"]="${HOME}/.pi/agent/models.json"
    ["configs/pi-mcp.json"]="${HOME}/.pi/agent/mcp.json"
    ["configs/dsh-cordis-patch.yml"]="${HOME}/.dsh/profiles/headless/cordis.patch.yml"
    ["configs/hermes-config.yaml"]="${HOME}/.hermes/config.yaml"
)
for src in "${!MAP[@]}"; do
    dest="${MAP[$src]}"; mkdir -p "$(dirname "$dest")"
    if [ ! -f "$dest" ]; then cp "$ROOT/$src" "$dest"; echo "[ok] config: $src"; else echo "[skip] exists: $dest"; fi
done

# 6. Cron
if command -v crontab >/dev/null 2>&1; then
    (crontab -l 2>/dev/null || true; \
     echo "0 8 * * * python3 -m wiki_core.cli.import_sessions --agent all >> ${WIKI}/.index/import.log 2>&1"; \
     echo "0 9 * * 1 python3 -m wiki_core.cli.retro ${WIKI}/solutions >> ${WIKI}/.index/retro.log 2>&1") \
    | awk '!seen[$0]++' | crontab -
    echo "[ok] cron updated"
fi


# 7. Shell completions (bash/zsh)
COMPL_DIR="${HOME}/.local/share/wiki-core/completions"
mkdir -p "$COMPL_DIR"
cp "$ROOT"/completions/wiki.* "$COMPL_DIR/" 2>/dev/null || true
echo "[ok] completions -> $COMPL_DIR"
echo "  Bash: source $COMPL_DIR/wiki.bash (добавь в ~/.bashrc)"
echo "  Zsh: fpath+=($COMPL_DIR); compinit (добавь в ~/.zshrc)"


# 8. Pre-commit hook (secret-scan + fast-tests перед каждым коммитом)
HOOK_DIR="$(git rev-parse --git-dir 2>/dev/null)/hooks"
if [ -d "$HOOK_DIR" ]; then
    cat > "$HOOK_DIR/pre-commit" << 'HOOKEOF'
#!/usr/bin/env bash
# wiki-core pre-commit: secret scan + quick tests
set -e
echo "[pre-commit] scanning for secrets..."
python3 -c "from pathlib import Path; from wiki_core.security import safe_scan_tree; r=safe_scan_tree(Path('.'), timeout=2); print(r.report()); exit(1 if r.critical_count else 0)" || { echo "FAIL: secrets found"; exit 1; }
echo "[pre-commit] running fast tests..."
python3 -m pytest tests/ -x -q --timeout=30 --no-header || { echo "FAIL: tests failed"; exit 1; }
echo "[pre-commit] OK"
HOOKEOF
    chmod +x "$HOOK_DIR/pre-commit"
    echo "[ok] pre-commit hook installed"
else
    echo "[warn] not in git repo, skipping pre-commit hook"
fi

echo ""
echo "=== Done ==="
echo "Next: set API key (see README), then: make test && make security"
