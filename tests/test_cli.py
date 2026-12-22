"""Интеграционные тесты CLI: полный цикл index→search→retro."""

import json
import subprocess
import sys

import pytest


def _run(module_args, cwd=None):
    return subprocess.run(
        [sys.executable, "-m"] + module_args, capture_output=True, text=True, cwd=cwd, check=False
    )


@pytest.fixture
def wiki_tree(tmp_path):
    """Мини-wiki с одной записью решения."""
    sol = tmp_path / "solutions"
    sol.mkdir()
    from datetime import date as _d

    (sol / "001-test.md").write_text(
        f"# Решение 001: Тестовая запись\nДата: {_d.today().isoformat()} · Статус: проверено · Теги: test\n\n"
        "**Проблема**: тестовая проблема\n**Решение**: тестовое решение Kroki\n",
        encoding="utf-8",
    )
    return tmp_path


def test_index_then_search(wiki_tree, tmp_path):
    idx_path = tmp_path / "idx.json"
    r = _run(["wiki_core.cli.index", str(wiki_tree), "--index-path", str(idx_path)])
    assert r.returncode == 0
    assert "OK" in r.stdout or "chunks" in r.stdout.lower()

    r2 = _run(["wiki_core.cli.search", "kroki", "--index-path", str(idx_path), "--top", "1"])
    assert r2.returncode == 0
    assert "kroki" in r2.stdout.lower() or "решение" in r2.stdout.lower()


def test_search_missing_index_fails_gracefully(tmp_path):
    r = _run(["wiki_core.cli.search", "что угодно", "--index-path", str(tmp_path / "nope.json")])
    assert r.returncode == 1
    assert "Ошибка" in r.stderr or "Error" in r.stderr.lower() or "не найден" in r.stdout.lower()


def test_search_json_mode(wiki_tree, tmp_path):
    idx_path = tmp_path / "idx.json"
    _run(["wiki_core.cli.index", str(wiki_tree), "--index-path", str(idx_path)])
    r = _run(["wiki_core.cli.search", "решение", "--index-path", str(idx_path), "--json"])
    assert r.returncode == 0
    data = json.loads(r.stdout)
    assert isinstance(data, list)
    assert all("file" in item and "score" in item for item in data)


def test_retro_clean_directory_exit_0(wiki_tree):
    r = _run(["wiki_core.cli.retro", str(wiki_tree / "solutions"), "--quiet"])
    assert r.returncode == 0


def test_retro_hypothesis_exit_1(wiki_tree):
    (wiki_tree / "solutions" / "002-hyp.md").write_text(
        f"# Решение 002: Гипотеза\nДата: {__import__(chr(100) + chr(97) + chr(116) + chr(101) + chr(116) + chr(105) + chr(109) + chr(101)).date.today().isoformat()} · Статус: гипотеза · Теги: x\n\n**Проблема**: p\n",
        encoding="utf-8",
    )
    r = _run(["wiki_core.cli.retro", str(wiki_tree / "solutions")])
    assert r.returncode == 1
    assert "ГИПОТЕЗА" in r.stdout or "hypothesis" in r.stdout.lower()


def test_retro_save_report(wiki_tree, tmp_path):
    out = tmp_path / "report.txt"
    r = _run(["wiki_core.cli.retro", str(wiki_tree / "solutions"), "--save-report", str(out)])
    assert r.returncode == 0
    assert out.exists()
    assert "РЕТРОСПЕКТИВА" in out.read_text(encoding="utf-8")


def test_import_unknown_agent_exits_2():
    # argparse choices отклоняет неизвестного агента с exit code 2 — корректное поведение CLI
    r = _run(["wiki_core.cli.import_sessions", "--agent", "nonexistent-agent", "--max-files", "1"])
    assert r.returncode == 2
    assert "invalid choice" in r.stderr
