"""Централизованная поддержка цвета в CLI.

Уважает стандарты доступности:
- NO_COLOR env (https://no-color.org): любой непустой код отключает цвет;
- FORCE_COLOR: принудительное включение (для отладки);
- не-TTY stdout: цвет автоматически выключается (пайпы, редиректы, CI).
"""
from __future__ import annotations

import os
import sys


def _should_color() -> bool:
    if os.environ.get("NO_COLOR"):          # стандарт no-color.org
        return False
    if os.environ.get("FORCE_COLOR"):       # принудительно (отладка)
        return True
    return hasattr(sys.stdout, "isatty") and sys.stdout.isatty()


_USE_COLOR = _should_color()


def c(code: str, text: str) -> str:
    """Оборачивает текст в ANSI-код если цвет разрешён."""
    return f"\033[{code}m{text}\033[0m" if _USE_COLOR else text


# Семантические константы (единый vocab для всех CLI)
OK = lambda t: c("32", t)        # зелёный: успех
WARN = lambda t: c("33", t)      # жёлтый: предупреждение
CRIT = lambda t: c("31", t)      # красный: критично
INFO = lambda t: c("36", t)      # голубой: информация
DIM = lambda t: c("90", t)       # тусклый: второстепенное
BOLD = lambda t: c("1", t)       # жирный: заголовки
