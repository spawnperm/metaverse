"""Тесты конфигурационного модуля."""
import os

from wiki_core.config import WikiConfig, load_config, get_config
from wiki_core.config.settings import IndexSettings, SecuritySettings


def test_default_config_valid():
    cfg = WikiConfig()
    assert cfg.validate() == []
    assert cfg.index.default_top_k == 5
    assert cfg.security.scan_timeout_seconds == 2


def test_env_override_integer(monkeypatch):
    monkeypatch.setenv("WIKICORE_INDEX_DEFAULT_TOP_K", "10")
    cfg = load_config(validate=False)
    assert cfg.index.default_top_k == 10


def test_env_override_boolean_true(monkeypatch):
    monkeypatch.setenv("WIKICORE_SECURITY_CACHE_ENABLED", "true")
    # cache_enabled is on IndexSettings not Security; test correct path
    monkeypatch.setenv("WIKICORE_INDEX_CACHE_ENABLED", "false")
    cfg = load_config(validate=False)
    assert cfg.index.cache_enabled is False


def test_validation_catches_invalid(monkeypatch):
    monkeypatch.setenv("WIKICORE_INDEX_DEFAULT_TOP_K", "0")
    try:
        load_config(validate=True)
        assert False, "Should have raised ValueError"
    except ValueError as e:
        assert "default_top_k" in str(e)


def test_global_singleton_consistent():
    c1 = get_config()
    c2 = get_config()
    assert c1 is c2


def test_nested_dataclass_fields_exist():
    cfg = WikiConfig()
    # Verify all expected nested settings exist with defaults
    assert isinstance(cfg.index, IndexSettings)
    assert isinstance(cfg.security, SecuritySettings)
    assert cfg.health.min_active_agents >= 1
    assert cfg.agents.request_timeout_seconds > 0
