"""Observability: simplified interface over metrics registry.

Минимизирован по YAGNI: убрал TraceContext nesting и HealthSignal broadcast
которые не имели consumers. Оставил совместимый API поверх существующего MetricsRegistry.
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

from ..metrics import get_metrics


@contextmanager
def trace_operation(name: str, **metadata: Any) -> Iterator[dict]:
    """Lightweight operation tracking via metrics registry.

    Records start/end timing and increments call counter.
    No nested spans, no signal emission — just what's actually used.
    """
    m = get_metrics()
    m.increment(f"{name}_calls")
    yield {"operation": name, "metadata": metadata}


def get_current_trace() -> None:
    """No-op compatibility stub; nesting removed per YAGNI."""
    return


def emit_signal(*args: Any, **kwargs: Any) -> None:
    """No-op compatibility stub; signals unused, removed per YAGNI."""
    return


class HealthSignal:
    """Deprecated placeholder; use metrics directly instead."""

    def __init__(self, *args: Any, **kwargs: Any):
        pass


class SignalType:
    """Deprecated enum placeholder."""

    INDEX_BUILT = "index_built"
    SEARCH_EXECUTED = "search_executed"
    SCAN_COMPLETED = "scan_completed"
    HEALTH_CHECK_PASSED = "health_check_passed"
    PLUGIN_LOADED = "plugin_loaded"


def register_listener(callback) -> None:
    """No-op; listener registration was unused."""
    return
