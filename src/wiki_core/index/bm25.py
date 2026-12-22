"""BM25-индекс: чистая реализация без side-effects (легко тестировать)."""

from __future__ import annotations

import json
import math
from collections import Counter
from pathlib import Path

from ..config import get_config
from ..models import Chunk


class BM25Index:
    """In-memory BM25 с персистентностью в JSON."""

    def __init__(self, k1: float = 1.5, b: float = 0.75):
        self.k1, self.b = k1, b
        self.chunks: list[Chunk] = []
        self.postings: dict[str, list[tuple[int, int]]] = {}
        self.df: Counter = Counter()
        self.avgdl: float = 0.0
        # Кэш токенизированных чанков (idx → tokens): убирает повторный tokenize при search
        self._token_cache: list[list[str]] = []

    def add(self, chunk: Chunk) -> None:
        idx = len(self.chunks)
        self.chunks.append(chunk)
        toks = chunk.tokens()
        self._token_cache.append(toks)  # кэш для search
        tf = Counter(toks)
        for term, count in tf.items():
            self.postings.setdefault(term, []).append((idx, count))
        self.df.update(set(toks))
        self.avgdl = (self.avgdl * idx + len(toks)) / (idx + 1)

    def search(self, query: str, top: int | None = None) -> list[tuple[Chunk, float]]:
        top = top if top is not None else get_config().index.default_top_k
        scores = [0.0] * len(self.chunks)
        n = max(len(self.chunks), 1)
        for term in _tokenize_query(query):
            if term not in self.postings:
                continue
            idf = math.log(1 + (n - self.df.get(term, 0) + 0.5) / (self.df.get(term, 0) + 0.5))
            for doc_i, tf in self.postings[term]:
                dl = (
                    len(self._token_cache[doc_i])
                    if doc_i < len(self._token_cache)
                    else len(self.chunks[doc_i].tokens())
                )
                denom = tf + self.k1 * (1 - self.b + self.b * dl / max(self.avgdl, 1))
                scores[doc_i] += idf * tf * (self.k1 + 1) / denom
        ranked = sorted(range(len(self.chunks)), key=lambda i: -scores[i])[:top]
        return [(self.chunks[i], scores[i]) for i in ranked if scores[i] > 0]

    def save(self, path: Path) -> None:
        payload = {
            "chunks": [vars(c) for c in self.chunks],
            "postings": {k: v for k, v in self.postings.items()},
            "df": dict(self.df),
            "avgdl": self.avgdl,
            "k1": self.k1,
            "b": self.b,
        }
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(payload, ensure_ascii=False))

    @classmethod
    def load(cls, path: Path) -> BM25Index:
        data = json.loads(path.read_text())
        idx = cls(k1=data["k1"], b=data["b"])
        idx.chunks = [Chunk(**c) for c in data["chunks"]]
        idx.postings = {k: [tuple(x) for x in v] for k, v in data["postings"].items()}
        idx.df = Counter(data["df"])
        idx.avgdl = data["avgdl"]
        return idx


def _tokenize_query(query: str) -> list[str]:
    from .tokenizer import tokenize

    return tokenize(query)
