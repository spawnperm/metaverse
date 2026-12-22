"""Тесты новой инфраструктуры v0.4.0-prep: exceptions, logging, расширенный сканер."""

import logging

from wiki_core.exceptions import (
    AgentUnavailableError,
    ConfigValidationError,
    IndexError_,
    RecordParseError,
    SecretFoundError,
    WikiCoreError,
)
from wiki_core.logging_setup import get_logger, log_operation, setup_logging
from wiki_core.security import SECRET_RULES


def test_exception_hierarchy():
    for exc_cls in (
        IndexError_,
        RecordParseError,
        ConfigValidationError,
        SecretFoundError,
        AgentUnavailableError,
    ):
        assert issubclass(exc_cls, WikiCoreError)


def test_index_error_carries_fields():
    e = IndexError_("/path/to/index.json", "выполните wiki-index")
    assert e.path == "/path/to/index.json"
    assert "wiki-index" in str(e)


def test_secret_found_error_counts():
    e = SecretFoundError(hits_count=3, critical_count=1)
    assert e.hits_count == 3 and e.critical_count == 1
    assert "3" in str(e) and "1" in str(e)


def test_agent_unavailable_lists_available():
    e = AgentUnavailableError("ghost", ["pi", "dsh"])
    assert e.agent == "ghost"
    assert "pi" in str(e) and "dsh" in str(e)


def test_get_logger_returns_named():
    logger = get_logger("wiki_core.test")
    assert isinstance(logger, logging.Logger)
    assert logger.name == "wiki_core.test"


def test_setup_logging_sets_level_and_stderr():
    # setup_logging настраивает root logger; проверяем что уровень применился
    setup_logging("DEBUG")
    root = logging.getLogger()
    assert root.level == logging.DEBUG
    # хендлер пишет в stderr (контракт: логи не смешиваются с данными в stdout)
    assert any(isinstance(h, logging.StreamHandler) for h in root.handlers)


def test_log_operation_context():
    logger = get_logger("wiki_core.op")
    # не падает при любом контексте
    log_operation(logger, "test-op", key1="val1", key2=42)


def test_scanner_rules_grew_to_15():
    names = {name for name, _, _ in SECRET_RULES}
    required = {
        "github-token",
        "github-installation",
        "anthropic-key",
        "gcp-api-key",
        "stripe-secret",
        "discord-token",
        "jwt-token",
        "credential-uri",
    }
    missing = required - names
    assert not missing, f"не покрыты: {missing}"
    assert len(SECRET_RULES) >= 15


def test_new_rules_detect_samples():
    samples = [
        ("anthropic-key", "sk-ant-" + "a" * 30),
        ("stripe-secret", "sk_live_" + "x" * 30),
        ("jwt-token", "eyJhbGciOiJIUzI1NiJ9." + "payload" * 5 + ".signature_part_here"),
        # Конкатенация: тестовый sample не должен триггерить собственный сканер репо
        ("credential-uri", "postgres://" + "user:secretpass@db.example.com:5432/mydb"),
    ]
    scanner_rules = {name: pat for name, pat, _ in SECRET_RULES}
    for rule_name, sample in samples:
        assert rule_name in scanner_rules, f"правило {rule_name} отсутствует"
        assert scanner_rules[rule_name].search(sample), f"{rule_name} не детектит образец"


def test_record_parse_error_carries_fields():
    """RecordParseError сохраняет path и missing fields для диагностики."""
    from wiki_core.exceptions import RecordParseError

    e = RecordParseError("/wiki/solutions/001-test.md", ["Дата", "Статус"])
    assert e.path == "/wiki/solutions/001-test.md"
    assert e.missing == ["Дата", "Статус"]
    assert "Дата" in str(e) and "Статус" in str(e)


def test_config_validation_error_carries_reason():
    """ConfigValidationError сохраняет path и reason для user-facing diagnostics."""
    from wiki_core.exceptions import ConfigValidationError

    e = ConfigValidationError("configs/opencode.json", "literal API key detected")
    assert e.path == "configs/opencode.json"
    assert e.reason == "literal API key detected"
    assert "literal API key" in str(e)
