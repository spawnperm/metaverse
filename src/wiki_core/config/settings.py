"""Typed configuration for wiki-core with env var override support.

Design principles:
- Single source of truth: WikiConfig dataclass defines all valid settings
- Env overrides: WIKICORE_<SECTION>_<KEY> pattern (e.g., WIKICORE_INDEX_TOP_K=10)
- Validation at load time, not at usage time (fail-fast)
- Defaults sensible for development; production should set explicit values
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field, fields
from pathlib import Path
from typing import Any


@dataclass
class IndexSettings:
    """BM25 index configuration."""
    default_top_k: int = 5
    max_chunk_size: int = 4096
    tokenizer_min_length: int = 2
    cache_enabled: bool = True
    cache_maxsize: int = 8


@dataclass  
class SecuritySettings:
    """Secret scanner configuration."""
    scan_timeout_seconds: int = 2
    allowlist_markers: tuple[str, ...] = ("example", "test", "демо", "sample", "noqa")
    skip_dirs: frozenset[str] = field(default_factory=lambda: frozenset({".git", "node_modules", "__pycache__"}))


@dataclass
class HealthSettings:
    """Health check thresholds."""
    coverage_floor_percent: float = 55.0
    stale_record_days: int = 180
    min_active_agents: int = 3


@dataclass
class AgentsSettings:
    """Agent catalog configuration."""
    catalog_path: str = "docs/agents-catalog.md"
    online_check_enabled: bool = False
    request_timeout_seconds: int = 5


@dataclass
class WikiConfig:
    """Root configuration object aggregating all subsystem settings."""
    index: IndexSettings = field(default_factory=IndexSettings)
    security: SecuritySettings = field(default_factory=SecuritySettings)
    health: HealthSettings = field(default_factory=HealthSettings)
    agents: AgentsSettings = field(default_factory=AgentsSettings)
    
    def validate(self) -> list[str]:
        """Returns list of validation errors (empty = valid)."""
        errors = []
        if self.index.default_top_k < 1:
            errors.append("index.default_top_k must be >= 1")
        if self.security.scan_timeout_seconds < 1:
            errors.append("security.scan_timeout_seconds must be >= 1")
        if self.health.coverage_floor_percent < 0 or self.health.coverage_floor_percent > 100:
            errors.append("health.coverage_floor_percent must be 0-100")
        return errors


def _env_override(obj: Any, prefix: str) -> None:
    """Recursively applies WIKICORE_* env vars to matching dataclass fields."""
    for f in fields(obj):
        env_key = f"{prefix}_{f.name.upper()}"
        env_val = os.environ.get(env_key)
        if env_val is not None:
            current = getattr(obj, f.name)
            if isinstance(current, bool):
                setattr(obj, f.name, env_val.lower() in ("1", "true", "yes"))
            elif isinstance(current, int):
                setattr(obj, f.name, int(env_val))
            elif isinstance(current, float):
                setattr(obj, f.name, float(env_val))
            else:
                setattr(obj, f.name, env_val)
        # Recurse into nested dataclasses
        attr = getattr(obj, f.name)
        if hasattr(attr, "__dataclass_fields__"):
            _env_override(attr, f"{prefix}_{f.name.upper()}")


_global_config: WikiConfig | None = None


def load_config(validate: bool = True) -> WikiConfig:
    """Load configuration from defaults + env overrides. Raises ValueError if invalid."""
    global _global_config
    config = WikiConfig()
    _env_override(config, "WIKICORE")
    if validate:
        errors = config.validate()
        if errors:
            raise ValueError(f"Invalid configuration: {'; '.join(errors)}")
    _global_config = config
    return config


def get_config() -> WikiConfig:
    """Return loaded config or auto-load with defaults."""
    global _global_config
    if _global_config is None:
        return load_config(validate=False)
    return _global_config
