"""Тесты модуля здоровья."""
from pathlib import Path

from wiki_core.health.checker import check_all, check_wiki, check_api_key, check_configs


def test_check_wiki_missing_dir(tmp_path):
    c = check_wiki(tmp_path / "nonexistent")
    assert not c.ok
    assert c.severity == "critical"


def test_check_wiki_with_content(tmp_path):
    (tmp_path / "a.md").write_text("# Test", encoding="utf-8")
    c = check_wiki(tmp_path)
    assert c.ok
    assert "1 записей" in c.detail or "запис" in c.detail


def test_check_wiki_warns_no_index(tmp_path):
    (tmp_path / "a.md").write_text("# Test", encoding="utf-8")
    c = check_wiki(tmp_path)
    assert c.ok and c.severity == "warn"  # индекс не построен = warning


def test_check_api_key_unset(monkeypatch):
    monkeypatch.delenv("ROUTERAI_API_KEY", raising=False)
    c = check_api_key()
    assert not c.ok
    assert c.severity == "warn"


def test_check_api_key_set(monkeypatch):
    monkeypatch.setenv("ROUTERAI_API_KEY", "sk-test123456789")
    c = check_api_key()
    assert c.ok
    assert "***" in c.detail  # маскирован


def test_check_configs_detects_literal_key(tmp_path):
    cfg = tmp_path / "bad.json"
    cfg.write_text('{"apiKey": "sk-' + "x"*30 + '"}', encoding="utf-8")
    c = check_configs(tmp_path)
    assert not c.ok
    assert c.severity == "critical"


def test_check_configs_clean(tmp_path):
    cfg = tmp_path / "good.yml"
    cfg.write_text("apiKeyEnv: ROUTERAI_API_KEY\nbaseURL: https://x", encoding="utf-8")
    c = check_configs(tmp_path)
    assert c.ok


def test_check_all_returns_report(tmp_path):
    report = check_all(wiki_root=tmp_path, configs_dir=tmp_path)
    assert len(report.checks) >= 4
    assert isinstance(report.healthy, bool)
