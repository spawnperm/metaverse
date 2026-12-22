"""Инструменты агента: реестр + встроенные реализации (stdlib-only).

Все инструменты возвращают строку; ошибки — ToolError. Секреты в аргументах
инструментов не логируются и не сохраняются.
"""
from __future__ import annotations

import ast
import operator
import subprocess
import sys
from dataclasses import dataclass
from typing import Callable, Protocol

from .memory import MemoryStore


class ToolError(Exception):
    """Типизированная ошибка инструмента (не роняет агента)."""


@dataclass(frozen=True)
class Tool:
    name: str
    description: str
    parameters: dict  # {param: {"type": str, "required": bool, "description": str}}
    handler: Callable[..., str]


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: dict[str, Tool] = {}

    def register(self, tool: Tool) -> None:
        if tool.name in self._tools:
            raise ToolError(f"инструмент уже зарегистрирован: {tool.name}")
        self._tools[tool.name] = tool

    def get(self, name: str) -> Tool:
        if name not in self._tools:
            raise ToolError(f"неизвестный инструмент: {name}")
        return self._tools[name]

    def specs(self) -> list[dict]:
        return [{"name": t.name, "description": t.description, "parameters": t.parameters}
                for t in self._tools.values()]

    def call(self, name: str, **kwargs) -> str:
        tool = self.get(name)
        for pname, spec in tool.parameters.items():
            if spec.get("required") and pname not in kwargs:
                raise ToolError(f"нет обязательного параметра '{pname}' для '{name}'")
        unknown = set(kwargs) - set(tool.parameters)
        if unknown:
            raise ToolError(f"лишние параметры для '{name}': {sorted(unknown)}")
        return tool.handler(**kwargs)


# ---------------------------------------------------------------- calculator
_BIN_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
            ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv,
            ast.Mod: operator.mod, ast.Pow: operator.pow}
_UNARY_OPS = {ast.UAdd: operator.pos, ast.USub: operator.neg}


def _eval_node(node):
    if isinstance(node, ast.Expression):
        return _eval_node(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _BIN_OPS:
        left, right = _eval_node(node.left), _eval_node(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > 512:
            raise ToolError("слишком большая степень (лимит 512)")
        return _BIN_OPS[type(node.op)](left, right)
    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPS:
        return _UNARY_OPS[type(node.op)](_eval_node(node.operand))
    raise ToolError("недопустимый элемент выражения: " + type(node).__name__)


def calculator(expression: str) -> str:
    """Арифметика без eval: обход AST с белым списком узлов."""
    if len(expression) > 200:
        raise ToolError("выражение слишком длинное (лимит 200 символов)")
    try:
        tree = ast.parse(expression, mode="eval")
    except SyntaxError as exc:
        raise ToolError(f"синтаксическая ошибка: {exc.msg}") from None
    try:
        return str(_eval_node(tree))
    except ZeroDivisionError:
        raise ToolError("деление на ноль") from None
    except (OverflowError, ValueError) as exc:
        raise ToolError(f"вычисление не удалось: {exc}") from None


# ---------------------------------------------------------------- python_exec
def make_python_exec(timeout: float = 5.0) -> Callable[..., str]:
    """Код в отдельном процессе (-I -S) с таймаутом. НЕ секьюрити-песочница."""
    def python_exec(code: str) -> str:
        if len(code) > 20_000:
            raise ToolError("код слишком длинный (лимит 20000 символов)")
        try:
            proc = subprocess.run([sys.executable, "-I", "-S", "-c", code],
                                  capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            return f"[timeout after {timeout}s]"
        out = proc.stdout or ""
        if proc.stderr:
            out += "\n[stderr]\n" + proc.stderr
        out = out.strip() or "[no output]"
        if len(out) > 8000:
            out = out[:8000] + "\n[truncated]"
        return f"[exit={proc.returncode}]\n{out}"
    return python_exec


# ---------------------------------------------------------------- web_search
class SearchProvider(Protocol):
    def search(self, query: str, limit: int = 5) -> list[dict]:
        """Вернуть [{"title": ..., "url": ..., "snippet": ...}, ...]."""
        ...


class OfflineSearchProvider:
    """Заглушка по умолчанию: реальный провайдер подключается извне."""

    def search(self, query: str, limit: int = 5) -> list[dict]:
        return [{"title": "offline",
                 "url": "",
                 "snippet": ("Провайдер поиска не подключён; запрос: " + repr(query)
                             + ". Подключите SearchProvider (docs/assistant-architecture.md).")}]


def make_web_search(provider: SearchProvider) -> Callable[..., str]:
    def web_search(query: str, limit: int = 5) -> str:
        results = provider.search(query, limit=limit)
        if not results:
            return "ничего не найдено"
        lines = []
        for i, r in enumerate(results[:limit], 1):
            lines.append(f"{i}. {r.get('title', '')} — {r.get('url', '')}\n   {r.get('snippet', '')}")
        return "\n".join(lines)
    return web_search


# ---------------------------------------------------------------- default registry
def build_default_registry(memory: MemoryStore,
                           search_provider: SearchProvider | None = None,
                           enable_python_exec: bool = True) -> ToolRegistry:
    reg = ToolRegistry()
    reg.register(Tool(
        "calculator", "Безопасный калькулятор арифметических выражений (без eval).",
        {"expression": {"type": "string", "required": True, "description": "напр. 2*(3+4)"}},
        calculator))
    if enable_python_exec:
        reg.register(Tool(
            "python_exec", "Python-код в отдельном процессе с таймаутом (не секьюрити-песочница).",
            {"code": {"type": "string", "required": True, "description": "исходный код"}},
            make_python_exec()))
    reg.register(Tool(
        "web_search", "Веб-поиск через подключаемого провайдера (по умолчанию офлайн-заглушка).",
        {"query": {"type": "string", "required": True, "description": "поисковый запрос"},
         "limit": {"type": "integer", "required": False, "description": "число результатов"}},
        make_web_search(search_provider or OfflineSearchProvider())))

    def remember(text: str, tags: str = "") -> str:
        item = memory.add(text, [t.strip() for t in tags.split(",") if t.strip()])
        return f"сохранено: {item.id}"

    def recall(query: str = "") -> str:
        items = memory.search(query) if query else memory.all()
        if not items:
            return "память пуста (или ничего не найдено)"
        return "\n".join(f"{m.id}: {m.text}" for m in items)

    def forget(item_id: str) -> str:
        return "удалено" if memory.delete(item_id) else "запись не найдена"

    reg.register(Tool(
        "memory_remember", "Сохранить факт в долговременную память (без секретов!).",
        {"text": {"type": "string", "required": True, "description": "факт"},
         "tags": {"type": "string", "required": False, "description": "теги через запятую"}},
        remember))
    reg.register(Tool(
        "memory_recall", "Найти факты в памяти (пустой запрос — все записи).",
        {"query": {"type": "string", "required": False, "description": "подстрока или тег"}},
        recall))
    reg.register(Tool(
        "memory_forget", "Удалить факт из памяти по id.",
        {"item_id": {"type": "string", "required": True, "description": "id записи"}},
        forget))
    return reg
