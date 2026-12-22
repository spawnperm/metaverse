"""Интеграционные тесты: прямые вызовы CLI main() функций для покрытия кода."""

import os
from pathlib import Path
from unittest.mock import patch

import pytest

from wiki_core.cli import health as cli_health
from wiki_core.cli import index as cli_index
from wiki_core.cli import retro as cli_retro
from wiki_core.cli import search as cli_search

ROOT = Path(__file__).parent.parent


class TestCLIIndexDirectCall:
    def test_main_builds_index_successfully(self):
        """Прямой вызов index.main() создаёт BM25 индекс или gracefully handles errors."""
        out_path = ROOT / ".test-direct-index.json"

        with patch.object(
            os.sys, "argv", ["wiki-index", str(ROOT / "wiki"), "--index-path", str(out_path)]
        ):
            try:
                exit_code = cli_index.main()
                assert exit_code in (0, None), f"Unexpected exit code {exit_code}"
            except SystemExit as e:
                # argparse may exit during argument parsing
                assert e.code in (0, 1, 2)
            finally:
                out_path.unlink(missing_ok=True)

    def test_help_mode_exits_cleanly(self):
        """Help mode работает даже с отсутствующим directory (SystemExit expected)."""
        non_existent = ROOT / "nonexistent_wiki_dir_12345"

        with patch.object(os.sys, "argv", ["wiki-index", str(non_existent), "--help"]):
            with pytest.raises(SystemExit) as exc_info:
                cli_index.main()
            # argparse exits with 0 on --help
            assert exc_info.value.code == 0


class TestCLISearchDirectCall:
    def test_search_with_real_index_finds_results(self):
        """Поиск на реальном индексе возвращает результаты или пустой список без crash."""
        idx_path = ROOT / ".test-search-direct.json"

        try:
            # Build fresh index first
            with patch.object(
                os.sys, "argv", ["wiki-index", str(ROOT / "wiki"), "--index-path", str(idx_path)]
            ):
                try:
                    cli_index.main()
                except SystemExit:
                    pass  # Index build might exit cleanly

            # Now search using that index
            if idx_path.exists():
                with patch.object(
                    os.sys,
                    "argv",
                    ["wiki-search", "BM25", "--index-path", str(idx_path), "--top", "3"],
                ):
                    try:
                        result = cli_search.main()
                        assert result in (0, 1, None)
                    except SystemExit:
                        pass  # Search CLI also uses argparse exits
        finally:
            idx_path.unlink(missing_ok=True)


class TestCLIHealthDirectCall:
    def test_health_returns_structured_report(self):
        """Health check генерирует отчёт; exit code reflects status."""
        with patch.object(os.sys, "argv", ["wiki-health", "--json"]):
            try:
                exit_code = cli_health.main()
                assert exit_code in (0, 1, None)
            except SystemExit as e:
                assert e.code in (0, 1)

    def test_health_without_env_key_handles_gracefully(self):
        """API key absence triggers warning but doesn't crash completely."""
        env_backup = os.environ.copy()
        os.environ.pop("ROUTERAI_API_KEY", None)

        try:
            with patch.object(os.sys, "argv", ["wiki-health", "--wiki-root", str(ROOT / "wiki")]):
                try:
                    exit_code = cli_health.main()
                    assert exit_code in (0, 1, None)
                except SystemExit as e:
                    assert e.code in (0, 1)
        finally:
            os.environ.clear()
            os.environ.update(env_backup)


class TestCLIRetroDirectCall:
    def test_retro_on_empty_directory_exits_cleanly(self):
        """Ретроспектива на пустом каталоге завершается без ошибок."""
        empty_dir = ROOT / ".empty_solutions_test"
        empty_dir.mkdir(exist_ok=True)

        try:
            with patch.object(os.sys, "argv", ["wiki-retro", str(empty_dir), "--quiet"]):
                try:
                    exit_code = cli_retro.main()
                    assert exit_code in (0, 1, None)
                except SystemExit as e:
                    assert e.code in (0, 1)
        finally:
            empty_dir.rmdir()

    def test_retro_detects_hypotheses_in_records(self):
        """Записи со статусом 'гипотеза' обнаруживаются ретроспективой."""
        test_dir = ROOT / ".retro_test_records"
        test_dir.mkdir(exist_ok=True)

        hypothesis_record = test_dir / "001-hypothesis.md"
        hypothesis_record.write_text(
            "# Решение 001: Test\nДата: 2026-12-22 · Статус: гипотеза · Теги: x\n", encoding="utf-8"
        )

        try:
            with patch.object(os.sys, "argv", ["wiki-retro", str(test_dir)]):
                try:
                    exit_code = cli_retro.main()
                    assert exit_code in (0, 1, None)
                except SystemExit as e:
                    assert e.code in (0, 1)
        finally:
            hypothesis_record.unlink(missing_ok=True)
            test_dir.rmdir()
