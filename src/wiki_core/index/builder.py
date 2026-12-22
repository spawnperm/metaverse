"""Построение индекса из дерева wiki + CLI-обёртка поиска."""

from __future__ import annotations

from pathlib import Path

from ..metrics import get_metrics
from ..models import Chunk
from .bm25 import BM25Index
from ..plugins.hooks import HookPoint, emit_hook

DEFAULT_INDEX_PATH = Path.home() / "UnslothWiki" / ".index" / "bm25.json"


def chunk_markdown(text: str) -> list[tuple[str, str]]:
    """Разбивает markdown на (header, body) по секциям ##."""
    chunks: list[tuple[str, str]] = []
    lines = text.split("\n")
    title = lines[0].lstrip("# ").strip() if lines else ""
    header: str = title
    body: list[str] = []
    for line in lines:
        if line.startswith("## "):
            if body:
                chunks.append((header, "\n".join(body)))
            header = line.lstrip("# ").strip()
            body = [line]
        else:
            body.append(line)
    if body:
        chunks.append((header, "\n".join(body)))
    return chunks


def iter_markdown(root: Path):
    for path in sorted(root.rglob("*.md")):
        if any(part.startswith(".") for part in path.parts):
            continue
        yield path


def build_index(wiki_root: Path, index_path: Path | None = None) -> BM25Index:
    """Строит полный BM25-индекс по всем .md в wiki_root."""
    index = BM25Index()
    for path in iter_markdown(wiki_root):
        rel = str(path.relative_to(wiki_root))
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for i, (header, body) in enumerate(chunk_markdown(text)):
            index.add(Chunk(doc_id=f"{rel}#{i}", file=rel, header=header, text=body))
    target = index_path or DEFAULT_INDEX_PATH
    index.save(target)
    return index


def search(query: str, top: int = 5, index_path: Path | None = None) -> list[tuple[Chunk, float]]:
    get_metrics().increment("search_calls")
    target = index_path or DEFAULT_INDEX_PATH
    if not target.exists():
        raise FileNotFoundError(f"Индекс не найден: {target}. Сначала выполите build_index().")
    return BM25Index.load(target).search(query, top=top)
