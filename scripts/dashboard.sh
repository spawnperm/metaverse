#!/usr/bin/env bash
# Объединённый dashboard: health + agents catalog + metrics одним вызовом.
# Usage: ./scripts/dashboard.sh [--json]
set -uo pipefail  # БЕЗ -e: dashboard должен показывать все секции даже если одна упала
JSON=false
[ "${1:-}" = "--json" ] && JSON=true

PY="${PYTHON:-python3}"
# Предпочитаем venv Unsloth Studio (абсолютный путь, т.к. $HOME может резолвиться в песочницу)
for candidate in "/home/mirovisor/.unsloth/studio/unsloth_studio/bin/python3" \
                 "$HOME/.unsloth/studio/unsloth_studio/bin/python3"; do
    [ -x "$candidate" ] && PY="$candidate" && break
done
if [ "$JSON" = true ]; then
    $PY << 'JSONPY'
import json
from pathlib import Path
from wiki_core.health.checker import check_all
from wiki_core.agents.catalog import parse_catalog
from wiki_core.metrics import get_metrics

report = check_all(wiki_root=Path.home()/"UnslothWiki", configs_dir=Path("configs"))
catalog_path = Path("docs/agents-catalog.md")
agents = []
if catalog_path.exists():
    c = parse_catalog(catalog_path)
    agents = [{"name": a.name, "active": a.is_active} for a in c.agents]

payload = {
    "healthy": report.healthy,
    "warnings": report.warnings,
    "checks": [{"name": ch.name, "ok": ch.ok, "detail": ch.detail} for ch in report.checks],
    "agents_total": len(agents),
    "agents_active": sum(1 for a in agents if a["active"]),
    "metrics": get_metrics().snapshot().to_dict(),
            "benchmark_trend": __import__("subprocess").run(
                ["python3", str(Path(__file__).parent / "benchmarks" / "record_history.py"), "--trend"],
                capture_output=True, text=True, timeout=10
            ).stdout.strip() if Path(__file__).parent.joinpath("benchmarks", "record_history.py").exists() else "unavailable",
}
print(json.dumps(payload, ensure_ascii=False, indent=2))
JSONPY
else
    echo "════════ DASHBOARD ════════"
    $PY -m wiki_core.cli.health --wiki-root "$HOME/UnslothWiki" 2>/dev/null || echo "(health unavailable)"
    echo ""
    echo "--- Agents ---"
    $PY -m wiki_core.cli.agents active 2>/dev/null || echo "(agents unavailable)"
    echo ""
    echo "--- Metrics ---"
    $PY -c "from wiki_core.metrics import get_metrics; import json; print(json.dumps(get_metrics().snapshot().to_dict(), indent=2))"
fi
