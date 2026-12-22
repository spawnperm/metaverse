"""Тесты BM25-индекса: добавление, поиск, персистентность."""
import json

from wiki_core.index.bm25 import BM25Index
from wiki_core.models import Chunk


def _chunk(i: int, header: str, text: str) -> Chunk:
    return Chunk(doc_id=f"doc{i}", file=f"doc{i}.md", header=header, text=text)


def test_add_and_search_ranking():
    idx = BM25Index()
    idx.add(_chunk(0, "Диаграммы", "рендеринг mermaid kroki диаграмм без браузера"))
    idx.add(_chunk(1, "Ключи", "хранение api ключей безопасность env"))
    idx.add(_chunk(2, "Агенты", "подключение агентов dsh pi opencode"))
    results = idx.search("mermaid kroki рендеринг")
    assert results, "должен быть хотя бы один результат"
    top_chunk, top_score = results[0]
    assert "mermaid" in top_chunk.text.lower()
    assert top_score > 0


def test_search_no_results():
    idx = BM25Index()
    idx.add(_chunk(0, "X", "только англояfdc"))
    assert idx.search("привет медведь") == []


def test_save_load_roundtrip(tmp_path):
    idx = BM25Index()
    idx.add(_chunk(0, "Тест", "сохранение и загрузка индекса json"))
    path = tmp_path / "index.json"
    idx.save(path)
    loaded = BM25Index.load(path)
    assert len(loaded.chunks) == 1
    results = loaded.search("сохранение индекс")
    assert results and results[0][1] > 0


def test_top_limit():
    idx = BM25Index()
    for i in range(10):
        idx.add(_chunk(i, f"H{i}", f"общее слово слово{i} повторение"))
    results = idx.search("слово", top=3)
    assert len(results) <= 3
