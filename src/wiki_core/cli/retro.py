"""CLI: ретроспектива качества записей. wiki-retro [solutions_dir] [--save-report P]"""

from __future__ import annotations

import argparse
from pathlib import Path

from ..retro.analyzer import analyze_solutions
from . import cli_command
from .colors import c as _c

_KIND_LABEL = {
    "hypothesis": "ГИПОТЕЗА",
    "refuted_no_replacement": "ОПРОВЕРГНУТО",
    "stale_verified": "УСТАРЕЛО",
}
_KIND_COLOR = {"hypothesis": "33", "refuted_no_replacement": "31", "stale_verified": "35"}


@cli_command("retro")
def main() -> int:
    parser = argparse.ArgumentParser(
        prog="wiki-retro", description="Ретроспектива качества записей wiki"
    )
    parser.add_argument(
        "solutions_dir", nargs="?", default=str(Path.home() / "UnslothWiki" / "solutions")
    )
    parser.add_argument(
        "--save-report", type=Path, default=None, help="сохранить текстовый отчёт в файл"
    )
    parser.add_argument("--quiet", action="store_true", help="только exit code (для CI)")
    parser.add_argument("--json", action="store_true", help="машинно-читаемый JSON-отчёт")
    args = parser.parse_args()

    report = analyze_solutions(Path(args.solutions_dir))

    if args.json:
        import json as _json

        payload = {
            "total": report.total,
            "ok": report.ok,
            "issues": [
                {"kind": i.kind, "record_number": i.record.number, "detail": i.detail}
                for i in report.issues
            ],
        }
        print(_json.dumps(payload, ensure_ascii=False))
    elif not args.quiet:
        status_color = "32" if report.ok else "31"
        print(_c(status_color, f"Записей: {report.total} | Проблем: {len(report.issues)}"))
        for issue in report.issues:
            color = _KIND_COLOR.get(issue.kind, "33")
            label = _KIND_LABEL.get(issue.kind, issue.kind.upper())
            print(
                f"  [{_c(color, label)}] #{issue.record.number:03d} {issue.record.title}: {issue.detail}"
            )
        if report.ok:
            print(_c("32", "Все записи актуальны."))
        else:
            print(
                _c(
                    "33",
                    "\nДействия: подтвердите гипотезы, замените опровергнутые, перепроверьте устаревшие.",
                )
            )

    if args.save_report:
        args.save_report.parent.mkdir(parents=True, exist_ok=True)
        args.save_report.write_text(report.render(), encoding="utf-8")
        if not args.quiet:
            print(f"Отчёт сохранён: {args.save_report}")

    return 0 if report.ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
