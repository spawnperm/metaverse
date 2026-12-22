"""Тесты инкрементальной индексации."""
import time
from pathlib import Path

from wiki_core.index.incremental import incremental_build, needs_full_rebuild, IndexManifest


def test_first_build_creates_manifest(tmp_path):
    wiki = tmp_path / "wiki"
    wiki.mkdir()
    (wiki / "a.md").write_text("# A\n## Section\ncontent a", encoding="utf-8")

    idx_path = tmp_path / "idx.json"
    man_path = tmp_path / "man.json"

    index, changed = incremental_build(wiki, idx_path, man_path)
    assert len(index.chunks) >= 1
    assert len(changed) == 1  # первый файл помечен как изменённый
    assert man_path.exists()

    manifest = IndexManifest.load(man_path)
    assert str(wiki / "a.md") in manifest.file_mtimes or "a.md" in manifest.file_mtimes


def test_no_change_returns_empty_diff(tmp_path):
    wiki = tmp_path / "wiki"
    wiki.mkdir()
    (wiki / "stable.md").write_text("# Stable\nunchanged content", encoding="utf-8")

    idx_path = tmp_path / "idx.json"
    man_path = tmp_path / "man.json"

    # Первый build
    incremental_build(wiki, idx_path, man_path)

    # Второй build без изменений → должен вернуть пустой diff
    index2, changed2 = incremental_build(wiki, idx_path, man_path)
    assert changed2 == []  # ничего не изменилось
    assert not needs_full_rebuild(wiki, man_path)


def test_modified_file_triggers_rebuild(tmp_path):
    wiki = tmp_path / "wiki"
    wiki.mkdir()
    f = wiki / "doc.md"
    f.write_text("# Old\nold content", encoding="utf-8")

    idx_path = tmp_path / "idx.json"
    man_path = tmp_path / "man.json"

    incremental_build(wiki, idx_path, man_path)

    # Изменяем файл ( ждём чтобы mtime гарантированно отличался)
    time.sleep(0.01)
    f.write_text("# New\nnew content added", encoding="utf-8")

    assert needs_full_rebuild(wiki, man_path) is True
    index3, changed3 = incremental_build(wiki, idx_path, man_path)
    assert len(changed3) >= 1  # изменённый файл в списке
    # Новый контент должен быть в индексе
    texts = " ".join(c.text for c in index3.chunks).lower()
    assert "new content" in texts


def test_new_file_added_to_index(tmp_path):
    wiki = tmp_path / "wiki"
    wiki.mkdir()
    (wiki / "first.md").write_text("# First", encoding="utf-8")

    idx_path = tmp_path / "idx.json"
    man_path = tmp_path / "man.json"
    incremental_build(wiki, idx_path, man_path)

    # Добавляем второй файл
    time.sleep(0.01)
    (wiki / "second.md").write_text("# Second\ndifferent", encoding="utf-8")

    index4, changed4 = incremental_build(wiki, idx_path, man_path)
    files_in_index = {c.file for c in index4.chunks}
    assert any("second" in f for f in files_in_index)
    assert len(changed4) >= 1


def test_manifest_survives_corruption(tmp_path):
    """Повреждённый manifest не должен ломать rebuild."""
    wiki = tmp_path / "wiki"
    wiki.mkdir()
    (wiki / "x.md").write_text("# X", encoding="utf-8")

    man_path = tmp_path / "bad-man.json"
    man_path.write_text("{invalid json!!!", encoding="utf-8")

    idx_path = tmp_path / "idx.json"
    # load должен вернуть пустой manifest (fallback)
    manifest = IndexManifest.load(man_path)
    assert manifest.file_mtimes == {}

    # Rebuild должен работать несмотря на битый manifest
    index, _ = incremental_build(wiki, idx_path, man_path)
    assert len(index.chunks) >= 1
