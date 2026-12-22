"""Plugin system for wiki-core extensibility.

Allows adding custom indexers, scanners, reporters without modifying core modules.
Plugins are discovered via entry_points or explicit registration.
"""

from .hooks import HookPoint, emit_hook
from .registry import PluginRegistry, get_plugin_registry, register_plugin

__all__ = ["HookPoint", "PluginRegistry", "emit_hook", "get_plugin_registry", "register_plugin"]
