"""Hook points for plugin extension at key lifecycle moments."""
from __future__ import annotations

from enum import Enum
from typing import Any

from .registry import get_plugin_registry


class HookPoint(str, Enum):
    """Predefined hook points where plugins can attach."""
    POST_INDEX_BUILD = "post_index_build"       # After BM25 index built
    PRE_SEARCH = "pre_search"                   # Before search executes
    POST_SEARCH = "post_search"                 # After results returned
    PRE_SCAN = "pre_scan"                       # Before secret scan starts
    POST_SCAN = "post_scan"                     # After scan completes
    HEALTH_CHECK_EXTRA = "health_check_extra"   # Add custom health checks
    RETRO_EXTRA = "retro_extra"                 # Add custom retro analysis


def emit_hook(point: HookPoint, **context: Any) -> None:
    """Emit a hook point, calling all registered callbacks."""
    registry = get_plugin_registry()
    for callback in registry.get_hooks(point.value):
        try:
            callback(**context)
        except Exception:
            pass  # Plugins should not crash the host; log instead in production
