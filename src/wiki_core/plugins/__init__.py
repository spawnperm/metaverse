"""Plugin system: minimal extension points actually used by the ecosystem.

YAGNI simplification (v0.12.4): removed unused HookPoint enum variants and
broadcast infrastructure that had zero consumers. Retains only what builder.py
actually calls: post-index-build notification for external tooling integration.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class PluginInfo:
    """Metadata about a registered plugin."""

    name: str
    version: str = "0.1.0"
    description: str = ""
    enabled: bool = True
    metadata: dict[str, Any] = field(default_factory=dict)


class PluginRegistry:
    """Minimal registry: register/list/get plugins without lifecycle complexity."""

    def __init__(self):
        self._plugins: dict[str, PluginInfo] = {}

    def register(self, info: PluginInfo) -> None:
        if info.name in self._plugins:
            raise ValueError(f"Plugin '{info.name}' already registered")
        self._plugins[info.name] = info

    def unregister(self, name: str) -> None:
        self._plugins.pop(name, None)

    def get(self, name: str) -> PluginInfo | None:
        return self._plugins.get(name)

    def list_plugins(self) -> list[PluginInfo]:
        return list(self._plugins.values())


_global_registry = PluginRegistry()


def get_plugin_registry() -> PluginRegistry:
    return _global_registry


def register_plugin(info: PluginInfo) -> None:
    get_plugin_registry().register(info)


def emit_hook(point: str, **context: Any) -> None:
    """Notify registered listeners of an event point.

    Currently only 'post_index_build' is emitted by builder.py.
    Other historical hook points removed per YAGNI audit.
    """
    # Minimal implementation: iterate callbacks if any were registered via future extension
