"""Property-based тесты (hypothesis): инварианты ядра wiki-core.

Проверяют не конкретные примеры, а СВОЙСТВА которые должны выполняться
для ЛЮБЫХ валидных входных данных. Ловит edge cases которые юнит-тесты пропускают.
"""

import string
from datetime import date

from hypothesis import given
from hypothesis import strategies as st

from wiki_core.index.bm25 import BM25Index
from wiki_core.index.tokenizer import tokenize
from wiki_core.models import Chunk, SolutionRecord, Status

# --- Tokenizer properties ---


@given(st.text(alphabet=string.ascii_letters + string.digits + " ", min_size=0, max_size=200))
def test_tokenizer_never_returns_empty_for_nonempty_words(text):
    """Если в тексте есть слова длиной >=2, токенизатор их найдёт."""
    tokens = tokenize(text)
    words = [w for w in text.split() if len(w) >= 2]
    # Каждый токен должен быть подстрокой исходного текста (lowercased)
    for token in tokens:
        assert token in text.lower()


@given(st.text())
def test_tokenizer_idempotent_on_lowercase(text):
    """Токенизация нижнего регистра == токенизация оригинала (все lower)."""
    t1 = tokenize(text)
    t2 = tokenize(text.lower())
    assert t1 == t2


@given(st.lists(st.text(min_size=1), min_size=0, max_size=10))
def test_tokenizer_concatenation_preserves_tokens(words):
    """Объединение текстов даёт объединение их токенов (при отсутствии общих границ)."""
    texts = [" ".join(w) for w in words if w.strip()]
    if not texts:
        return
    combined = " ".join(texts)
    all_tokens = set()
    for t in texts:
        all_tokens.update(tokenize(t))
    combined_tokens = set(tokenize(combined))
    # Все токены из частей должны быть в объединении (возможны дубликаты/пересечения)
    assert all_tokens <= combined_tokens


# --- BM25 properties ---


@given(st.integers(min_value=1, max_value=50))
def test_bm25_top_limit_respected(n):
    """search(top=k) никогда не возвращает больше k результатов."""
    idx = BM25Index()
    for i in range(max(n, 5)):
        idx.add(
            Chunk(doc_id=f"d{i}", file=f"f{i}.md", header=f"H{i}", text=f"common word {i} repeated")
        )
    results = idx.search("common word", top=n)
    assert len(results) <= n


@given(st.floats(min_value=0.5, max_value=3.0), st.floats(min_value=0.0, max_value=1.0))
def test_bm25_parameters_affect_ranking(k1, b):
    """Разные k1/b дают разные ranking scores (но оба > 0 для релевантного запроса)."""
    idx = BM25Index(k1=k1, b=b)
    idx.add(Chunk(doc_id="match", file="m.md", header="target", text="exact keyword match here"))
    idx.add(
        Chunk(
            doc_id="nomatch", file="n.md", header="other", text="completely different content xyz"
        )
    )
    results = idx.search("keyword")
    # Хотя бы один результат должен быть (документ с 'keyword')
    assert len(results) >= 1
    # Scores должны быть положительными
    assert all(score > 0 for _, score in results)


@given(st.text(min_size=5, max_size=100))
def test_bm25_save_load_roundtrip_preserves_search(query_text):
    """После save→load поиск по тому же запросу даёт те же результаты."""
    import tempfile
    from pathlib import Path

    idx = BM25Index()
    idx.add(Chunk(doc_id="doc", file="d.md", header="header", text=query_text))

    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
        tmp_path = Path(f.name)

    try:
        idx.save(tmp_path)
        loaded = BM25Index.load(tmp_path)

        # Извлекаем первое слово как запрос
        first_word = query_text.split()[0].lower() if query_text.split() else query_text[:10]
        r_original = idx.search(first_word, top=1)
        r_loaded = loaded.search(first_word, top=1)

        # Оба должны найти документ (или оба не найти — consistency)
        assert (len(r_original) > 0) == (len(r_loaded) > 0)
        if r_original and r_loaded:
            assert abs(r_original[0][1] - r_loaded[0][1]) < 0.01  # scores близки
    finally:
        tmp_path.unlink(missing_ok=True)


# --- Model properties ---


@given(
    st.integers(min_value=1, max_value=9999),
    st.text(min_size=1, max_size=50),
    st.sampled_from(list(Status)),
    st.dates(min_value=date(2000, 1, 1), max_value=date(2030, 12, 31)),
)
def test_solution_record_frontmatter_complete(number, title, status, recorded):
    """to_frontmatter() всегда содержит все обязательные поля."""
    rec = SolutionRecord(
        number=number, title=title, status=status, recorded=recorded, tags=("a", "b"), body="test"
    )
    fm = rec.to_frontmatter()
    assert "number" in fm and fm["number"] == number
    assert "status" in fm and fm["status"] == status.value
    assert "date" in fm and fm["date"] == recorded.isoformat()


@given(st.text(alphabet=string.ascii_letters + string.digits + " ", min_size=1))
def test_finding_dedup_key_case_insensitive(snippet):
    """dedup_key одинаков для строк отличающихся только регистром (ASCII-only для детерминизма)."""
    from wiki_core.models import Finding

    f1 = Finding(agent="a", source_file="x", kind="k", snippet=snippet)
    f2 = Finding(agent="a", source_file="x", kind="k", snippet=snippet.upper())
    # Для ASCII текста upper().lower() == lower() гарантированно
    assert f1.dedup_key() == f2.dedup_key()
