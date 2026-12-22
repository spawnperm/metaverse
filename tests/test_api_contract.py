"""Контрактные тесты публичного API wiki-core.

Фиксируют сигнатуры из docs/api.md: изменение любого из них = breaking change,
который должен явно обновить контракт + CHANGELOG + ADR. эти тесты падают при
несанкционированном изменении — защита потребителей пакета.
"""

import inspect


def test_models_status_values():
    from wiki_core.models import Status

    assert {s.value for s in Status} == {"проверено", "гипотеза", "опровергнуто", "черновик"}


def test_solution_record_fields_frozen():
    from dataclasses import fields, is_dataclass

    from wiki_core.models import SolutionRecord

    assert is_dataclass(SolutionRecord)
    names = {f.name for f in fields(SolutionRecord)}
    expected = {"number", "title", "status", "recorded", "tags", "body", "source", "path"}
    assert expected <= names, f"пропали поля: {expected - names}"


def test_bm25_signatures():
    from wiki_core.index.bm25 import BM25Index

    sig = inspect.signature(BM25Index.__init__)
    assert "k1" in sig.parameters and sig.parameters["k1"].default == 1.5
    assert "b" in sig.parameters and sig.parameters["b"].default == 0.75
    # методы существуют и принимает аргументы
    assert callable(getattr(BM25Index, "add", None))
    assert callable(getattr(BM25Index, "search", None))
    search_sig = inspect.signature(BM25Index.search)
    assert "query" in search_sig.parameters
    assert "top" in search_sig.parameters


def test_builder_functions_exist():
    from wiki_core.index.builder import build_index, chunk_markdown, search

    assert callable(build_index) and callable(search) and callable(chunk_markdown)
    # search возвращает list[tuple[Chunk, float]] — проверка через вызов на пустом индексе не нужна,
    # Contracts фиксируются типами в docs/api.md; здесь — только наличие и вызываемость


def test_exceptions_hierarchy():
    from wiki_core.exceptions import (
        AgentUnavailableError,
        ConfigValidationError,
        IndexError_,
        RecordParseError,
        SecretFoundError,
        WikiCoreError,
    )

    for exc in (
        IndexError_,
        RecordParseError,
        ConfigValidationError,
        SecretFoundError,
        AgentUnavailableError,
    ):
        assert issubclass(exc, WikiCoreError), f"{exc.__name__} должен наследовать WikiCoreError"


def test_health_report_contract():
    from wiki_core.health.checker import Check, HealthReport

    r = HealthReport()
    assert hasattr(r, "healthy") and hasattr(r, "warnings") and hasattr(r, "render")
    c = Check(name="x", ok=True)
    assert c.severity == "info"  # дефолтная severity


def test_logging_helpers():
    from wiki_core.logging_setup import get_logger, log_operation, setup_logging

    logger = get_logger("test.contract")
    assert logger.name == "test.contract"
    assert callable(setup_logging) and callable(log_operation)


def test_security_rules_count_grew():
    """Сканер должен покрывать минимум 14 правил (рост после v0.3.0)."""
    from wiki_core.security import SECRET_RULES

    assert len(SECRET_RULES) >= 14, f"правил только {len(SECRET_RULES)}, ожидалось >= 14"


def test_cli_colors_no_color_respected(monkeypatch):
    """NO_COLOR отключает цвет даже если TTY."""
    monkeypatch.setenv("NO_COLOR", "1")
    import importlib

    from wiki_core.cli import colors

    importlib.reload(colors)
    assert not colors._USE_COLOR
    assert colors.c("31", "x") == "x"
    # восстановление для других тестов
    monkeypatch.delenv("NO_COLOR")
    importlib.reload(colors)
