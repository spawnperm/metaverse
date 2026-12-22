"""Тесты всех CLI entry points (покрытие cli/* модулей которые имели 0%)."""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent


def _run(module: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-m", module, *args], capture_output=True, text=True, cwd=str(ROOT)
    )


class TestWikiIndexCLI:
    def test_help_exits_zero(self):
        r = _run("wiki_core.cli.index", "--help")
        assert r.returncode == 0 and "usage" in r.stdout.lower()

    def test_index_builds_on_real_wiki(self):
        """Индексация реальной wiki/ из репозитория создаёт BM25 файл."""
        out = ROOT / ".test-index.json"
        try:
            r = _run("wiki_core.cli.index", "wiki", "--index-path", str(out))
            assert r.returncode == 0, r.stderr[:300]
            assert out.exists(), "индекс не создан"
            data = json.loads(out.read_text())
            assert len(data.get("chunks", [])) > 0
        finally:
            out.unlink(missing_ok=True)


class TestWikiSearchCLI:
    def test_missing_index_graceful_exit_1(self, tmp_path):
        r = _run("wiki_core.cli.search", "test", "--index-path", str(tmp_path / "nope.json"))
        assert r.returncode == 1

    def test_search_finds_content_json_mode(self):
        out = ROOT / ".test-search-index.json"
        try:
            _run("wiki_core.cli.index", "wiki", "--index-path", str(out))
            r = _run("wiki_core.cli.search", "BM25", "--index-path", str(out), "--json")
            assert r.returncode == 0
            data = json.loads(r.stdout)
            assert isinstance(data, list)
        finally:
            out.unlink(missing_ok=True)


class TestWikiRetroCLI:
    def test_retro_on_real_solutions(self):
        r = _run("wiki_core.cli.retro", "wiki/solutions")
        # exit 0 = чисто, 1 = есть проблемы; оба валидны для реальных данных
        assert r.returncode in (0, 1)
        assert "РЕТРОСПЕКТИВА" in r.stdout or "Ретроспектива" in r.stdout or "Записей" in r.stdout

    def test_retro_quiet_mode_no_output(self, tmp_path):
        (tmp_path / "clean.md").write_text(
            "# Решение 001: T\nДата: 2026-12-22 · Статус: проверено · Теги: x\n", encoding="utf-8"
        )
        r = _run("wiki_core.cli.retro", str(tmp_path), "--quiet")
        assert r.returncode == 0 and r.stdout.strip() == ""


class TestWikiHealthCLI:
    def test_health_json_contract(self):
        r = _run("wiki_core.cli.health", "--json")
        assert r.returncode in (0, 1)
        data = json.loads(r.stdout)
        assert "healthy" in data and "checks" in data
        check_names = {c["name"] for c in data["checks"]}
        assert {"package", "wiki", "configs"} <= check_names

    def test_health_with_custom_paths(self):
        r = _run("wiki_core.cli.health", "--wiki-root", "wiki", "--configs", "configs", "--json")
        data = json.loads(r.stdout)
        # configs проверка должна найти наши конфиги
        configs_check = next(c for c in data["checks"] if c["name"] == "configs")
        assert configs_check["ok"] is True


class TestWikiImportCLI:
    def test_unknown_agent_exit_2(self):
        r = _run("wiki_core.cli.import_sessions", "--agent", "nonexistent-xyz")
        assert r.returncode == 2  # argparse invalid choice

    def test_known_agent_dry_completes(self, tmp_path):
        drafts = tmp_path / "drafts"
        drafts.mkdir()
        r = _run(
            "wiki_core.cli.import_sessions",
            "--agent",
            "pi",
            "--max-files",
            "1",
            "--drafts-dir",
            str(drafts),
        )
        assert r.returncode == 0


class TestCLIMetricsIntegration:
    def test_cli_command_increments_metrics(self):
        """cli_command decorator регистрирует вызов в metrics registry."""
        from wiki_core.metrics import get_metrics, reset_metrics

        reset_metrics()
        # Вызываем main через subprocess не можем проверить in-process counter,
        # но можем проверить что decorator присутствует и работает
        from wiki_core.cli import cli_command

        calls_before = get_metrics().get_counter("cli_test_cmd_calls")

        @cli_command("test_cmd")
        def dummy_main():
            return 0

        dummy_main()
        assert get_metrics().get_counter("cli_test_cmd_calls") == calls_before + 1
        reset_metrics()


class TestHealthCLICheck:
    def test_health_includes_cli_availability(self):
        """check_all включает новый cli-availability check."""
        from wiki_core.health.checker import check_all

        report = check_all(wiki_root=ROOT / "wiki", configs_dir=ROOT / "configs")
        names = {c.name for c in report.checks}
        assert "cli-availability" in names
        cli_check = next(c for c in report.checks if c.name == "cli-availability")
        assert cli_check.ok is True
        assert "6 CLI" in cli_check.detail or "импортируются" in cli_check.detail
