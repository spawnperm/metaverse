"""CLI: поиск по индексу. wiki-search 'запрос' [--top N] [--json]"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from ..index.builder import search
from . import cli_command
from .colors import c as _c


@cli_command("search")
def main() -> int:
    from wiki_core.schemas import SearchQuery

    parser = argparse.ArgumentParser(prog="wiki-search", description="BM25-поиск по wiki")
    parser.add_argument("query", help="поисковый запрос")
    parser.add_argument("--top", type=int, default=5, help="максимум результатов (default: 5)")
    parser.add_argument("--index-path", type=Path, default=None)
    parser.add_argument("--json", action="store_true", help="машинно-читаемый JSON-вывод")
    args = parser.parse_args()
    # Валидация контракта через pydantic-схему (итерация B: API consistency)
    try:
        SearchQuery(query=args.query, top_k=args.top)
    except Exception as e:  # noqa: BLE001 — pydantic validation errors surface as user-facing CONTRACT ERROR
        print(f"CONTRACT ERROR: {e}")
        return 2

    try:
        results = search(args.query, top=args.top, index_path=args.index_path)
    except FileNotFoundError as e:
        print(_c("31", f"Ошибка: {e}"), file=sys.stderr)
        return 1

    if args.json:
        payload = [
            {"file": c.file, "header": c.header, "score": round(s, 3), "preview": c.text[:200]}
            for c, s in results
        ]
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    if not results:
        print(
            _c(
                "33",
                "Ничего не найдено. Попробуйте другие ключевые слова или перестройте индекс (wiki-index).",
            )
        )
        return 0

    print(_c("36", f"Найдено {len(results)} результат(ов) по запросу: «{args.query}»"))
    for i, (chunk, score) in enumerate(results, 1):
        print(
            f"\n{_c('1', f'{i}. {chunk.file}')} :: {chunk.header}  {_c('90', f'(score {score:.2f})')}"
        )
        # Превью: первые 3 строки текста чанка
        preview_lines = [ln for ln in chunk.text.split("\n") if ln.strip()][:3]
        for ln in preview_lines:
            print(f"   {ln[:100]}{'…' if len(ln) > 100 else ''}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
