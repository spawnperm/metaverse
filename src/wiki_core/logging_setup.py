"""Настройка логирования wiki-core.

Стандартный подход: библиотека не вызывает logging.basicConfig() сама —
это делает приложение (CLI). Здесь только фабрика конфигурации + хелперы.
"""

from __future__ import annotations

import logging
import os
import sys


def get_logger(name: str = "wiki_core") -> logging.Logger:
    """Возвращает именованный логгер (настраивается вызывающим кодом)."""
    return logging.getLogger(name)


def setup_logging(level: str | None = None, json_format: bool = False) -> None:
    """Настраивает root-логгер для CLI-приложений.

    level: DEBUG/INFO/WARNING/ERROR (default: из env WIKI_LOG_LEVEL или INFO)
    json_format: True → JSON-строки (для агрегаторов логов); False → человекочитаемый вывод
    """
    level_name = (level or os.environ.get("WIKI_LOG_LEVEL", "INFO")).upper()
    level_num = getattr(logging, level_name, logging.INFO)

    if json_format:
        fmt = '{"ts":"%(asctime)s","level":"%(levelname)s","logger":"%(name)s","msg":"%(message)s"}'
    else:
        fmt = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"

    handler = logging.StreamHandler(sys.stderr)  # логи в stderr, данные в stdout — не ломают пайпы
    handler.setFormatter(logging.Formatter(fmt, datefmt="%Y-%m-%dT%H:%M:%S"))

    root = logging.getLogger()
    root.setLevel(level_num)
    root.handlers.clear()
    root.addHandler(handler)


def log_operation(logger: logging.Logger, operation: str, **context) -> None:
    """Логирует операцию с ключевыми полями контекста (удобно для grep/аналитики)."""
    ctx = " ".join(f"{k}={v}" for k, v in context.items())
    logger.info(f"{operation} {ctx}".strip())
