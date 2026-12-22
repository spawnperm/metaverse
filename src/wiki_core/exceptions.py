"""Доменные исключения wiki-core.

Иерархия позволяет CLI/CI ловить конкретные классы ошибок
вместо перехвата всех Exception и гадания по сообщениям.
"""

from __future__ import annotations


class WikiCoreError(Exception):
    """Базовый класс всех ошибок wiki-core."""


class IndexError_(WikiCoreError):
    """Индекс не найден или повреждён."""

    def __init__(self, path: str, hint: str = "выполните wiki-index"):
        self.path = path
        self.hint = hint
        super().__init__(f"индекс не найден: {path}. {hint}")


class RecordParseError(WikiCoreError):
    """Не удалось распарсить ADR-запись (отсутствуют обязательные поля)."""

    def __init__(self, path: str, missing: list[str]):
        self.path = path
        self.missing = missing
        super().__init__(f"запись {path}: отсутствуют поля {missing}")


class ConfigValidationError(WikiCoreError):
    """Конфиг агента содержит literal-секрет или невалидную структуру."""

    def __init__(self, path: str, reason: str):
        self.path = path
        self.reason = reason
        super().__init__(f"конфиг {path}: {reason}")


class SecretFoundError(WikiCoreError):
    """Сканер обнаружил секрет (используется как critical-gate в CI)."""

    def __init__(self, hits_count: int, critical_count: int):
        self.hits_count = hits_count
        self.critical_count = critical_count
        super().__init__(f"обнаружено {hits_count} секретов ({critical_count} critical)")


class AgentUnavailableError(WikiCoreError):
    """Запрошенный агент не зарегистрирован в AGENT_SESSION_DIRS."""

    def __init__(self, agent: str, available: list[str]):
        self.agent = agent
        self.available = available
        super().__init__(f"агент '{agent}' неизвестен; доступны: {', '.join(available)}")
