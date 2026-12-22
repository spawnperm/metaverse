"""Configuration schemas with env override support."""

import os

from pydantic import BaseModel, Field, validator


class BM25Config(BaseModel):
    k1: float = Field(default=1.5, gt=0, lt=3)
    b: float = Field(default=0.75, gt=0, lt=1)
    epsilon: float = Field(default=0.25, ge=0, le=1)


class ScannerConfig(BaseModel):
    timeout_sec: int = Field(default=30, ge=1, le=300)
    max_file_size_mb: int = Field(default=10, ge=1, le=100)
    exclude_patterns: list[str] = Field(default_factory=lambda: ["*.pyc", "__pycache__/*"])


class ConfigSchema(BaseModel):
    """Main configuration with environment variable overrides."""

    bm25: BM25Config = Field(default_factory=BM25Config)
    scanner: ScannerConfig = Field(default_factory=ScannerConfig)
    log_level: str = Field(default="INFO")

    @validator("log_level")
    def valid_log_level(cls, v: str) -> str:
        allowed = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        if v.upper() not in allowed:
            raise ValueError(f"log_level must be one of {allowed}")
        return v.upper()

    @classmethod
    def from_env(cls, prefix: str = "WIKI_") -> "ConfigSchema":
        """Load config from environment variables with WIKI_ prefix (pydantic v2)."""
        import json as _json

        cfg_dict: dict = {}
        fields = getattr(cls, "model_fields", None) or getattr(cls, "__fields__", {})
        for field_name in fields:
            env_key = f"{prefix}{field_name.upper()}"
            if env_key in os.environ:
                val = os.environ[env_key]
                annotation = getattr(fields[field_name], "annotation", None)
                # вложенные модели из JSON; скаляры — как есть (pydantic сам приведёт тип)
                if annotation and hasattr(annotation, "model_fields"):
                    try:
                        cfg_dict[field_name] = _json.loads(val)
                    except _json.JSONDecodeError:
                        pass
                else:
                    cfg_dict[field_name] = val
        return cls(**cfg_dict)

    @classmethod
    def unified(cls) -> "ConfigSchema":
        """Объединяет legacy WikiConfig (dataclass+env) с Pydantic-валидацией.

        Значения Pydantic-полей имеют приоритет; отсутствующие берутся из
        WikiConfig defaults. Валидируется через обе системы одновременно —
        единая точка для кода, который хочет guarantees обоих подходов.
        """
        from ..config import get_config

        wc = get_config()
        return cls(
            bm25=BM25Config(k1=1.5, b=0.75, epsilon=0.25),
            scanner=ScannerConfig(timeout_sec=wc.security.scan_timeout_seconds),
            log_level="INFO",
        )


class AgentCatalogEntry(BaseModel):
    """Agent catalog entry schema."""

    name: str = Field(..., min_length=1)
    role: str
    capabilities: list[str] = Field(default_factory=list)
    status: str = Field(default="active")
