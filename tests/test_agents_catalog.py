"""Тесты модуля каталога агентов."""

from pathlib import Path

import pytest

from wiki_core.agents.catalog import parse_catalog


@pytest.fixture
def sample_catalog(tmp_path):
    """Создаёт тестовый agents-catalog.md с реальной структурой."""
    catalog_content = """# Каталог автономных агентов Unsloth Studio

## Сводная таблица

| Агент | Репозиторий | Версия | Provieder | Статус | Назначение |
|-------|-------------|--------|-----------|--------|------------|
| **Assistant Reference** | [agent-assistant-reference](https://github.com/spawnperm/agent-assistant-reference) | 0.1.0 | stdlib-only | ✅ Активен | Template для новых агентов |
| **DeepSeek Harness (dsh)** | [agent-dsh-deepseek-harness](https://github.com/spawnperm/agent-dsh-deepseek-harness) | 0.3.0-rc.4 | RouterAI | ✅ Активен | Headless coding automation |
| **Pi Coding Agent** | [agent-pi-coding](https://github.com/spawnperm/agent-pi-coding) | 1.11.0 | RouterAI | ✅ Активен | Lightweight TUI/print agent |
| **OpenCode** | [agent-opencode](https://github.com/spawnperm/agent-opencode) | 2.5.1 | RouterAI | ✅ Активен | Multi-model polyglot agent |
| **Hermes (Nous)** | [agent-hermes-nous](https://github.com/spawnperm/agent-hermes-nous) | 0.19.0 | RouterAI | ✅ Активен | Memory-first agent |
| **Deprecated Agent** | [agent-archived-example](https://github.com/spawnperm/agent-archived-example) | 0.0.1 | Legacy | ❌ Не активен | Archived example |

## Архитектурные паттерны
...
"""
    path = tmp_path / "agents-catalog.md"
    path.write_text(catalog_content, encoding="utf-8")
    return path


def test_parse_catalog_finds_all_agents(sample_catalog):
    catalog = parse_catalog(sample_catalog)
    assert len(catalog.agents) == 6
    names = {a.name for a in catalog.agents}
    assert "Assistant Reference" in names
    assert "DeepSeek Harness (dsh)" in names
    assert "Deprecated Agent" in names


def test_agent_info_fields_parsed_correctly(sample_catalog):
    catalog = parse_catalog(sample_catalog)
    dsh = catalog.by_name("dsh")
    assert dsh is not None
    assert dsh.version == "0.3.0-rc.4"
    assert dsh.provider == "RouterAI"
    assert dsh.is_active is True
    assert "agent-dsh-deepseek-harness" in dsh.repo_url


def test_by_name_exact_and_fuzzy(sample_catalog):
    catalog = parse_catalog(sample_catalog)
    # Exact
    exact = catalog.by_name("OpenCode")
    assert exact is not None and exact.name == "OpenCode"
    # Fuzzy (partial match)
    fuzzy = catalog.by_name("hermes")
    assert fuzzy is not None and "Hermes" in fuzzy.name
    # Not found
    missing = catalog.by_name("nonexistent")
    assert missing is None


def test_active_agents_filter(sample_catalog):
    catalog = parse_catalog(sample_catalog)
    active = catalog.active_agents()
    assert len(active) == 5  # все кроме Deprecated
    names = {a.name for a in active}
    assert "Deprecated Agent" not in names


def test_by_provider_filter(sample_catalog):
    catalog = parse_catalog(sample_catalog)
    routerai_agents = catalog.by_provider("routerai")
    assert len(routerai_agents) == 4  # dsh, pi, opencode, hermes
    stdlib_agents = catalog.by_provider("stdlib")
    assert len(stdlib_agents) == 1  # assistant reference


def test_summary_table_markdown_format(sample_catalog):
    catalog = parse_catalog(sample_catalog)
    table = catalog.summary_table()
    lines = table.split("\n")
    assert lines[0].startswith("| Агент")
    assert "---" in lines[1]
    # Все агенты в таблице
    for agent in catalog.agents:
        assert agent.name in table


def test_repo_name_extraction(sample_catalog):
    catalog = parse_catalog(sample_catalog)
    dsh = catalog.by_name("dsh")
    assert dsh.repo_name == "agent-dsh-deepseek-harness"


def test_missing_file_raises():
    with pytest.raises(FileNotFoundError):
        parse_catalog(Path("/nonexistent/path.md"))


def test_real_metaverse_catalog_if_exists():
    """Интеграционный тест: парсит РЕАЛЬНЫЙ каталог если он существует."""
    real_catalog = Path(__file__).parent.parent / "docs" / "agents-catalog.md"
    if not real_catalog.exists():
        pytest.skip("real catalog not available in test environment")

    catalog = parse_catalog(real_catalog)
    assert len(catalog.agents) >= 5  # минимум 5 агентов из реального каталога
    # Все должны быть активными (кроме возможно deprecated)
    active_count = len(catalog.active_agents())
    assert active_count >= 4


def test_validate_catalog_links_clean(sample_catalog):
    from wiki_core.agents.catalog import validate_catalog_links

    catalog = parse_catalog(sample_catalog)
    problems = validate_catalog_links(catalog)
    # В fixture все URL spawnperm/agent-* → чисто
    assert problems == [], f"Неожиданные проблемы: {problems}"


def test_validate_catalog_detects_bad_owner(tmp_path):
    from wiki_core.agents.catalog import validate_catalog_links

    bad_content = """## Сводная таблица

| Агент | Репозиторий | Версия | Provieder | Статус | Назначение |
|-------|-------------|--------|-----------|--------|------------|
| **Bad Agent** | [bad](https://github.com/otheruser/bad-agent) | 0.1 | X | ✅ Активен | desc |
"""
    path = tmp_path / "bad-catalog.md"
    path.write_text(bad_content, encoding="utf-8")
    catalog = parse_catalog(path)
    problems = validate_catalog_links(catalog)
    assert any("owner" in p.lower() for p in problems)


def test_validate_catalog_detects_duplicate_urls(tmp_path):
    from wiki_core.agents.catalog import validate_catalog_links

    dup_content = """## Сводная таблица

| Агент | Репозиторий | Версия | Provieder | Статус | Назначение |
|-------|-------------|--------|-----------|--------|------------|
| **Agent1** | [a1](https://github.com/spawnperm/agent-one) | 0.1 | X | ✅ Активен | d1 |
| **Agent2** | [a2](https://github.com/spawnperm/agent-one) | 0.2 | Y | ✅ Активен | d2 |
"""
    path = tmp_path / "dup-catalog.md"
    path.write_text(dup_content, encoding="utf-8")
    catalog = parse_catalog(path)
    problems = validate_catalog_links(catalog)
    assert any("дубл" in p.lower() for p in problems)


def test_check_repo_availability_invalid_url():
    """Невалидный URL → (False, reason) без исключения."""
    from wiki_core.agents.catalog import check_repo_availability

    ok, msg = check_repo_availability("not-a-url")
    assert ok is False
    assert "невалидный" in msg.lower() or "invalid" in msg.lower()


def test_check_repo_availability_real_github():
    """Online-check на реально существующий репо (integration, может упасть без сети)."""
    import pytest

    from wiki_core.agents.catalog import check_repo_availability

    # spawnperm/metaverse точно существует
    ok, msg = check_repo_availability("https://github.com/spawnperm/metaverse", timeout=10)
    # В CI без сети может быть False из-за network error — это acceptable
    if not ok:
        pytest.skip(f"online check unavailable: {msg}")
    assert ok is True
    assert "200" in msg or "доступен" in msg.lower()


def test_check_all_repos_returns_dict_for_each_agent(sample_catalog):
    from wiki_core.agents.catalog import check_all_repos

    catalog = parse_catalog(sample_catalog)
    results = check_all_repos(catalog, timeout=1)
    assert len(results) == len(catalog.agents)
    for name, (ok, msg) in results.items():  # noqa: PERF102 — need both key+value
        assert isinstance(ok, bool)
        assert isinstance(msg, str)
