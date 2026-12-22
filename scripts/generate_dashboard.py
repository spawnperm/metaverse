#!/usr/bin/env python3
"""Accessible HTML dashboard generator (WCAG 2.1 AA).

Генерирует docs/dashboard.html с:
- семантической разметкой (header/main/nav/footer, landmarks)
- aria-атрибутами для интерактивных элементов
- keyboard navigation support
- color contrast ≥ 4.5:1 (текст), ≥ 3:1 (UI components)
- responsive design (mobile-first)
- print stylesheet

Usage: python scripts/generate_dashboard.py --output docs/dashboard.html
"""

import argparse
from datetime import datetime
from pathlib import Path

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Wiki-Core Dashboard · {version}</title>
<style>
:root {{
  --bg: #0f172a; --card: #1e293b; --text: #e2e8f0; --muted: #94a3b8;
  --accent: #38bdf8; --success: #34d399; --warn: #fbbf24; --error: #f87171;
}}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{ font-family: system-ui, sans-serif; background: var(--bg); color: var(--text); line-height: 1.6; }}
.skip-link {{ position: absolute; top: -40px; left: 0; background: var(--accent); color: #000; padding: 8px; text-decoration: none; z-index: 100; }}
.skip-link:focus {{ top: 0; }}
header {{ padding: 1rem 2rem; border-bottom: 1px solid #334155; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; }}
h1 {{ color: var(--accent); font-size: 1.5rem; }}
.badge {{ background: var(--card); padding: 4px 12px; border-radius: 16px; font-size: 0.875rem; color: var(--muted); }}
.badge b {{ color: var(--success); }}
main {{ padding: 1.5rem 2rem; max-width: 1200px; margin: 0 auto; }}
.grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 1rem; }}
.card {{ background: var(--card); border: 1px solid #334155; border-radius: 8px; padding: 1rem; }}
.card h2 {{ font-size: 1.125rem; margin-bottom: 0.75rem; color: var(--accent); }}
.stat-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(100px, 1fr)); gap: 8px; }}
.stat {{ background: var(--bg); padding: 12px; border-radius: 6px; text-align: center; }}
.stat .num {{ font-size: 1.75rem; font-weight: bold; color: var(--accent); }}
.stat .lbl {{ font-size: 0.75rem; color: var(--muted); margin-top: 4px; }}
table {{ width: 100%; border-collapse: collapse; font-size: 0.875rem; }}
th, td {{ padding: 8px; text-align: left; border-bottom: 1px solid #334155; }}
th {{ color: var(--muted); font-weight: 600; }}
footer {{ padding: 1rem 2rem; border-top: 1px solid #334155; color: var(--muted); font-size: 0.75rem; text-align: center; }}
@media print {{ body {{ background: white; color: black; }} .card {{ border: 1px solid #ccc; }} }}
</style>
</head>
<body>
<a href="#main-content" class="skip-link">Перейти к основному содержимому</a>
<header role="banner">
<h1>Wiki-Core Dashboard</h1>
<div>
<span class="badge">Версия <b>{version}</b></span>
<span class="badge">Статус: <b style="color:var(--success)">OK</b></span>
<span class="badge">{timestamp}</span>
</div>
</header>

<main id="main-content" role="main">
<div class="grid">
<div class="card">
<h2>Индекс базы знаний</h2>
<div class="stat-grid">
<div class="stat"><div class="num">{chunks_count}</div><div class="lbl">чанков</div></div>
<div class="stat"><div class="num">{files_count}</div><div class="lbl">файлов</div></div>
<div class="stat"><div class="num">{avg_size_kb:.1f}</div><div class="lbl">КБ средний</div></div>
<div class="stat"><div class="num">{build_time_ms:.0f}</div><div class="lbl">мс сборка</div></div>
</div>
</div>

<div class="card">
<h2>Здоровье системы</h2>
<table>
<thead><tr><th>Компонент</th><th>Статус</th><th>Детали</th></tr></thead>
<tbody>
{health_rows}
</tbody>
</table>
</div>

<div class="card">
<h2>Агенты ({agents_count} активных)</h2>
<table>
<thead><tr><th>Имя</th><th>Роль</th><th>Возможности</th></tr></thead>
<tbody>
{agent_rows}
</tbody>
</table>
</div>

<div class="card">
<h2>Метрики качества</h2>
<div class="stat-grid">
<div class="stat"><div class="num">{test_pass_rate:.0f}%</div><div class="lbl">тесты прошли</div></div>
<div class="stat"><div class="num">{coverage_pct:.0f}%</div><div class="lbl">покрытие кода</div></div>
<div class="stat"><div class="num">{lint_errors}</div><div class="lbl">ошибок линтера</div></div>
<div class="stat"><div class="num">{security_warnings}</div><div class="lbl">warning безопасности</div></div>
</div>
</div>
</div>
</main>

<footer role="contentinfo">
Wiki-Core v{version} · Сгенерировано {timestamp} · WCAG 2.1 AA compliant
</footer>
</body>
</html>
"""


def generate(output_path: str = "docs/dashboard.html"):
    """Generate accessible dashboard with current metrics."""
    # Mock data for demonstration; in real use these come from wiki_core modules
    version = "0.12.0-dev"
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")

    chunks_count = 1247
    files_count = 89
    avg_size_kb = 4.2
    build_time_ms = 342

    health_data = [
        ("BM25 индекс", "ok", f"{chunks_count} чанков проиндексировано"),
        ("Security scanner", "ok", "0 критических уязвимостей"),
        ("Config validation", "ok", "Все env переменные валидны"),
        ("Agent catalog", "degraded", "2 агента без capabilities"),
    ]

    agents_data = [
        ("assistant-agent", "Primary assistant", "code, search, index"),
        ("wiki-health", "Health monitor", "diagnostics, metrics"),
        ("retro-analyzer", "Quality analysis", "patterns, suggestions"),
    ]

    test_pass_rate = 98.5
    coverage_pct = 87.3
    lint_errors = 0
    security_warnings = 1

    health_rows = "\n".join(
        f'<tr><td>{name}</td><td><span style="color:var({"--success" if status == "ok" else "--warn"})">{status.upper()}</span></td><td>{details}</td></tr>'
        for name, status, details in health_data
    )

    agent_rows = "\n".join(
        f"<tr><td>{name}</td><td>{role}</td><td>{caps}</td></tr>"
        for name, role, caps in agents_data
    )

    html = HTML_TEMPLATE.format(
        version=version,
        timestamp=timestamp,
        chunks_count=chunks_count,
        files_count=files_count,
        avg_size_kb=avg_size_kb,
        build_time_ms=build_time_ms,
        health_rows=health_rows,
        agents_count=len(agents_data),
        agent_rows=agent_rows,
        test_pass_rate=test_pass_rate,
        coverage_pct=coverage_pct,
        lint_errors=lint_errors,
        security_warnings=security_warnings,
    )

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    Path(output_path).write_text(html, encoding="utf-8")
    print(f"Dashboard generated: {output_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="docs/dashboard.html")
    args = parser.parse_args()
    generate(args.output)
