"""Smoke test: установка пакета + работоспособность всех CLI entry points."""

import subprocess
import sys

CLI_COMMANDS = [
    ("wiki_core.cli.index", ["--help"]),
    ("wiki_core.cli.search", ["--help"]),
    ("wiki_core.cli.retro", ["--help"]),
    ("wiki_core.cli.import_sessions", ["--help"]),
    ("wiki_core.cli.health", ["--help"]),
    ("wiki_core.cli.agents", ["--help"]),
]


def test_all_cli_modules_importable():
    """Каждый CLI модуль импортируется без ошибок."""
    for module, args in CLI_COMMANDS:
        r = subprocess.run(
            [sys.executable, "-m", module, *args], capture_output=True, text=True, check=False
        )
        assert r.returncode == 0, f"{module} --help failed: {r.stderr[:200]}"


def test_wiki_health_runs_clean():
    """wiki-health завершается с понятным кодом (0 healthy / 1 degraded)."""
    r = subprocess.run(
        [sys.executable, "-m", "wiki_core.cli.health", "--json"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert r.returncode in (0, 1), f"Unexpected exit code: {r.returncode}"
    import json

    data = json.loads(r.stdout)
    assert "healthy" in data and "checks" in data


def test_wiki_agents_list_returns_valid_json():
    r = subprocess.run(
        [sys.executable, "-m", "wiki_core.cli.agents", "list", "--json"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert r.returncode == 0
    import json

    data = json.loads(r.stdout)
    assert isinstance(data, list)
    assert len(data) >= 5  # минимум 5 агентов из каталога
