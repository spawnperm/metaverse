#!/usr/bin/env python3
"""Генерация OpenAPI 3.1 spec из LIVE argparse introspection CLI entry points.

В отличие от предыдущей hardcoded версии, этот генератор импортирует каждый CLI модуль
и извлекает реальные аргументы через parser introspection — garanteering spec always
reflects current implementation without manual synchronization.
"""

import json
import sys
from argparse import SUPPRESS
from pathlib import Path
from typing import Any

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))


def _extract_args_from_parser(parser) -> list[dict[str, Any]]:
    """Introspect argparse.ArgumentParser to extract all defined arguments."""
    args = []
    for action in parser._actions:
        if action.dest == "help" or action.dest == SUPPRESS:
            continue

        arg_type = "string"
        if hasattr(action, "type"):
            type_map = {int: "integer", float: "number", bool: "boolean"}
            arg_type = type_map.get(action.type, "string") if action.type else "string"

        # Detect flag vs positional
        name = action.option_strings[0] if action.option_strings else action.dest
        is_flag = bool(action.option_strings)

        entry: dict[str, Any] = {
            "name": name,
            "type": arg_type,
            "required": action.required,
            "default": action.default if action.default != SUPPRESS else None,
            "help": action.help or "",
        }
        if is_flag and action.const is True:
            entry["action"] = "store_true"
        if hasattr(action, "choices") and action.choices:
            entry["choices"] = [str(c) for c in action.choices]

        args.append(entry)
    return args


def build_cli_specs() -> list[dict[str, Any]]:
    """Build spec entries by importing each CLI module's main and parsing its argparse setup."""
    specs = []

    cli_modules = [
        (
            "wiki_core.cli.index",
            "wiki-index",
            "Построить или обновить BM25 индекс из markdown wiki",
        ),
        ("wiki_core.cli.search", "wiki-search", "BM25 поиск по проиндексированным чанкам"),
        ("wiki_core.cli.health", "wiki-health", "Health-check всех подсистем экосистемы"),
        ("wiki_core.cli.retro", "wiki-retro", "Ретроспектива качества записей solutions/"),
        (
            "wiki_core.cli.agents",
            "wiki-agents",
            "Работа с каталогом агентов (list/info/validate/active)",
        ),
        (
            "wiki_core.cli.import_sessions",
            "wiki-import",
            "Импорт находок из сессий внешних агентов",
        ),
    ]

    for module_path, cmd_name, description in cli_modules:
        try:
            mod = __import__(module_path, fromlist=["main"])

            # Capture the parser by monkeypatching parse_args temporarily
            import argparse

            captured_parser = None
            original_parse = argparse.ArgumentParser.parse_args

            def capture_parse(self, *a, **kw):
                nonlocal captured_parser
                captured_parser = self
                raise SystemExit(0)  # Stop before actual parsing

            argparse.ArgumentParser.parse_args = capture_parse
            try:
                mod.main()
            except SystemExit:
                pass
            finally:
                argparse.ArgumentParser.parse_args = original_parse

            if captured_parser:
                args = _extract_args_from_parser(captured_parser)
                specs.append(
                    {
                        "name": cmd_name,
                        "description": description,
                        "args": args,
                        "exit_codes": {
                            "0": "Success",
                            "1": "Error/degraded",
                            "2": "Contract validation failure",
                        },
                    }
                )
        except Exception as e:  # noqa: BLE001 — introspection failures warn rather than crash generation
            print(f"Warning: could not introspect {cmd_name}: {e}", file=sys.stderr)

    return specs


def build_openapi_spec() -> dict:
    return {
        "openapi": "3.1.0",
        "info": {
            "title": "wiki-core CLI API Contract",
            "version": "0.12.8",
            "description": "Auto-generated formal contract for CLI entry points via live argparse introspection",
        },
        "paths": {},
        "components": {
            "schemas": {
                "ArgSpec": {
                    "type": "object",
                    "properties": {
                        "name": {"type": "string"},
                        "type": {"enum": ["string", "integer", "number", "boolean", "path"]},
                        "required": {"type": "boolean"},
                        "default": {},
                        "help": {"type": "string"},
                        "action": {"type": "string"},
                        "choices": {"type": "array", "items": {"type": "string"}},
                    },
                }
            }
        },
        "x-cli-commands": build_cli_specs(),
    }


if __name__ == "__main__":
    spec = build_openapi_spec()
    out_path = Path(__file__).parent.parent / "docs" / "openapi-cli.json"
    out_path.write_text(json.dumps(spec, indent=2, ensure_ascii=False))

    cmds = spec.get("x-cli-commands", [])
    json_count = sum(1 for c in cmds if any("--json" in a["name"] for a in c.get("args", [])))
    print(f"✅ OpenAPI spec regenerated: {out_path}")
    print(f"   Commands: {len(cmds)} | With --json: {json_count}/{len(cmds)}")
