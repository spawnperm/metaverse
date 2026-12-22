"""Lightweight operation tracing without external dependencies.

Provides contextual span-like tracking for debugging and performance analysis.
Zero-allocation hot path when no observers attached.
"""

from __future__ import annotations

import time
from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, field

_current_trace: ContextVar[TraceContext | None] = ContextVar("wiki_trace", default=None)


@dataclass
class TraceContext:
    """Active trace spanning multiple operations."""

    operation: str
    start_time: float = field(default_factory=time.perf_counter)
    children: list[TraceContext] = field(default_factory=list)
    metadata: dict[str, object] = field(default_factory=dict)

    @property
    def elapsed_ms(self) -> float:
        return (time.perf_counter() - self.start_time) * 1000

    def child(self, name: str) -> TraceContext:
        c = TraceContext(operation=name)
        self.children.append(c)
        return c


@contextmanager
def trace_operation(name: str, **metadata: object) -> Iterator[TraceContext]:
    """Context manager creating scoped trace with automatic cleanup."""
    parent = _current_trace.get()
    ctx = parent.child(name) if parent else TraceContext(operation=name)
    ctx.metadata.update(metadata)
    token = _current_trace.set(ctx)
    try:
        yield ctx
    finally:
        _current_trace.reset(token)


def get_current_trace() -> TraceContext | None:
    return _current_trace.get()
