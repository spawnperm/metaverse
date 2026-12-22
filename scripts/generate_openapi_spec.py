#!/usr/bin/env python3
"""Генерация OpenAPI 3.1 spec из CLI entry points + schemas модуля."""

import json
from pathlib import Path
from typing import Any


def extract_cli_commands() -> list[dict[str, Any]]:
    """Parse each CLI main() to extract arguments and their types."""
    # MVP: hardcode based on known CLI structure; future: introspect argparse
    return [
        {
            "name": "wiki-index",
            "description": "Build or update BM25 index from markdown wiki tree",
            "args": [
                {
                    "name": "root",
                    "type": "string",
                    "default": "~/UnslothWiki",
                    "help": "Wiki root directory",
                },
                {
                    "name": "--index-path",
                    "type": "path",
                    "default": None,
                    "help": "Custom index location",
                },
            ],
            "exit_codes": {"0": "Success", "non-zero": "Error during indexing"},
        },
        {
            "name": "wiki-search",
            "description": "BM25 search across indexed chunks",
            "args": [
                {"name": "query", "type": "string", "required": True, "help": "Search query"},
                {"name": "--top", "type": "integer", "default": 5, "help": "Max results"},
                {"name": "--json", "action": "store_true", "help": "Machine-readable output"},
            ],
            "exit_codes": {"0": "Results found or empty set", "1": "Index missing/error"},
        },
        {
            "name": "wiki-health",
            "description": "System health check across all subsystems",
            "args": [],
            "exit_codes": {"0": "All checks passed", "1": "Degraded state detected"},
        },
    ]


def build_openapi_spec() -> dict:
    return {
        "openapi": "3.1.0",
        "info": {
            "title": "wiki-core CLI API Contract",
            "version": "0.12.3",
            "description": "Formal contract for CLI entry points with typed inputs/outputs",
        },
        "paths": {},  # No HTTP paths; this documents CLI interfaces
        "components": {
            "schemas": {
                "CLICommandSpec": {
                    "type": "object",
                    "properties": {
                        "name": {"type": "string"},
                        "description": {"type": "string"},
                        "args": {
                            "type": "array",
                            "items": {"$ref": "#/components/schemas/ArgSpec"},
                        },
                        "exit_codes": {"type": "object"},
                    },
                },
                "ArgSpec": {
                    "type": "object",
                    "properties": {
                        "name": {"type": "string"},
                        "type": {"enum": ["string", "integer", "boolean", "path"]},
                        "required": {"type": "boolean", "default": False},
                        "default": {},
                        "help": {"type": "string"},
                    },
                },
            }
        },
        "x-cli-commands": extract_cli_commands(),
    }


if __name__ == "__main__":
    spec = build_openapi_spec()
    out_path = Path("docs/openapi-cli.json")
    out_path.write_text(json.dumps(spec, indent=2, ensure_ascii=False))
    print(f"✅ OpenAPI spec generated: {out_path}")
