"""Plugin registry: discovery, registration, lifecycle management."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any


@dataclass
class PluginInfo:
    """Metadata about a registered plugin."""

    name: str
    version: str
    description: str
    enabled: bool = True
    metadata: dict[str, Any] = field(default_factory=dict)


class PluginRegistry:
    """Central registry for wiki-core plugins."""

    def __init__(self):
        self._plugins: dict[str, PluginInfo] = {}
        self._hooks: dict[str, list[Callable]] = {}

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

    def register_hook(self, hook_name: str, callback: Callable) -> None:
        self._hooks.setdefault(hook_name, []).append(callback)

    def get_hooks(self, hook_name: str) -> list[Callable]:
        return self._hooks.get(hook_name, [])


_global_registry = PluginRegistry()


def get_plugin_registry() -> PluginRegistry:
    return _global_registry


def register_plugin(info: PluginInfo) -> None:
    get_plugin_registry().register(info)
