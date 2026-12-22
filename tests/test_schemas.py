"""Tests for pydantic schemas — API contract validation."""

from datetime import datetime

import pytest

from wiki_core.schemas import (
    ConfigSchema,
    HealthCheckResponse,
    IndexMode,
    SearchQuery,
    WikiIndexRequest,
)


class TestWikiIndexRequest:
    def test_valid_request(self):
        req = WikiIndexRequest(root="/tmp", mode="incremental", max_workers=8)
        assert req.mode == IndexMode.INCREMENTAL
        assert req.max_workers == 8

    def test_root_must_exist(self):
        with pytest.raises(ValueError, match="Directory does not exist"):
            WikiIndexRequest(root="/nonexistent/path")

    def test_max_workers_bounds(self):
        with pytest.raises(ValueError):
            WikiIndexRequest(root="/tmp", max_workers=0)  # < 1
        with pytest.raises(ValueError):
            WikiIndexRequest(root="/tmp", max_workers=17)  # > 16


class TestSearchQuery:
    def test_defaults(self):
        q = SearchQuery(query="test")
        assert q.top_k == 10
        assert q.bm25_k1 == 1.5

    def test_bm25_params_bounds(self):
        with pytest.raises(ValueError):
            SearchQuery(query="x", bm25_k1=-1)  # must be > 0

    def test_query_length_limit(self):
        with pytest.raises(ValueError):
            SearchQuery(query="a" * 501)  # max 500


class TestConfigSchema:
    def test_from_env_basic(self):
        import os

        os.environ["WIKI_LOG_LEVEL"] = "DEBUG"
        os.environ["WIKI_BM25_K1"] = "2.0"

        cfg = ConfigSchema.from_env()
        assert cfg.log_level == "DEBUG"
        # Note: nested fields need special handling; this tests top-level only

        del os.environ["WIKI_LOG_LEVEL"]
        del os.environ["WIKI_BM25_K1"]

    def test_invalid_log_level(self):
        with pytest.raises(ValueError, match="log_level must be one of"):
            ConfigSchema(log_level="INVALID")


class TestHealthCheckResponse:
    def test_json_serialization(self):
        resp = HealthCheckResponse(
            status="ok",
            timestamp=datetime.now(),
            checks={"disk": {"free_gb": 10}},
            version="0.11.1",
        )
        json_str = resp.json()
        assert '"status":"ok"' in json_str or '"status": "ok"' in json_str


def test_unified_bridge_merges_wikiconfig():
    """Bridge unified() агрегирует legacy WikiConfig defaults в Pydantic-схему."""
    from wiki_core.schemas.config import ConfigSchema

    u = ConfigSchema.unified()
    # scanner timeout приходит из WikiConfig.security.scan_timeout_seconds (=2)
    assert u.scanner.timeout_sec == 2
    # bm25 имеет явные defaults моста
    assert u.bm25.k1 == 1.5 and u.bm25.b == 0.75
    # pydantic-валидация log_level прошла
    assert u.log_level == "INFO"
