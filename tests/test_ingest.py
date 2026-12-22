"""Тесты импорта сессий: извлечение находок, дедупликация."""
from wiki_core.ingest.sessions import extract_findings, Finding
from wiki_core.models import Finding as F


def test_extract_finds_solution_pattern():
    text = "x" * 50 + "\nРешение: использовать Kroki для рендеринга диаграмм без браузера\n" + "y" * 50
    findings = extract_findings(text)
    kinds = [f.kind for f in findings]
    assert "решение" in kinds


def test_extract_finds_problem_pattern():
    text = "error occurred while installing package failed with exit code"
    findings = extract_findings(text)
    assert any(f.kind == "проблема" for f in findings)


def test_snippet_truncated():
    long_text = "оказалось что " + "длинный текст " * 100
    findings = extract_findings(long_text)
    assert all(len(f.snippet) <= 300 for f in findings)


def test_dedup_key_stable():
    f1 = Finding(agent="a", source_file="x", kind="k", snippet="ОДИНАКОВЫЙ ТЕКСТ фрагмент")
    f2 = Finding(agent="b", source_file="y", kind="k", snippet="одинаковый текст фрагмент")
    assert f1.dedup_key() == f2.dedup_key()  # регистронезависимый


def test_short_snippets_ignored():
    findings = extract_findings("решение ок")  # < 15 символов
    assert findings == []
