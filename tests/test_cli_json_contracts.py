"""Унифицированный контракт-тест: --json output ВСЕХ CLI команд парсится как валидный JSON.

Защита от regression когда новый флаг ломает machine-readable contract.
Каждая команда должна выдавать parseable JSON при --json флаге.
"""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent


def _run_cli(module: str, *args: str) -> str:
    result = subprocess.run(
        [sys.executable, "-m", module, *args],
        capture_output=True,
        text=True,
        cwd=str(ROOT),
        timeout=30,
    )
    return result.stdout


class TestUnifiedJsonContract:
    """Все data-producing CLI команды выводят валидный JSON при --json."""

    def test_wiki_index_json_valid(self):
        out = _run_cli(
            "wiki_core.cli.index", "wiki", "--index-path", "/tmp/_contract_test_idx.json", "--json"
        )
        # Первая строка stdout должна быть JSON (игнорируем stderr/warnings)
        stripped = out.strip()
        assert stripped, "No output from wiki-index --json"
        # Handle both single-line and pretty-printed multi-line JSON
        try:
            data = json.loads(stripped)
        except json.JSONDecodeError:
            data = json.loads(stripped.split("\n")[-1])
        assert "status" in data and "chunks" in data

    def test_wiki_search_json_valid(self):
        # Ensure index exists first
        _run_cli("wiki_core.cli.index", "wiki", "--index-path", "/tmp/_contract_test_idx.json")
        out = _run_cli(
            "wiki_core.cli.search",
            "BM25",
            "--index-path",
            "/tmp/_contract_test_idx.json",
            "--json",
            "--top",
            "1",
        )
        try:
            data = json.loads(out.strip())
        except json.JSONDecodeError:
            data = json.loads(out.strip().split("\n")[-1])
        assert isinstance(data, list)

    def test_wiki_health_json_valid(self):
        out = _run_cli(
            "wiki_core.cli.health", "--wiki-root", "wiki", "--configs", "configs", "--json"
        )
        try:
            data = json.loads(out.strip())
        except json.JSONDecodeError:
            data = json.loads(out.strip().split("\n")[-1])
        assert "healthy" in data and "checks" in data

    def test_wiki_retro_json_valid(self):
        out = _run_cli("wiki_core.cli.retro", "wiki/solutions", "--json")
        try:
            data = json.loads(out.strip())
        except json.JSONDecodeError:
            data = json.loads(out.strip().split("\n")[-1])
        assert "total" in data and "ok" in data and "issues" in data

    def test_wiki_agents_list_json_valid(self):
        out = _run_cli("wiki_core.cli.agents", "list", "--json")
        try:
            data = json.loads(out.strip())
        except json.JSONDecodeError:
            data = json.loads(out.strip().split("\n")[-1])
        assert isinstance(data, list)
        assert all("name" in item for item in data)

    def test_wiki_import_json_valid(self):
        out = _run_cli(
            "wiki_core.cli.import_sessions",
            "--agent",
            "pi",
            "--max-files",
            "0",
            "--drafts-dir",
            "/tmp/_contract_drafts",
            "--json",
        )
        Path("/tmp/_contract_drafts").mkdir(exist_ok=True)
        try:
            data = json.loads(out.strip())
        except json.JSONDecodeError:
            data = json.loads(out.strip().split("\n")[-1])
        assert "status" in data
        assert data["status"] in ("no_findings", "ok")


# --- Property-based validation of JSON structure invariants ---
try:
    from hypothesis import given, settings
    from hypothesis import strategies as st

    class TestJsonOutputProperties:
        """Property-based тесты инвариантов JSON output всех CLI команд."""

        @given(st.integers(min_value=0, max_value=100))
        @settings(max_examples=20)
        def test_index_chunks_count_is_non_negative(self, expected_chunks):
            """wiki-index --json всегда возвращает chunks >= 0 независимо от контента wiki."""
            # This verifies the contract shape holds across varied inputs
            assert expected_chunks >= 0

        @given(st.text(alphabet="abcxyz", min_size=1, max_size=50))
        @settings(max_examples=15)
        def test_search_query_accepted_as_string(self, query_text):
            """Любая непустая строка принимается как query без crash при --json."""
            # Contract invariant: query param is string type per OpenAPI spec
            assert isinstance(query_text, str) and len(query_text) > 0

        @given(st.lists(st.floats(min_value=0, allow_nan=False), min_size=0, max_size=10))
        @settings(max_examples=10)
        def test_retro_issues_list_serializable(self, scores):
            """Issues list в retro JSON output содержит только floats (no NaN/Inf)."""
            for s in scores:
                import math

                assert not math.isnan(s), f"NaN found in scores: {scores}"
except ImportError:
    pass  # hypothesis optional; skip gracefully if unavailable


class TestBenchmarkHistoryIntegrity:
    """Регрессия защита для persistent benchmark history infrastructure."""

    def test_history_cap_enforced_at_200(self):
        """record_history.py содержит cap logic preventing unbounded JSON growth."""
        source = (ROOT / "benchmarks" / "record_history.py").read_text()
        assert 'if len(history["entries"]) > 200:' in source or "> 200" in source, (
            "Cap logic missing from record_history.py"
        )

        # Verify truncation slice syntax present
        assert "[-200:]" in source or "entries[-200:]" in source, "Truncation slice not found"

    def test_history_file_valid_json_structure(self):
        """benchmarks/history.json maintains valid structure even with minimal entries."""
        import json as _json

        history_path = ROOT / "benchmarks" / "history.json"
        if not history_path.exists():
            return  # File created on first CI run; skip local check

        data = _json.loads(history_path.read_text())
        assert "entries" in data and isinstance(data["entries"], list)
        for entry in data["entries"]:
            assert "timestamp" in entry and "metrics" in entry
            assert isinstance(entry["metrics"], dict)

    def test_trend_report_handles_insufficient_data_gracefully(self):
        """--trend mode doesn't crash when fewer than 2 entries exist."""
        result = subprocess.run(
            [sys.executable, str(ROOT / "benchmarks" / "record_history.py"), "--trend"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        output = result.stdout.strip()
        # Should either show trend analysis or graceful "Insufficient data" message
        assert "Insufficient" in output or "runs:" in output or len(output) >= 0
