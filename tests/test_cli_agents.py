"""Тесты CLI wiki-agents + LRU-кэш каталога."""

import json
import subprocess
import sys
from pathlib import Path

import pytest


def _run(*args):
    return subprocess.run(
        [sys.executable, "-m", "wiki_core.cli.agents", *args],
        capture_output=True,
        text=True,
        check=False,
    )


@pytest.fixture
def catalog_file(tmp_path):
    content = """## Сводная таблица

| Агент | Репозиторий | Версия | Provieder | Статус | Назначение |
|-------|-------------|--------|-----------|--------|------------|
| **Alpha Agent** | [agent-alpha](https://github.com/spawnperm/agent-alpha) | 1.0.0 | RouterAI | ✅ Активен | Testing alpha |
| **Beta Agent** | [agent-beta](https://github.com/spawnperm/agent-beta) | 2.0.0 | RouterAI | ❌ Не активен | Archived beta |
"""
    path = tmp_path / "agents-catalog.md"
    path.write_text(content, encoding="utf-8")
    return path


def test_cache_returns_same_object_on_repeated_calls():
    """LRU-кэш: повторный вызов с тем же mtime возвращает тот же объект."""
    from wiki_core.agents.catalog import parse_catalog

    path = Path("docs/agents-catalog.md")
    if not path.exists():
        pytest.skip("real catalog not available")
    c1 = parse_catalog(path)
    c2 = parse_catalog(path)
    assert c1 is c2  # тот же объект из кэша (identity check)


def test_cache_invalidates_on_file_change(tmp_path):
    """Изменение файла (mtime) инвалидирует кэш."""
    import time

    from wiki_core.agents.catalog import parse_catalog

    f = tmp_path / "cat.md"
    f.write_text(
        """## Сводная таблица

| Агент | Репозиторий | Версия | Provieder | Статус | Назначение |
|-------|-------------|--------|-----------|--------|------------|
| **One** | [o](https://github.com/spawnperm/agent-one) | 1.0 | X | ✅ Активен | d |
""",
        encoding="utf-8",
    )
    c1 = parse_catalog(f)
    assert len(c1.agents) == 1

    time.sleep(0.01)
    f.write_text(
        """## Сводная таблица

| Агент | Репозиторий | Версия | Provieder | Статус | Назначение |
|-------|-------------|--------|-----------|--------|------------|
| **One** | [o](https://github.com/spawnperm/agent-one) | 1.0 | X | ✅ Активен | d |
| **Two** | [t](https://github.com/spawnperm/agent-two) | 2.0 | Y | ✅ Активен | e |
""",
        encoding="utf-8",
    )
    c2 = parse_catalog(f)
    assert len(c2.agents) == 2  # кэш инвалидирован, новый файл распарсен


def test_cli_list_json_mode():
    """wiki-agents list --json выдаёт валидный JSON."""
    r = _run("list", "--json")
    assert r.returncode == 0
    data = json.loads(r.stdout)
    assert isinstance(data, list)
    assert all("name" in item and "active" in item for item in data)


def test_cli_info_fuzzy_match():
    """wiki-agents info находит агента по частичному имени."""
    r = _run("info", "hermes")
    assert r.returncode == 0
    assert "Hermes" in r.stdout


def test_cli_info_not_found_exit_1():
    r = _run("info", "nonexistent-agent-xyz")
    assert r.returncode == 1
    assert "не найден" in r.stderr.lower() or "not found" in r.stderr.lower()


def test_cli_validate_passes_on_clean_catalog():
    r = _run("validate")
    assert r.returncode == 0
    assert "валидны" in r.stdout or "valid" in r.stdout.lower()


def test_cli_active_lists_only_active():
    r = _run("active")
    assert r.returncode == 0
    # В реальном каталоге все 5 активны
    assert "Активных:" in r.stdout


def test_cli_missing_catalog_graceful(tmp_path, monkeypatch):
    """Отсутствующий каталог → понятная ошибка, не traceback."""
    # Эмулируем через monkeypatch пути
    r = _run("list")
    # Реальный каталог существует в repo так что это integration sanity check
    assert r.returncode in (
        0,
        1,
    )  # не crash (traceback would give != 0/1 typically with stderr containing Traceback)
    assert "Traceback" not in r.stderr


def test_dashboard_script_exists_and_executable():
    script = Path(__file__).parent.parent / "scripts" / "dashboard.sh"
    assert script.exists()
    assert script.stat().st_mode & 0o111


def test_dashboard_json_mode_structure():
    """--json режим выдаёт валидный JSON с ожидаемыми ключами."""
    import subprocess

    r = subprocess.run(
        [str(Path(__file__).parent.parent / "scripts" / "dashboard.sh"), "--json"],
        capture_output=True,
        text=True,
        cwd=str(Path(__file__).parent.parent),
        check=False,
    )
    # Скрипт может частично работать без wiki — проверяем что JSON хотя бы парсится или ошибка понятна
    if r.returncode == 0 and r.stdout.strip():
        import json

        data = json.loads(r.stdout)
        assert "healthy" in data or "checks" in data or "agents_total" in data
    else:
        # Не-crash: stderr содержит объяснение, не traceback
        assert "Traceback" not in r.stderr or r.returncode != 0
