#!/usr/bin/env python3
"""Standalone benchmark для BM25 индексации и поиска."""
import time
import random
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from wiki_core.index.bm25 import BM25Index
from wiki_core.models import Chunk


def generate_chunks(n: int) -> list[Chunk]:
    """Генерирует n тестовых чанков."""
    chunks = []
    for i in range(n):
        chunks.append(Chunk(
            doc_id=f"doc_{i:04d}",
            file=f"wiki/solutions/{i:04d}-test.md",
            header=f"Solution {i}",
            text=f"This is test content for benchmark {i}. "
                 "BM25 ranking performance measurement. "
                 "Indexing and search operations."
        ))
    return chunks


def bench_indexing(chunks: list[Chunk], runs: int = 5) -> float:
    """Замеряет время индексации."""
    times = []
    for _ in range(runs):
        index = BM25Index()
        start = time.perf_counter()
        for chunk in chunks:
            index.add(chunk)
        elapsed = time.perf_counter() - start
        times.append(elapsed)
    return sum(times) / len(times) * 1000  # ms


def bench_search(index: BM25Index, queries: list[str], runs: int = 5) -> float:
    """Замеряет время поиска."""
    times = []
    for _ in range(runs):
        start = time.perf_counter()
        for query in queries:
            index.search(query, top=10)
        elapsed = time.perf_counter() - start
        times.append(elapsed)
    return sum(times) / len(times) * 1000  # ms


def main():
    print("=" * 60)
    print("BM25 Performance Benchmark")
    print("=" * 60)
    
    # Тестируем на разных размерах
    sizes = [100, 500, 1000]
    
    for size in sizes:
        print(f"\nDataset: {size} chunks")
        print("-" * 60)
        
        chunks = generate_chunks(size)
        
        # Indexing
        index = BM25Index()
        for chunk in chunks:
            index.add(chunk)
        
        idx_time = bench_indexing(chunks)
        print(f"Indexing time: {idx_time:.2f} ms ({idx_time/size:.3f} ms/chunk)")
        
        # Search
        queries = ["BM25", "performance", "benchmark", "indexing", "search"]
        search_time = bench_search(index, queries)
        print(f"Search time (5 queries): {search_time:.2f} ms ({search_time/5:.3f} ms/query)")
        
        # Verify results
        results = index.search("BM25 benchmark", top=5)
        print(f"Search results: {len(results)} docs found")
        for chunk, score in results[:3]:
            print(f"  - {chunk.doc_id}: score={score:.3f}")
    
    print("\n" + "=" * 60)
    print("Benchmark complete")
    print("=" * 60)


if __name__ == "__main__":
    main()
