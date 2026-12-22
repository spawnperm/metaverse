"""Property-based тесты для BM25 индекса.

Проверяют инварианты которые должны выполняться для ЛЮБЫХ валидных данных.
"""

from hypothesis import given
from hypothesis import strategies as st

from wiki_core.index.bm25 import BM25Index
from wiki_core.models import Chunk

# Стратегия для генерации тестовых чанков
chunk_strategy = st.builds(
    Chunk,
    doc_id=st.text(
        min_size=1, max_size=20, alphabet=st.characters(whitelist_categories=["L", "N"])
    ),
    file=st.text(
        min_size=1, max_size=50, alphabet=st.characters(whitelist_categories=["L", "N", "P"])
    ),
    header=st.text(min_size=1, max_size=100),
    text=st.text(min_size=10, max_size=500),
)


@given(st.lists(chunk_strategy, min_size=1, max_size=50))
def test_search_returns_subset_of_indexed(chunks):
    """Поиск всегда возвращает подмножество индексированных чанков."""
    index = BM25Index()
    for chunk in chunks:
        index.add(chunk)

    query = chunks[0].text[:20] if chunks else "test"
    results = index.search(query, top=10)

    indexed_ids = {c.doc_id for c in chunks}
    result_ids = {chunk.doc_id for chunk, score in results}

    assert result_ids.issubset(indexed_ids)


@given(st.lists(chunk_strategy, min_size=5, max_size=20))
def test_top_limit_respected(chunks):
    """search(top=k) никогда не возвращает больше k результатов."""
    index = BM25Index()
    for chunk in chunks:
        index.add(chunk)

    for top in [1, 3, 5, 10]:
        results = index.search(chunks[0].text[:10], top=top)
        assert len(results) <= top


@given(chunk_strategy)
def test_empty_query_returns_empty(chunk):
    """Пустой запрос возвращает пустой список."""
    index = BM25Index()
    index.add(chunk)

    results = index.search("", top=10)
    assert len(results) == 0


@given(st.lists(chunk_strategy, min_size=3, max_size=20))
def test_scores_are_non_negative(chunks):
    """Все scores >= 0 (нет отрицательных весов)."""
    index = BM25Index()
    for chunk in chunks:
        index.add(chunk)

    query = chunks[0].text[:20]
    results = index.search(query, top=10)

    for chunk, score in results:
        assert score >= 0.0


@given(st.lists(chunk_strategy, min_size=2, max_size=10))
def test_repeated_searches_deterministic(chunks):
    """Повторные поиски одного запроса дают одинаковые результаты."""
    index = BM25Index()
    for chunk in chunks:
        index.add(chunk)

    query = chunks[0].text[:20]

    results1 = index.search(query, top=5)
    results2 = index.search(query, top=5)

    # Должны быть идентичными (порядок и scores)
    assert len(results1) == len(results2)
    for (c1, s1), (c2, s2) in zip(results1, results2):
        assert c1.doc_id == c2.doc_id
        assert abs(s1 - s2) < 0.0001
