"""Plugin system for wiki-core extensibility.

Allows adding custom indexers, scanners, reporters without modifying core modules.
Plugins are discovered via entry_points or explicit registration.
"""
from .registry import PluginRegistry, get_plugin_registry, register_plugin
from .hooks import HookPoint, emit_hook

__all__ = ["PluginRegistry", "get_plugin_registry", "register_plugin", "HookPoint", "emit_hook"]
