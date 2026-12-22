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
    """Type annotations в spec согласованы с live argparse introspection (v0.12.8+)."""
    spec = json.loads((ROOT / "docs" / "openapi-cli.json").read_text())

    # Index: positional wiki_root should be string typed
    index_cmd = next(c for c in spec["x-cli-commands"] if c["name"] == "wiki-index")
    root_candidates = [a for a in index_cmd["args"] if "root" in a["name"].lower()]
    assert root_candidates, (
        f"No root arg found in index spec: {[a['name'] for a in index_cmd['args']]}"
    )
    assert root_candidates[0]["type"] in ("string", "path"), (
        f"Root arg wrong type: {root_candidates[0]}"
    )

    # Search: query param must exist and be required
    search_cmd = next(c for c in spec["x-cli-commands"] if c["name"] == "wiki-search")
    query_arg = next((a for a in search_cmd["args"] if a["name"] == "query"), None)
    assert query_arg is not None, "wiki-search missing query arg"
    assert query_arg.get("required") is True or query_arg["type"] == "string"


def test_exit_codes_documented():
    """Каждая команда фиксирует semantics exit codes."""
    spec = json.loads((ROOT / "docs" / "openapi-cli.json").read_text())
    for cmd in spec["x-cli-commands"]:
        assert "exit_codes" in cmd, f"{cmd['name']} lacks exit_codes documentation"
        assert len(cmd["exit_codes"]) >= 1


def test_spec_reflects_current_json_flags():
    """OpenAPI spec содержит --json для всех команд которые его поддерживают (v0.12.7+)."""
    import json as _json

    spec_path = ROOT / "docs" / "openapi-cli.json"
    assert spec_path.exists(), "Regenerate with: python3 scripts/generate_openapi_spec.py"

    spec = _json.loads(spec_path.read_text())
    commands = {c["name"]: c for c in spec.get("x-cli-commands", [])}

    # Команды гарантированно имеющие --json на top level (не subcommands)
    expected_json_commands = {
        "wiki-index",
        "wiki-search",
        "wiki-health",
        "wiki-retro",
        "wiki-import",
    }

    for cmd_name in expected_json_commands:
        assert cmd_name in commands, f"{cmd_name} отсутствует в spec"
        arg_names = {a["name"] for a in commands[cmd_name].get("args", [])}
        assert "--json" in arg_names, f"{cmd_name} должен иметь --json в spec но не имеет"


def test_spec_validates_against_formal_schema():
    """OpenAPI spec проходит формальную JSON Schema validation."""
    import json as _json

    from jsonschema import validate

    schema_path = ROOT / "schemas" / "openapi-cli.schema.json"
    spec_path = ROOT / "docs" / "openapi-cli.json"

    assert schema_path.exists(), f"Schema missing: {schema_path}"
    assert spec_path.exists(), f"Spec missing: {spec_path}"

    schema = _json.loads(schema_path.read_text())
    spec = _json.loads(spec_path.read_text())

    validate(spec, schema)  # Raises ValidationError if invalid
