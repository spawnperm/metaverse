# Производительность wiki-core

Замеренные метрики производительности для ключевых операций. Используются как regression gates в CI.

## BM25 Index Operations

| Операция | Размер датасета | Время | Notes |
|----------|-----------------|-------|-------|
| Build full index | 100 docs × 4 sections (400 chunks) | ~11 ms | Linear scaling verified |
| Load from JSON | Same | ~4 ms | Deserialization overhead only |
| Search avg | 50 consecutive queries | ~1.6 ms | Token cache active |
| Incremental rebuild | No changes detected | < 1 ms | mtime manifest check |

**Regression gate**: build < 2s, load < 500ms, search < 10ms на 1000+ chunks (`test_bm25_scale.py`).

## Agent Catalog Operations

| Операция | Cold | Cached | Speedup |
|----------|------|--------|---------|
| parse_catalog() | 0.55 ms | 0.002 ms | **258x** |

LRU cache keyed by (path, mtime), maxsize=8. Invalidates automatically on file modification.
**Regression gate**: cached < 1ms (`test_perf_catalog.py`).

## Security Scanner Operations

| Операция | Before opt | After opt | Speedup |
|----------|------------|-----------|---------|
| scan_tree (158 files) | 41.7 ms | ~16.5 ms | **2.5x** |

Optimizations applied:
1. **Prefix pre-filter**: skip lines lacking secret-like hints (sk-, ghp_, akia, etc.) → zero regex evaluation for most source lines
2. **Early-exit per line**: first match sufficient for detection; no need to check remaining rules
3. **Case-insensitive hints**: all prefixes lowercase matching `.lower()` comparison (bug fixed via contract test)

**Regression gate**: scan < 30ms (`test_secret_scan_under_30ms`). Contract test verifies detection not reduced.

## Plugin System Overhead

emit_hook() with zero registered plugins: negligible (< 0.01ms). With N callbacks: O(N) sequential execution. Errors in callbacks are caught and suppressed (plugins must not crash host).

## Benchmark Reproduction

```bash
# Full benchmark suite
python3 -m pytest tests/test_bm25_scale.py tests/test_perf_catalog.py -v --no-header

# Quick manual benchmark
python3 -c "
from pathlib import Path; from wiki_core.security import scan_tree; import time
t=time.perf_counter(); r=scan_tree(Path('.')); print(f'{(time.perf_counter()-t)*1000:.1f}ms')"
```

## Profiling Methodology

Use cProfile for identifying bottlenecks before optimizing:
```bash
python3 -c "import cProfile,pstats; pr=cProfile.Profile(); pr.enable(); \
  from wiki_core.security import scan_tree; from pathlib import Path; \
  scan_tree(Path('.')); pr.disable(); pstats.Stats(pr).sort_stats('cumulative').print_stats(8)"
```

Key finding from profiling: 137,986 regex calls = 56% of scan time → motivated prefix pre-filter optimization yielding 2.5x speedup.
