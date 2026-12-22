"""Реестр метрик: thread-safe счётчики операций wiki-core.

Использование:
    from wiki_core.metrics import get_metrics
    m = get_metrics()
    m.increment("search_calls")
    m.record_duration("index_build_ms", 42.5)
    print(m.snapshot())
"""
from __future__ import annotations

import threading
import time
from dataclasses import dataclass, field


@dataclass
class MetricSnapshot:
    """Снимок состояния метрик для сериализации/отчётов."""
    counters: dict[str, int]
    durations: dict[str, list[float]]
    timestamps: dict[str, float]

    def to_dict(self) -> dict:
        return {
            "counters": dict(self.counters),
            "avg_durations": {k: sum(v)/len(v) if v else 0 for k, v in self.durations.items()},
            "total_durations": {k: sum(v) for k, v in self.durations.items()},
        }


class MetricsRegistry:
    """Thread-safe реестр счётчиков и длительностей операций."""

    def __init__(self):
        self._lock = threading.Lock()
        self._counters: dict[str, int] = {}
        self._durations: dict[str, list[float]] = {}
        self._last_updated: dict[str, float] = {}

    def increment(self, name: str, amount: int = 1) -> None:
        with self._lock:
            self._counters[name] = self._counters.get(name, 0) + amount
            self._last_updated[name] = time.time()

    def record_duration(self, name: str, milliseconds: float) -> None:
        with self._lock:
            self._durations.setdefault(name, []).append(milliseconds)
            # Ограничиваем историю последними 100 замерами (memory bound)
            if len(self._durations[name]) > 100:
                self._durations[name] = self._durations[name][-100:]
            self._last_updated[name] = time.time()

    def get_counter(self, name: str) -> int:
        with self._lock:
            return self._counters.get(name, 0)

    def snapshot(self) -> MetricSnapshot:
        with self._lock:
            return MetricSnapshot(
                counters=dict(self._counters),
                durations={k: list(v) for k, v in self._durations.items()},
                timestamps=dict(self._last_updated),
            )

    def reset(self) -> None:
        with self._lock:
            self._counters.clear()
            self._durations.clear()
            self._last_updated.clear()


# Global singleton
_global_registry = MetricsRegistry()


def get_metrics() -> MetricsRegistry:
    """Возвращает глобальный реестр метрик."""
    return _global_registry


def reset_metrics() -> None:
    """Сбрасывает все метрики (для тестов)."""
    _global_registry.reset()
