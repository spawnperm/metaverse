"""Модуль здоровья: проверка готовности экосистемы (агенты, wiki, индексы, ключи)."""

from .checker import Check, HealthReport, check_all

__all__ = ["Check", "HealthReport", "check_all"]
