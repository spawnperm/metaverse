"""Долговременная память агента: JSON-хранилище фактов (stdlib-only).

Повторяет паттерн LLM-Wiki: атомарные записи, теги, поиск перед добавлением.
Секреты сюда писать нельзя (docs/assistant-rules.md, wiki/solutions/005).
"""
from __future__ import annotations

import json
import os
import time
import uuid
from dataclasses import asdict, dataclass, field


@dataclass
class MemoryItem:
    id: str
    text: str
    tags: list[str] = field(default_factory=list)
    created_at: float = 0.0


class MemoryStore:
    """Хранилище фактов. Без path — только в памяти процесса."""

    def __init__(self, path: str | None = None) -> None:
        self.path = path
        self._items: dict[str, MemoryItem] = {}
        if path and os.path.exists(path):
            self._load()

    def _load(self) -> None:
        with open(self.path, "r", encoding="utf-8") as fh:
            raw = json.load(fh)
        self._items = {key: MemoryItem(**val) for key, val in raw.items()}

    def _save(self) -> None:
        if not self.path:
            return
        parent = os.path.dirname(os.path.abspath(self.path))
        os.makedirs(parent, exist_ok=True)
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump({k: asdict(v) for k, v in self._items.items()},
                      fh, ensure_ascii=False, indent=2)
        os.replace(tmp, self.path)

    def add(self, text: str, tags: list[str] | None = None) -> MemoryItem:
        text = text.strip()
        if not text:
            raise ValueError("пустая запись: текст обязателен")
        item = MemoryItem(id=uuid.uuid4().hex[:8], text=text,
                          tags=list(tags or []), created_at=time.time())
        self._items[item.id] = item
        self._save()
        return item

    def all(self) -> list[MemoryItem]:
        return sorted(self._items.values(), key=lambda m: m.created_at)

    def search(self, query: str) -> list[MemoryItem]:
        q = query.strip().lower()
        if not q:
            return self.all()
        hits = [m for m in self._items.values()
                if q in m.text.lower() or any(q in t.lower() for t in m.tags)]
        return sorted(hits, key=lambda m: m.created_at, reverse=True)

    def delete(self, item_id: str) -> bool:
        if item_id in self._items:
            del self._items[item_id]
            self._save()
            return True
        return False
