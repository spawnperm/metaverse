"""CLI: работа с каталогом агентов. wiki-agents [list|info NAME|validate|active]"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from ..agents.catalog import parse_catalog, validate_catalog_links
from . import cli_command
from .colors import BOLD, CRIT, DIM, OK


@cli_command("agents")
def main() -> int:
    parser = argparse.ArgumentParser(prog="wiki-agents", description="Каталог автономных агентов")
    sub = parser.add_subparsers(dest="command")

    # list (default)
    p_list = sub.add_parser("list", help="Сводная таблица всех агентов")
    p_list.add_argument("--json", action="store_true", help="JSON вывод")

    # info NAME
    p_info = sub.add_parser("info", help="Детали конкретного агента")
    p_info.add_argument("name", help="Имя агента (точное или частичное)")

    # validate
    sub.add_parser("validate", help="Проверить ссылки каталога")

    # active
    sub.add_parser("active", help="Только активные агенты")

    args = parser.parse_args()
    cmd = args.command or "list"

    catalog_path = Path(__file__).parent.parent.parent.parent / "docs" / "agents-catalog.md"
    if not catalog_path.exists():
        print(CRIT(f"Каталог не найден: {catalog_path}"), file=sys.stderr)
        return 1

    try:
        catalog = parse_catalog(catalog_path)
    except Exception as e:  # noqa: BLE001
        print(CRIT(f"Ошибка парсинга: {e}"), file=sys.stderr)
        return 1

    if cmd == "list":
        if getattr(args, "json", False):
            payload = [
                {
                    "name": a.name,
                    "repo": a.repo_url,
                    "version": a.version,
                    "provider": a.provider,
                    "status": a.status,
                    "active": a.is_active,
                }
                for a in catalog.agents
            ]
            print(json.dumps(payload, ensure_ascii=False, indent=2))
        else:
            print(BOLD(catalog.summary_table()))
            print(DIM(f"\nВсего: {len(catalog.agents)} | Активных: {len(catalog.active_agents())}"))
        return 0

    if cmd == "info":
        agent = catalog.by_name(args.name)
        if not agent:
            print(CRIT(f"Агент '{args.name}' не найден"), file=sys.stderr)
            return 1
        status_mark = OK("✅ активен") if agent.is_active else CRIT("❌ не активен")
        print(BOLD(agent.name))
        print(f"  Repo:     {agent.repo_url}")
        print(f"  Версия:   {agent.version}")
        print(f"  Провайдер:{agent.provider}")
        print(f"  Статус:   {status_mark}")
        print(f"  Назначение:{agent.purpose}")
        return 0

    if cmd == "validate":
        problems = validate_catalog_links(catalog)
        if problems:
            for p in problems:
                print(CRIT(f"  ✗ {p}"))
            return 1
        print(OK(f"✓ Все {len(catalog.agents)} ссылок валидны"))
        return 0

    if cmd == "active":
        active = catalog.active_agents()
        for a in active:
            print(f"  {OK('●')} {a.name} ({a.version}) — {a.provider}")
        print(DIM(f"\nАктивных: {len(active)}"))
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
