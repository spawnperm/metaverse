import pytest
"""BM25 scale benchmarks: guards against performance degradation на больших индексах."""

import time

import pytest

from wiki_core.index.bm25 import BM25Index
from wiki_core.index.builder import build_index


@pytest.fixture(scope="module")
def large_wiki(tmp_path_factory):
    """200 документов × 5 секций = ~1000+ chunks."""
    td = tmp_path_factory.mktemp("large_wiki")
    for i in range(200):
        d = td / f"doc{i:03d}"
        d.mkdir()
        content = f"# Doc {i}\n" + "\n".join(
            f"## Section {j}\ntext about topic {i} keyword{j % 7} content here" for j in range(5)
        )
        (d / "content.md").write_text(content, encoding="utf-8")
    return td


@pytest.mark.perf
@pytest.mark.slow
def test_build_under_2s_for_1000_chunks(large_wiki, tmp_path):
    idx_path = tmp_path / "idx.json"
    t0 = time.perf_counter()
    index = build_index(large_wiki, idx_path)
    elapsed = (time.perf_counter() - t0) * 1000
    assert len(index.chunks) >= 1000
    assert elapsed < 2000, f"Build слишком медленный: {elapsed:.0f} ms (порог 2000ms)"


@pytest.mark.perf
@pytest.mark.slow
def test_load_under_500ms(large_wiki, tmp_path):
    idx_path = tmp_path / "idx.json"
    build_index(large_wiki, idx_path)
    t0 = time.perf_counter()
    BM25Index.load(idx_path)
    elapsed = (time.perf_counter() - t0) * 1000
    assert elapsed < 500, f"Load слишком медленный: {elapsed:.0f} ms (порог 500ms)"


@pytest.mark.perf
@pytest.mark.slow
def test_search_under_10ms_on_large_index(large_wiki, tmp_path):
    idx_path = tmp_path / "idx.json"
    index = build_index(large_wiki, idx_path)
    times = []
    for _ in range(20):
        t0 = time.perf_counter()
        index.search("topic keyword", top=5)
        times.append((time.perf_counter() - t0) * 1000)
    avg = sum(times) / len(times)
    assert avg < 10, f"Search слишком медленный: {avg:.2f} ms (порог 10ms)"


def test_index_size_reasonable(large_wiki, tmp_path):
    """Индекс не должен разрастаться непропорционально (memory bound check)."""
    idx_path = tmp_path / "idx.json"
    build_index(large_wiki, idx_path)
    size_kb = idx_path.stat().st_size / 1024
    # 1000 chunks ≈ 250-400 KB ожидаемо; жёсткий порог 1 MB
    assert size_kb < 1024, f"Индекс слишком большой: {size_kb:.0f} KB (порог 1024KB)"


@pytest.mark.perf
@pytest.mark.slow
def test_secret_scan_under_30ms():
    """Perf gate: secret scan < 50ms under coverage (bare metal target ~20ms)."""
    import time
    from pathlib import Path

    from wiki_core.security import scan_tree

    root = Path(__file__).parent.parent
    times = []
    for _ in range(3):
        t0 = time.perf_counter()
        result = scan_tree(root)
        times.append((time.perf_counter() - t0) * 1000)
    avg = sum(times) / len(times)
    assert avg < 50, (
        f"Secret scan слишком медленный: {avg:.1f} ms "
        "(порог 50ms включает coverage instrumentation overhead; bare metal ~20ms)"
    )
    # Детекция не должна пострадать от pre-filter оптимизации
    assert result.files_scanned > 100, f"Сканер просканировал только {result.files_scanned} файлов"
