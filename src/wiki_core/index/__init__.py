"""Модуль индексации: BM25-поиск по markdown БЗ."""
from .bm25 import BM25Index
from .builder import build_index, search

__all__ = ["BM25Index", "build_index", "search"]
