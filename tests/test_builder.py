"""Тесты билдера индекса из markdown-дерева."""
from pathlib import Path

from wiki_core.index.builder import build_index, chunk_markdown, iter_markdown, search


def test_chunk_markdown_splits_on_sections():
    text = "# Заголовок\nintro\n## Секция A\ntекст A\n## Секция B\nтекст B"
    chunks = chunk_markdown(text)
    headers = [h for h, _ in chunks]
    assert "Секция A" in headers
    assert "Секция B" in headers


def test_build_index_from_tree(tmp_path):
    (tmp_path / "solutions").mkdir()
    (tmp_path / "solutions" / "001-test.md").write_text(
        "# Решение 001: Тест\nДата: 2026-01-01 · Статус: проверено\n\n## Проблема\nбыла проблема\n\n## Решение\nесть решение\n",
        encoding="utf-8")
    index_path = tmp_path / ".index" / "bm25.json"
    index = build_index(tmp_path, index_path)
    assert len(index.chunks) >= 2
    assert index_path.exists()
    # Поиск через отдельно загруженный индекс
    results = search("решение problema", index_path=index_path)
    assert results


def test_iter_markdown_skips_hidden(tmp_path):
    (tmp_path / ".git").mkdir()
    (tmp_path / ".git" / "secret.md").write_text("x", encoding="utf-8")
    (tmp_path / "real.md").write_text("# Real", encoding="utf-8")
    files = [p.name for p in iter_markdown(tmp_path)]
    assert "real.md" in files
    assert "secret.md" not in files
