"""CLI: проверка здоровья экосистемы. wiki-health [--wiki-root P] [--configs P] [--json]"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from ..health.checker import check_all
from . import cli_command


@cli_command("health")
def main() -> int:
    parser = argparse.ArgumentParser(
        prog="wiki-health", description="Health-check экосистемы metaverse"
    )
    parser.add_argument("--wiki-root", type=Path, default=None)
    parser.add_argument("--configs", type=Path, default=None)
    parser.add_argument("--json", action="store_true", help="машинно-читаемый вывод")
    args = parser.parse_args()

    report = check_all(args.wiki_root, args.configs)

    if args.json:
        payload = {
            "healthy": report.healthy,
            "warnings": report.warnings,
            "checks": [
                {"name": c.name, "ok": c.ok, "severity": c.severity, "detail": c.detail}
                for c in report.checks
            ],
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(report.render())

    return 0 if report.healthy else 1


if __name__ == "__main__":
    raise SystemExit(main())
