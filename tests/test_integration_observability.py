"""Интеграционный тест: observability ↔ metrics единый цикл (post-YAGNI)."""

from wiki_core.metrics import get_metrics, reset_metrics
from wiki_core.observability import trace_operation


def test_trace_operation_integrates_with_metrics():
    """trace_operation инкрементирует metrics counter — единственная реальная интеграция."""
    reset_metrics()

    with trace_operation("integration_test", query="demo"):
        # Внутри scope можно напрямую работать с метриками
        get_metrics().increment("search_calls")

    assert get_metrics().get_counter("integration_test_calls") == 1
    assert get_metrics().get_counter("search_calls") == 1
    reset_metrics()


def test_multiple_tracked_operations_accumulate():
    """Несколько операций каждого типа накапливают счётчики корректно."""
    reset_metrics()

    for _ in range(5):
        with trace_operation("batch_op"):
            pass

    assert get_metrics().get_counter("batch_op_calls") == 5
    reset_metrics()
