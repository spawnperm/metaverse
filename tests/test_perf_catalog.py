"""Perf regression тесты каталога: Guards against cache/parser degradation."""

import time
from pathlib import Path

import pytest

from wiki_core.agents.catalog import parse_catalog


@pytest.fixture
def catalog_path():
    path = Path(__file__).parent.parent / "docs" / "agents-catalog.md"
    if not path.exists():
        pytest.skip("catalog not available")
    return path


def test_cached_parse_under_1ms(catalog_path):
    """Прогретый parse_catalog должен быть < 1ms (LRU cache hit)."""
    parse_catalog(catalog_path)  # warm up
    times = []
    for _ in range(50):
        t0 = time.perf_counter()
        parse_catalog(catalog_path)
        times.append((time.perf_counter() - t0) * 1000)
    avg = sum(times) / len(times)
    assert avg < 1.0, f"Cached parse слишком медленный: {avg:.3f} ms (порог 1ms)"


def test_cold_parse_under_10ms(catalog_path):
    """Cold parse (новый mtime) должен быть < 10ms даже для большого каталога."""
    # Инвалидируем кэш через touch (меняет mtime)
    import os

    os.utime(catalog_path, None)
    t0 = time.perf_counter()
    parse_catalog(catalog_path)
    elapsed = (time.perf_counter() - t0) * 1000
    assert elapsed < 10.0, f"Cold parse слишком медленный: {elapsed:.2f} ms (порог 10ms)"


def test_cache_capacity_bounded():
    """LRU кэш ограничен maxsize=8 (не растёт бесконечно при многих путях)."""
    from wiki_core.agents.catalog import _parse_catalog_cached

    # Проверяем что cache_info доступен и имеет bounded maxsize
    info = _parse_catalog_cached.cache_info()
    assert info.maxsize == 8, f"Кэш не ограничен: maxsize={info.maxsize}"
