"""API schemas with validation for wiki-core CLI and future HTTP layer."""

from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field, validator


class IndexMode(str, Enum):
    FULL = "full"
    INCREMENTAL = "incremental"
    FORCE = "force"


class WikiIndexRequest(BaseModel):
    """Validation for wiki-index command arguments."""

    root: str = Field(..., description="Root directory of wiki knowledge base")
    mode: IndexMode = Field(default=IndexMode.FULL)
    max_workers: int = Field(default=4, ge=1, le=16)
    follow_symlinks: bool = Field(default=False)

    @validator("root")
    def root_must_exist(cls, v: str) -> str:
        import os

        if not os.path.isdir(v):
            raise ValueError(f"Directory does not exist: {v}")
        return os.path.abspath(v)


class SearchQuery(BaseModel):
    """Search query with scoring parameters."""

    query: str = Field(..., min_length=1, max_length=500)
    top_k: int = Field(default=10, ge=1, le=100)
    bm25_k1: float = Field(default=1.5, gt=0, lt=3)
    bm25_b: float = Field(default=0.75, gt=0, lt=1)
    filters: dict[str, Any] | None = None


class SearchResultItem(BaseModel):
    path: str
    score: float
    snippet: str
    metadata: dict[str, Any] = Field(default_factory=dict)


class WikiSearchResponse(BaseModel):
    query: SearchQuery
    results: list[SearchResultItem]
    total_found: int
    took_ms: float


class HealthStatus(str, Enum):
    OK = "ok"
    DEGRADED = "degraded"
    ERROR = "error"


class HealthCheckResponse(BaseModel):
    status: HealthStatus
    timestamp: datetime
    checks: dict[str, dict[str, Any]]
    version: str

    # Pydantic v2 автоматически сериализует datetime в ISO format при model_dump_json()
