"""Интеграционный тест: observability + metrics + plugins единый цикл."""

from wiki_core.metrics import get_metrics, reset_metrics
from wiki_core.observability import (
    HealthSignal,
    SignalType,
    emit_signal,
    register_listener,
    trace_operation,
)
from wiki_core.observability.signals import _listeners


def test_traced_search_increments_metrics_and_emits_signals():
    """Полный цикл: traced operation → metric counter → signal broadcast."""
    reset_metrics()
    signals_received = []

    def listener(sig):
        signals_received.append(sig.type)

    register_listener(listener)

    try:
        with trace_operation("integration_test", query="demo"):
            get_metrics().increment("search_calls")
            emit_signal(
                HealthSignal(type=SignalType.SEARCH_EXECUTED, timestamp=0.0, payload={"q": "demo"})
            )

        assert get_metrics().get_counter("search_calls") == 1
        assert SignalType.SEARCH_EXECUTED in signals_received
    finally:
        _listeners.clear()
        reset_metrics()


def test_trace_nesting_with_plugin_hooks():
    """Вложенные traces имитируют plugin hook execution hierarchy."""
    with trace_operation("agent_task") as root:
        with trace_operation("plugin_hook_pre") as pre:
            with trace_operation("core_logic") as core:
                pass
            with trace_operation("plugin_hook_post") as post:
                pass

        # Root должен видеть всех детей hierarchically
        child_names = {c.operation for c in root.children}
        assert "plugin_hook_pre" in child_names
        pre_children = next(c for c in root.children if c.operation == "plugin_hook_pre")
        assert any(c.operation == "core_logic" for c in pre_children.children)
