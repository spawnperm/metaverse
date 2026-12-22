"""Контракт-тест: agents-catalog.md соответствует JSON Schema."""

import json
from pathlib import Path

import pytest
from jsonschema import ValidationError, validate

from wiki_core.agents.catalog import parse_catalog

ROOT = Path(__file__).parent.parent
SCHEMA_PATH = ROOT / "schemas" / "agents-catalog.schema.json"


@pytest.fixture
def catalog_payload():
    catalog = parse_catalog(ROOT / "docs" / "agents-catalog.md")
    return {
        "agents": [
            {
                "name": a.name,
                "repo_url": a.repo_url,
                "version": a.version,
                "provider": a.provider,
                "status": a.status,
                "purpose": a.purpose[:200],
            }
            for a in catalog.agents
        ]
    }


def test_schema_file_exists_and_parses():
    schema = json.loads(SCHEMA_PATH.read_text())
    assert schema["title"] == "Agent Catalog Contract"
    assert len(schema["properties"]["agents"]["items"]["required"]) == 6


def test_real_catalog_validates(catalog_payload):
    """Реальный каталог проходит schema-валидацию — CI защита от регрессий формата."""
    schema = json.loads(SCHEMA_PATH.read_text())
    validate(catalog_payload, schema)  # raises on violation


def test_invalid_version_rejected():
    schema = json.loads(SCHEMA_PATH.read_text())
    bad = {
        "agents": [
            {
                "name": "X",
                "repo_url": "https://github.com/spawnperm/agent-x",
                "version": "latest",
                "provider": "p",
                "status": "Активен",
                "purpose": "test purpose here",
            }
        ]
    }
    with pytest.raises(ValidationError):
        validate(bad, schema)


def test_non_agent_repo_prefix_rejected():
    schema = json.loads(SCHEMA_PATH.read_text())
    bad = {
        "agents": [
            {
                "name": "X",
                "repo_url": "https://github.com/spawnperm/not-an-agent",
                "version": "1.0.0",
                "provider": "p",
                "status": "Активен",
                "purpose": "test purpose here",
            }
        ]
    }
    with pytest.raises(ValidationError):
        validate(bad, schema)
