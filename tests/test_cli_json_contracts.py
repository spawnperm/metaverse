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
