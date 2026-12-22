"""CLI: построение BM25-индекса wiki. python3 -m wiki_core.cli.index [wiki_root] [--index-path PATH]"""

from __future__ import annotations

import argparse
from pathlib import Path

from ..index.builder import build_index
from . import cli_command


@cli_command("index")
def main() -> int:
    from wiki_core.schemas import IndexMode, WikiIndexRequest

    parser = argparse.ArgumentParser(prog="wiki-index", description="Построить BM25-индекс wiki")
    parser.add_argument("wiki_root", nargs="?", default=str(Path.home() / "UnslothWiki"))
    parser.add_argument("--index-path", type=Path, default=None)
    parser.add_argument("--max-workers", type=int, default=4, help="1..16")
    parser.add_argument("--mode", choices=[m.value for m in IndexMode], default="full")
    parser.add_argument(
        "--json", action="store_true", help="Машинно-читаемый JSON-вывод для скриптов/CI"
    )
    args = parser.parse_args()
    # Валидация контракта через pydantic-схему (итерация API-contracts v0.12)
    try:
        req = WikiIndexRequest(root=args.wiki_root, mode=args.mode, max_workers=args.max_workers)
    except Exception as e:  # noqa: BLE001 — pydantic validation errors surface as user-facing CONTRACT ERROR
        print(f"CONTRACT ERROR: {e}")
        return 2
    index = build_index(Path(req.root), args.index_path)
    if args.json:
        import json as _json

        payload = {
            "status": "ok",
            "chunks": len(index.chunks),
            "index_path": str(args.index_path or "default"),
            "mode": req.mode,
        }
        print(_json.dumps(payload, ensure_ascii=False))
    else:
        print(f"OK: {len(index.chunks)} chunks indexed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
