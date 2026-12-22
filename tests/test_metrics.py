"""Тесты модуля метрик."""

from wiki_core.metrics import MetricsRegistry, get_metrics, reset_metrics


def test_increment_counts():
    m = MetricsRegistry()
    m.increment("test_op")
    m.increment("test_op", 5)
    assert m.get_counter("test_op") == 6


def test_record_duration_stores_and_bounds():
    m = MetricsRegistry()
    for i in range(150):
        m.record_duration("op_ms", float(i))
    snap = m.snapshot()
    # Ограничено последними 100
    assert len(snap.durations["op_ms"]) == 100
    assert snap.durations["op_ms"][-1] == 149.0


def test_snapshot_serializable():
    m = MetricsRegistry()
    m.increment("calls", 3)
    m.record_duration("latency", 12.5)
    d = m.snapshot().to_dict()
    assert d["counters"]["calls"] == 3
    assert d["avg_durations"]["latency"] == 12.5
    assert d["total_durations"]["latency"] == 12.5


def test_reset_clears_all():
    m = MetricsRegistry()
    m.increment("x")
    m.record_duration("y", 1.0)
    m.reset()
    assert m.get_counter("x") == 0
    assert m.snapshot().durations == {}


def test_global_singleton_consistent():
    reset_metrics()
    g1 = get_metrics()
    g1.increment("global_test")
    g2 = get_metrics()
    assert g2.get_counter("global_test") == 1
    assert g1 is g2
    reset_metrics()


def test_search_increments_metrics():
    """Интеграция: search() увеличивает счётчик search_calls."""
    from pathlib import Path

    from wiki_core.index.builder import build_index, search

    reset_metrics()
    import tempfile

    with tempfile.TemporaryDirectory() as td:
        wiki = Path(td)
        (wiki / "a.md").write_text("# T\n## S\ntext content here", encoding="utf-8")
        idx_path = wiki / ".index" / "bm25.json"
        build_index(wiki, idx_path)
        search("content", index_path=idx_path)
        search("content", index_path=idx_path)
    assert get_metrics().get_counter("search_calls") >= 2
    reset_metrics()
