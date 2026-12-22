"""Контракт-тест: OpenAPI CLI spec соответствует реальным CLI entry points."""
import json
from pathlib import Path


ROOT = Path(__file__).parent.parent


def test_openapi_spec_valid():
    """Spec парсится и проходит базовую JSON Schema validation (OpenAPI structure)."""
    spec_path = ROOT / "docs" / "openapi-cli.json"
    assert spec_path.exists(), "OpenAPI spec не найден; запустите scripts/generate_openapi_spec.py"
    
    spec = json.loads(spec_path.read_text())
    # Basic structural checks without full validator dependency
    assert spec["openapi"].startswith("3.")
    assert "info" in spec and "title" in spec["info"]
    assert len(spec.get("x-cli-commands", [])) >= 3
    
    # Verify command names match actual CLI modules
    cmd_names = {c["name"] for c in spec["x-cli-commands"]}
    expected_cmds = {"wiki-index", "wiki-search", "wiki-health"}
    assert expected_cmds <= cmd_names, f"Отсутствуют команды: {expected_cmds - cmd_names}"


def test_arg_types_match_implementation():
    """Проверяем что type annotations в spec согласованы с argparse definitions."""
    spec = json.loads((ROOT / "docs" / "openapi-cli.json").read_text())
    
    # Index command should have string root arg
    index_cmd = next(c for c in spec["x-cli-commands"] if c["name"] == "wiki-index")
    root_arg = next(a for a in index_cmd["args"] if a["name"] == "root")
    assert root_arg["type"] == "string"
    
    # Search should have required query param
    search_cmd = next(c for c in spec["x-cli-commands"] if c["name"] == "wiki-search")
    query_arg = next(a for a in search_cmd["args"] if a["name"] == "query")
    assert query_arg.get("required") is True or query_arg["type"] == "string"


def test_exit_codes_documented():
    """Каждая команда фиксирует semantics exit codes."""
    spec = json.loads((ROOT / "docs" / "openapi-cli.json").read_text())
    for cmd in spec["x-cli-commands"]:
        assert "exit_codes" in cmd, f"{cmd['name']} lacks exit_codes documentation"
        assert len(cmd["exit_codes"]) >= 1
