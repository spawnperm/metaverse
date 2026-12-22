"""CLI: построение BM25-индекса wiki. python3 -m wiki_core.cli.index [wiki_root] [--index-path PATH]"""

from __future__ import annotations

import argparse
from pathlib import Path

from ..index.builder import build_index


def main() -> int:
    parser = argparse.ArgumentParser(prog="wiki-index", description="Построить BM25-индекс wiki")
    parser.add_argument("wiki_root", nargs="?", default=str(Path.home() / "UnslothWiki"))
    parser.add_argument("--index-path", type=Path, default=None)
    args = parser.parse_args()
    index = build_index(Path(args.wiki_root), args.index_path)
    print(f"OK: {len(index.chunks)} chunks indexed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
