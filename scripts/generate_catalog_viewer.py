#!/usr/bin/env python3
"""Генерирует автономный HTML viewer для каталога агентов.

Использование: python3 scripts/generate_catalog_viewer.py [--output docs/agents-viewer.html]
Результат: single-file HTML который открывается в браузере без сервера.
"""

import argparse
import html
from pathlib import Path

from wiki_core.agents.catalog import parse_catalog, validate_catalog_links


def generate_html(catalog_path: Path, output_path: Path) -> None:
    catalog = parse_catalog(catalog_path)
    problems = validate_catalog_links(catalog)

    rows = []
    for a in catalog.agents:
        status_class = "active" if a.is_active else "inactive"
        status_text = "✅ Активен" if a.is_active else "❌ Не активен"
        rows.append(f"""
        <tr class="{status_class}">
            <td><strong>{html.escape(a.name)}</strong></td>
            <td><a href="{html.escape(a.repo_url)}" target="_blank">{html.escape(a.repo_name)}</a></td>
            <td>{html.escape(a.version)}</td>
            <td>{html.escape(a.provider)}</td>
            <td>{status_text}</td>
            <td>{html.escape(a.purpose[:60])}</td>
        </tr>""")

    validation_html = ""
    if problems:
        items = "".join(f"<li>⚠️ {html.escape(p)}</li>" for p in problems)
        validation_html = (
            f'<div class="warnings"><h3>Проблемы валидации:</h3><ul>{items}</ul></div>'
        )
    else:
        validation_html = '<div class="ok">✓ Все ссылки валидны</div>'

    html_content = f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<title>Каталог агентов Unsloth Studio</title>
<style>
  body {{ font-family: system-ui, sans-serif; max-width: 1100px; margin: 40px auto; padding: 0 20px; background: #f8f9fa; }}
  h1 {{ color: #2c3e50; border-bottom: 3px solid #3498db; padding-bottom: 10px; }}
  table {{ width: 100%; border-collapse: collapse; background: white; box-shadow: 0 2px 8px rgba(0,0,0,0.1); }}
  th {{ background: #3498db; color: white; padding: 12px; text-align: left; }}
  td {{ padding: 10px 12px; border-bottom: 1px solid #eee; }}
  tr.active {{ background: #f0fdf4; }}
  tr.inactive {{ background: #fef2f2; opacity: 0.7; }}
  a {{ color: #3498db; text-decoration: none; }} a:hover {{ text-decoration: underline; }}
  .ok {{ background: #d1fae5; color: #065f46; padding: 12px; border-radius: 6px; margin: 16px 0; }}
  .warnings {{ background: #fef3c7; color: #92400e; padding: 12px; border-radius: 6px; margin: 16px 0; }}
  .meta {{ color: #6b7280; font-size: 0.9em; margin-top: 20px; }}
</style>
</head>
<body>
<h1>🤖 Каталог автономных агентов</h1>
{validation_html}
<table>
<thead><tr><th>Агент</th><th>Repo</th><th>Версия</th><th>Провайдер</th><th>Статус</th><th>Назначение</th></tr></thead>
<tbody>{"".join(rows)}</tbody>
</table>
<p class="meta">Всего: {len(catalog.agents)} | Активных: {len(catalog.active_agents())} | Source: {html.escape(str(catalog_path))}</p>
</body>
</html>"""
    output_path.write_text(html_content, encoding="utf-8")
    print(f"✅ Viewer создан: {output_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--catalog", type=Path, default=Path("docs/agents-catalog.md"))
    parser.add_argument("--output", type=Path, default=Path("docs/agents-viewer.html"))
    args = parser.parse_args()
    generate_html(args.catalog, args.output)
