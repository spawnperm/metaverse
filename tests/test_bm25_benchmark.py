"""BM25 performance benchmarks with pytest-benchmark."""

import pytest

from wiki_core.index import build_index


@pytest.fixture
def sample_corpus(tmp_path):
    """Create synthetic corpus for benchmarking."""
    (tmp_path / "doc1.md").write_text(
        "# Machine Learning\nBM25 ranking algorithm relevance scoring TF-IDF"
    )
    (tmp_path / "doc2.md").write_text(
        "# Knowledge Bases\nVector search embeddings semantic similarity retrieval augmented generation RAG"
    )
    (tmp_path / "doc3.md").write_text(
        "# Search Engines\nInverted index term frequency document length normalization query optimization"
    )
    return tmp_path


def test_bm25_build_benchmark(benchmark, sample_corpus):
    """Benchmark full index build on small corpus."""
    result = benchmark(build_index, sample_corpus)
    assert len(result.chunks) >= 3


def test_bm25_search_benchmark(benchmark, sample_corpus):
    """Benchmark search latency on pre-built index."""
    index = build_index(sample_corpus)
    result = benchmark(index.search, "relevance scoring", top=5)
    assert isinstance(result, list)


def test_bm25_scale_benchmark(benchmark, tmp_path):
    """Benchmark scaling: index size vs search time."""
    # Generate larger corpus programmatically
    for i in range(50):
        (tmp_path / f"doc{i}.md").write_text(f"Document {i} " * 100)

    index = build_index(tmp_path)
    # Benchmark search on large index
    result = benchmark(index.search, "document content", top=10)
    assert len(result) <= 10
