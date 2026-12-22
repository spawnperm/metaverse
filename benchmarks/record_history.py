#!/usr/bin/env python3
"""Запись benchmark результатов в persistent history JSON для trend analysis.

Вызывается из CI benchmark job после каждого прогона. Накапливает временные ряды
позволяя детектировать performance regressions между releases а не только абсолютные gates.

Формат: {"entries": [{"timestamp": ISO, "commit": sha, "metrics": {...}}]}
"""
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

HISTORY_PATH = Path(__file__).parent / "history.json"


def get_current_commit() -> str:
    try:
        result = subprocess.run(["git", "rev-parse", "--short", "HEAD"],
                              capture_output=True, text=True, timeout=5)
        return result.stdout.strip() if result.returncode == 0 else "unknown"
    except Exception:
        return "unknown"


def load_history() -> dict:
    if HISTORY_PATH.exists():
        try:
            return json.loads(HISTORY_PATH.read_text())
        except (json.JSONDecodeError, OSError):
            pass
    return {"entries": []}


def record(metrics: dict[str, float]) -> None:
    history = load_history()
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "commit": get_current_commit(),
        "metrics": metrics,
    }
    history["entries"].append(entry)
    
    # Cap at last 200 entries to prevent unbounded growth
    if len(history["entries"]) > 200:
        history["entries"] = history["entries"][-200:]
    
    HISTORY_PATH.write_text(json.dumps(history, indent=2, ensure_ascii=False))
    print(f"✅ Benchmark recorded: {len(history['entries'])} total entries")


def trend_report(window: int = 10) -> str:
    """Анализирует тренд за последние N записей."""
    history = load_history()
    entries = history.get("entries", [])[-window:]
    if len(entries) < 2:
        return "Insufficient data for trend analysis"
    
    lines = [f"Trend report (last {len(entries)} runs):"]
    all_keys = set()
    for e in entries:
        all_keys.update(e.get("metrics", {}).keys())
    
    for key in sorted(all_keys):
        values = [e["metrics"].get(key) for e in entries if key in e.get("metrics", {})]
        if len(values) >= 2:
            first, last = values[0], values[-1]
            change_pct = ((last - first) / first * 100) if first != 0 else 0
            direction = "📈 improving" if change_pct < -5 else ("📉 degrading" if change_pct > 5 else "→ stable")
            lines.append(f"  {key}: {first:.2f} → {last:.2f} ({change_pct:+.1f}%) {direction}")
    
    return "\n".join(lines)


if __name__ == "__main__":
    if "--trend" in sys.argv:
        print(trend_report())
    else:
        # Default: record from stdin JSON or empty metrics demo
        import os
        if os.environ.get("BENCH_METRICS"):
            record(json.loads(os.environ["BENCH_METRICS"]))
        else:
            record({"placeholder": 0.0})
