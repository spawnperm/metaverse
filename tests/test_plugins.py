"""Тесты минимизированного plugin system (post-YAGNI v0.12.4)."""

from wiki_core.plugins import PluginInfo, PluginRegistry, emit_hook, get_plugin_registry


def test_registry_register_and_get():
    r = PluginRegistry()
    info = PluginInfo(name="test", version="1.0", description="Test plugin")
    r.register(info)
    assert r.get("test") is info
    assert len(r.list_plugins()) == 1


def test_registry_duplicate_raises():
    r = PluginRegistry()
    info = PluginInfo(name="dup", version="1.0", description="x")
    r.register(info)
    try:
        r.register(info)
        assert False, "Should have raised"
    except ValueError:
        pass


def test_emit_hook_noop_does_not_crash():
    """emit_hook currently no-op but must not raise."""
    emit_hook("post_index_build", chunks=42)  # Should complete without error


def test_global_registry_singleton():
    r1 = get_plugin_registry()
    r2 = get_plugin_registry()
    assert r1 is r2


def test_unregister_removes_plugin():
    r = PluginRegistry()
    r.register(PluginInfo(name="temp", version="0.1"))
    assert r.get("temp") is not None
    r.unregister("temp")
    assert r.get("temp") is None
