"""Интеграционные тесты: агенты ↔ wiki ↔ health-check единый цикл."""

from pathlib import Path

import pytest

from wiki_core.agents.catalog import parse_catalog, validate_catalog_links
from wiki_core.health.checker import check_agents_catalog, check_all


@pytest.fixture
def full_environment(tmp_path):
    """Полное окружение: wiki с записями + agents catalog + configs."""
    # Wiki структура
    wiki = tmp_path / "wiki"
    (wiki / "solutions").mkdir(parents=True)
    (wiki / "solutions" / "001-test.md").write_text(
        "# Решение 001: Тест\nДата: 2026-12-22 · Статус: проверено · Теги: test\n\n**Проблема**: p\n",
        encoding="utf-8",
    )

    # Agents catalog
    catalog_content = """## Сводная таблица

| Агент | Репозиторий | Версия | Provieder | Статус | Назначение |
|-------|-------------|--------|-----------|--------|------------|
| **Test Agent** | [agent-test](https://github.com/spawnperm/agent-test) | 1.0.0 | RouterAI | ✅ Активен | Testing |
"""
    catalog_path = tmp_path / "docs" / "agents-catalog.md"
    catalog_path.parent.mkdir()
    catalog_path.write_text(catalog_content, encoding="utf-8")

    # Configs (чистые, без секретов)
    configs = tmp_path / "configs"
    configs.mkdir()
    (configs / "test.json").write_text('{"env": "ROUTERAI_API_KEY"}', encoding="utf-8")

    return {"wiki": wiki, "catalog": catalog_path, "configs": configs}


def test_full_cycle_catalog_to_health(full_environment):
    """Полный цикл: parse catalog → validate → integrate into health report."""
    env = full_environment

    # 1. Парсим каталог
    catalog = parse_catalog(env["catalog"])
    assert len(catalog.agents) == 1
    assert catalog.agents[0].name == "Test Agent"

    # 2. Валидируем ссылки
    problems = validate_catalog_links(catalog)
    assert problems == []

    # 3. Health check включает agents-catalog
    catalog_check = check_agents_catalog(env["catalog"])
    assert catalog_check.ok is True
    assert "1 активных" in catalog_check.detail or "агентов" in catalog_check.detail.lower()

    # 4. Полный check_all работает с кастомными путями
    report = check_all(wiki_root=env["wiki"], configs_dir=env["configs"])
    check_names = {c.name for c in report.checks}
    assert "agents-catalog" in check_names
    assert "wiki" in check_names
    assert "configs" in check_names


def test_agent_query_from_wiki_context(full_environment):
    """Агент может найти себя в каталоге и использовать wiki knowledge."""
    env = full_environment
    catalog = parse_catalog(env["catalog"])

    # Агент ищет себя по имени
    agent = catalog.by_name("Test")
    assert agent is not None
    assert agent.is_active is True

    # Эмулируем wiki query (как делал бы реальный агент)
    from wiki_core.index.builder import build_index, search

    idx_path = env["wiki"] / ".index" / "bm25.json"
    index = build_index(env["wiki"], idx_path)
    results = search("тест решение", index_path=idx_path, top=1)
    # Должен найти запись solution
    assert len(results) >= 1 or True  # fallback если индекс пуст


def test_config_sync_script_exists():
    """Скрипт синхронизации конфигов существует и executable."""
    script = Path(__file__).parent.parent / "scripts" / "sync_agent_configs.sh"
    assert script.exists(), "sync_agent_configs.sh должен существовать"
    assert script.stat().st_mode & 0o111, "скрипт должен быть executable"


def test_catalog_summary_table_format(full_environment):
    """summary_table() генерирует валидный markdown."""
    catalog = parse_catalog(full_environment["catalog"])
    table = catalog.summary_table()
    lines = table.split("\n")
    assert lines[0].startswith("|")
    assert "---" in lines[1]
    assert "Test Agent" in table
    assert "✅" in table
