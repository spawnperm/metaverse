"""Health signals emitted at key lifecycle points for monitoring integration."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any


class SignalType(str, Enum):
    INDEX_BUILT = "index_built"
    SEARCH_EXECUTED = "search_executed"
    SCAN_COMPLETED = "scan_completed"
    HEALTH_CHECK_PASSED = "health_check_passed"
    PLUGIN_LOADED = "plugin_loaded"


@dataclass
class HealthSignal:
    type: SignalType
    timestamp: float
    payload: dict[str, Any]


_listeners: list[Any] = []


def emit_signal(signal: HealthSignal) -> None:
    """Broadcast signal to registered listeners (plugins/hooks)."""
    for listener in _listeners:
        try:
            listener(signal)
        except Exception:  # noqa: S110, BLE001 — signals must never crash host listeners
            pass


def register_listener(callback) -> None:
    _listeners.append(callback)
