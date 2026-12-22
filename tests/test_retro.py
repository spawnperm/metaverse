"""Тесты ретроспективы: парсинг записей и обнаружение проблем."""

from datetime import date

from wiki_core.models import Status
from wiki_core.retro.analyzer import analyze_solutions, parse_record


def _write_record(dirpath, number, title, status, rec_date, tags="a, b"):
    (dirpath / f"{number:03d}-{title[:10]}.md").write_text(
        f"# Решение {number}: {title}\nДата: {rec_date.isoformat()} · Статус: {status} · Теги: {tags}\n\n"
        f"**Проблема**: test\n**Решение**: test\n",
        encoding="utf-8",
    )


def test_parse_record(tmp_path):
    _write_record(tmp_path, 1, "Первое решение", "проверено", date(2026, 1, 15))
    rec = parse_record(next(tmp_path.glob("*.md")))
    assert rec.number == 1
    assert rec.status == Status.VERIFIED
    assert rec.recorded == date(2026, 1, 15)
    assert rec.tags == ("a", "b")


def test_analyze_finds_hypothesis(tmp_path):
    _write_record(tmp_path, 1, "Гипотетическое", "гипотеза", date.today())
    report = analyze_solutions(tmp_path)
    assert not report.ok
    kinds = [i.kind for i in report.issues]
    assert "hypothesis" in kinds


def test_analyze_refuted_without_replacement(tmp_path):
    _write_record(tmp_path, 1, "Устаревший метод", "опровергнуто", date(2026, 1, 1))
    report = analyze_solutions(tmp_path)
    kinds = [i.kind for i in report.issues]
    assert "refuted_no_replacement" in kinds


def test_analyze_clean_directory(tmp_path):
    _write_record(tmp_path, 1, "Новое решение", "проверено", date.today())
    report = analyze_solutions(tmp_path)
    assert report.ok
    assert report.total == 1


def test_report_render(tmp_path):
    _write_record(tmp_path, 1, "Тест", "гипотеза", date.today())
    report = analyze_solutions(tmp_path)
    text = report.render()
    assert "РЕТРОСПЕКТИВА" in text
    assert "hypothesis" in text
