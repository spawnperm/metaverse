"""Доменные модели wiki-core (DDD aggregates)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from enum import Enum
from pathlib import Path


class Status(str, Enum):
    """Жизненный цикл записи базы знаний."""

    VERIFIED = "проверено"
    HYPOTHESIS = "гипотеза"
    REFUTED = "опровергнуто"
    DRAFT = "черновик"


@dataclass(frozen=True)
class SolutionRecord:
    """ADR-запись решения: атомарный агрегат БЗ."""

    number: int
    title: str
    status: Status
    recorded: date
    tags: tuple[str, ...]
    body: str
    source: str = ""
    path: Path | None = None

    @property
    def age_days(self) -> int:
        return (date.today() - self.recorded).days

    def to_frontmatter(self) -> dict:
        return {
            "number": self.number,
            "title": self.title,
            "status": self.status.value,
            "date": self.recorded.isoformat(),
            "tags": list(self.tags),
        }


@dataclass
class Chunk:
    """Чанк текста для индексации (file → section)."""

    doc_id: str
    file: str
    header: str
    text: str

    def tokens(self) -> list[str]:
        from .index.tokenizer import tokenize

        return tokenize(self.text + " " + self.header)


@dataclass
class Finding:
    """Находка из сессии агента (сырые данные до триажа)."""

    agent: str
    source_file: str
    kind: str  # решение|факт|проблема|команда|проверено
    snippet: str

    def dedup_key(self) -> str:
        import hashlib

        return hashlib.md5(self.snippet.lower().encode()).hexdigest()[:12]
