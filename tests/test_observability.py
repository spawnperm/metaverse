"""Тесты минимизированного observability (post-YAGNI simplification)."""

from wiki_core.metrics import get_metrics, reset_metrics
from wiki_core.observability import (
    HealthSignal,
    SignalType,
    emit_signal,
    get_current_trace,
    trace_operation,
)


def test_trace_operation_increments_metrics():
    """trace_operation теперь просто инкрементирует metrics counter."""
    reset_metrics()
    with trace_operation("test_op", key="value"):
        pass
    assert get_metrics().get_counter("test_op_calls") == 1
    reset_metrics()


def test_get_current_trace_noop():
    """get_current_trace возвращает None (nesting удалён по YAGNI)."""
    assert get_current_trace() is None


def test_emit_signal_noop():
    """emit_signal — no-op stub для совместимости API."""
    sig = HealthSignal(type=SignalType.SEARCH_EXECUTED)
    emit_signal(sig)  # Не должен падать


def test_health_signal_placeholder_exists():
    """HealthSignal/SignalType остаются как deprecated placeholders."""
    assert hasattr(SignalType, "SEARCH_EXECUTED")
    hs = HealthSignal(type=SignalType.INDEX_BUILT)
    assert hs is not None
