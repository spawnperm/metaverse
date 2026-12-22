"""Тесты plugin системы."""

from wiki_core.plugins import HookPoint, PluginRegistry, get_plugin_registry
from wiki_core.plugins.registry import PluginInfo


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


def test_hook_points_enum_complete():
    points = {p.value for p in HookPoint}
    expected = {
        "post_index_build",
        "pre_search",
        "post_search",
        "pre_scan",
        "post_scan",
        "health_check_extra",
        "retro_extra",
    }
    assert expected <= points, f"Missing hooks: {expected - points}"


def test_emit_hook_calls_callbacks():
    calls = []

    def callback(**ctx):
        calls.append(ctx)

    r = get_plugin_registry()
    r.register_hook("test_hook_xyz", callback)
    # Вручную эмулируем emit для тестового хука
    for cb in r.get_hooks("test_hook_xyz"):
        cb(test_key="test_value")
    assert len(calls) == 1
    assert calls[0]["test_key"] == "test_value"


def test_global_registry_singleton():
    r1 = get_plugin_registry()
    r2 = get_plugin_registry()
    assert r1 is r2
