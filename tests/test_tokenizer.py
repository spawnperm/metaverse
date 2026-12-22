"""Тесты токенизатора."""

from wiki_core.index.tokenizer import tokenize


def test_tokenizes_latin_and_cyrillic():
    tokens = tokenize("Hello мир Python3 тест")
    assert "hello" in tokens
    assert "мир" in tokens
    assert "python3" in tokens
    assert "тест" in tokens


def test_drops_short_tokens():
    tokens = tokenize("a bb ccc")
    assert "a" not in tokens  # длина < 2
    assert "bb" in tokens
    assert "ccc" in tokens


def test_lowercases():
    assert tokenize("ABC") == ["abc"]


def test_empty_string():
    assert tokenize("") == []
