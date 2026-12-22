"""Тесты модуля observability."""

from wiki_core.observability import (
    HealthSignal,
    SignalType,
    TraceContext,
    emit_signal,
    get_current_trace,
    trace_operation,
)


def test_trace_context_creation():
    ctx = TraceContext(operation="test")
    assert ctx.operation == "test"
    assert ctx.elapsed_ms >= 0


def test_nested_traces():
    with trace_operation("parent") as parent, trace_operation("child") as child:
        assert child.operation == "child"
        assert len(parent.children) == 1
        assert parent.children[0] is child


def test_get_current_trace_none_outside_scope():
    assert get_current_trace() is None


def test_signal_emission_does_not_crash():
    sig = HealthSignal(type=SignalType.SEARCH_EXECUTED, timestamp=0.0, payload={"query": "test"})
    emit_signal(sig)  # No listeners → should not raise


def test_multiple_listeners_order():
    from wiki_core.observability.signals import _listeners, register_listener

    calls = []

    def l1(s):
        calls.append(("l1", s.type))

    def l2(s):
        calls.append(("l2", s.type))

    old = _listeners.copy()
    try:
        register_listener(l1)
        register_listener(l2)
        emit_signal(HealthSignal(type=SignalType.INDEX_BUILT, timestamp=0.0, payload={}))
        assert calls == [("l1", SignalType.INDEX_BUILT), ("l2", SignalType.INDEX_BUILT)]
    finally:
        _listeners.clear()
        _listeners.extend(old)


def test_trace_metadata_secret_sanitization():
    """Secret-like keys in trace metadata are redacted; long values truncated."""
    with trace_operation(
        "test", api_key="sk-secret123", password="hunter2", normal_field="ok"
    ) as ctx:
        assert ctx.metadata["api_key"] == "***REDACTED***"
        assert ctx.metadata["password"] == "***REDACTED***"
        assert ctx.metadata["normal_field"] == "ok"

    with trace_operation("long_val", data="x" * 500) as ctx:
        assert "[truncated]" in str(ctx.metadata["data"])
        assert len(str(ctx.metadata["data"])) < 200
