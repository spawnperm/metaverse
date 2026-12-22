"""Агент: оркестрация мозга, инструментов и памяти."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from .memory import MemoryStore
from .tools import ToolError, ToolRegistry, build_default_registry

HELP = """Команды:
  /help                 — эта справка
  /tools                — список инструментов
  /calc <выражение>     — арифметика, напр. /calc 2*(3+4)
  /run <код>            — выполнить Python-код (подпроцесс, таймаут)
  /search <запрос>      — веб-поиск (нужен провайдер)
  /remember <текст>     — сохранить факт в память
  /recall [запрос]      — найти факты в памяти
  /forget <id>          — удалить факт
  /quit                 — выход (в REPL)
"""

FALLBACK = ("Я референсный агент metaverse: считаю, выполняю код, ищу и помню. "
            "Наберите /help — список команд. Для свободного диалога подключите LLM-мозг (--llm).")


class Brain(Protocol):
    def respond(self, message: str, registry: ToolRegistry) -> str:
        ...


class RuleBasedBrain:
    """Детерминированный «мозг» без LLM: маршрутизирует команды в инструменты."""

    _ROUTES = {"/calc": ("calculator", "expression"),
               "/run": ("python_exec", "code"),
               "/search": ("web_search", "query"),
               "/remember": ("memory_remember", "text"),
               "/forget": ("memory_forget", "item_id")}

    def _call(self, registry: ToolRegistry, name: str, **kwargs) -> str:
        try:
            return registry.call(name, **kwargs)
        except ToolError as exc:
            return f"Ошибка: {exc}"

    def respond(self, message: str, registry: ToolRegistry) -> str:
        msg = message.strip()
        if not msg:
            return "Пустое сообщение. /help — список команд."
        if msg in ("/help", "help", "?"):
            return HELP
        if msg == "/tools":
            return "\n".join(f"{s['name']}: {s['description']}" for s in registry.specs())
        head, _, rest = msg.partition(" ")
        rest = rest.strip()
        if head in self._ROUTES:
            tool, param = self._ROUTES[head]
            if not rest:
                return f"Укажите аргумент: {head} <...>"
            return self._call(registry, tool, **{param: rest})
        if head == "/recall":
            return self._call(registry, "memory_recall", **({"query": rest} if rest else {}))
        low = msg.lower()
        for prefix in ("посчитай", "сколько будет", "calc"):
            if low.startswith(prefix):
                expr = msg[len(prefix):].strip().rstrip("?.")
                if expr:
                    return self._call(registry, "calculator", expression=expr)
        if low.startswith("запомни"):
            text = msg[len("запомни"):].strip()
            if text:
                return self._call(registry, "memory_remember", text=text)
        return FALLBACK


@dataclass
class Turn:
    role: str
    content: str


class Agent:
    def __init__(self, registry: ToolRegistry | None = None,
                 memory: MemoryStore | None = None,
                 brain: Brain | None = None,
                 name: str = "assistant_agent") -> None:
        self.memory = memory or MemoryStore()
        self.registry = registry or build_default_registry(self.memory)
        self.brain = brain or RuleBasedBrain()
        self.name = name
        self.history: list[Turn] = []

    def run(self, message: str) -> str:
        self.history.append(Turn("user", message))
        try:
            answer = self.brain.respond(message, self.registry)
        except (ToolError, ValueError) as exc:
            answer = f"Ошибка: {exc}"
        self.history.append(Turn("assistant", answer))
        return answer
