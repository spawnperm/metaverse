"""CLI: автоимпорт находок из сессий агентов в черновики DRAFT-*.md"""

from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from ..ingest.sessions import AGENT_SESSION_DIRS, scan_sessions
from . import cli_command


def write_drafts(findings, drafts_dir: Path) -> list[Path]:
    """Группирует находки по агенту и пишет DRAFT-файлы."""
    from ..models import Finding

    by_agent: dict[str, list[Finding]] = {}
    for f in findings:
        by_agent.setdefault(f.agent, []).append(f)
    created = []
    today = date.today().isoformat()
    for agent, items in by_agent.items():
        path = drafts_dir / f"DRAFT-{agent}-{today}.md"
        lines = [
            f"# Черновик находок: {agent}",
            f"Дата: {today} · Статус: гипотеза · Источник: сессии {agent} ({len(items)} находок)",
            "",
            "## Фрагменты",
            "",
        ]
        for i, f in enumerate(items[:30], 1):
            lines.append(f"{i}. [{f.kind}] ({f.source_file}): {f.snippet}")
        lines += [
            "",
            "## Инструкция",
            "Проверь фрагменты; значимые оформи как solutions/NNN-тема.md,",
            "мусорные — удали черновик.",
        ]
        path.write_text("\n".join(lines), encoding="utf-8")
        created.append(path)
    return created


@cli_command("import")
def main() -> int:
    parser = argparse.ArgumentParser(
        prog="wiki-import", description="Импорт находок из сессий агентов"
    )
    parser.add_argument("--agent", default="all", choices=[*AGENT_SESSION_DIRS, "all"])
    parser.add_argument("--drafts-dir", type=Path, default=None)
    parser.add_argument("--max-files", type=int, default=20)
    parser.add_argument("--json", action="store_true", help="Машинно-читаемый JSON-вывод")
    args = parser.parse_args()
    drafts_dir = args.drafts_dir or (Path.home() / "UnslothWiki" / "solutions")
    findings = scan_sessions(agent=args.agent, max_files=args.max_files)
    if not findings:
        if args.json:
            import json as _json

            print(_json.dumps({"status": "no_findings", "drafts": []}))
        else:
            print("No new findings")
        return 0
    created = write_drafts(findings, drafts_dir)
    if args.json:
        import json as _json

        print(
            _json.dumps(
                {"status": "ok", "findings": len(findings), "drafts": [str(p) for p in created]}
            )
        )
    else:
        for p in created:
            print(f"OK draft: {p.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
