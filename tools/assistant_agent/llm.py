"""LLM-«мозг» через OpenAI-compatible API (RouterAI и др.).

Ключ берётся ТОЛЬКО из переменных окружения (ROUTERAI_API_KEY / OPENAI_API_KEY).
Никаких ключей в коде и конфигах репозитория (wiki/solutions/005-keys-security.md).
Одноходовый режим; function-calling цикл — точка расширения (docs/assistant-architecture.md).
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request

from .tools import ToolError, ToolRegistry

DEFAULT_BASE_URL = "https://routerai.ru/api/v1"
DEFAULT_MODEL = "deepseek/deepseek-v3.2-exp"

_SYSTEM_TEMPLATE = (
    "Ты — агент экосистемы metaverse. Отвечай кратко и по делу на языке пользователя. "
    "Доступные инструменты (вызываются командами /calc, /run, /search, /remember, /recall):\n"
    "{tools}\n"
    "Если задачу решает инструмент — предложи точную команду. "
    "Не выдумывай факты и никогда не раскрывай секреты."
)


class OpenAICompatBrain:
    def __init__(self, model: str | None = None, base_url: str | None = None,
                 api_key: str | None = None, timeout: float = 60.0) -> None:
        self.base_url = (base_url
                         or os.environ.get("ROUTERAI_BASE_URL")
                         or os.environ.get("OPENAI_BASE_URL")
                         or DEFAULT_BASE_URL).rstrip("/")
        self.api_key = (api_key
                        or os.environ.get("ROUTERAI_API_KEY")
                        or os.environ.get("OPENAI_API_KEY"))
        self.model = model or os.environ.get("ROUTERAI_MODEL") or DEFAULT_MODEL
        self.timeout = timeout

    def respond(self, message: str, registry: ToolRegistry) -> str:
        if not self.api_key:
            raise ToolError("API-ключ не задан: экспортируйте ROUTERAI_API_KEY или OPENAI_API_KEY")
        tools_desc = "\n".join(f"- {s['name']}: {s['description']}" for s in registry.specs())
        payload = {"model": self.model,
                   "messages": [
                       {"role": "system", "content": _SYSTEM_TEMPLATE.format(tools=tools_desc)},
                       {"role": "user", "content": message}]}
        req = urllib.request.Request(
            self.base_url + "/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            method="POST",
            headers={"Authorization": "Bearer " + self.api_key,
                     "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", "replace")[:300]
            raise ToolError(f"LLM API HTTP {exc.code}: {body}") from None
        except Exception as exc:
            raise ToolError(f"LLM API недоступен: {exc}") from None
        try:
            return data["choices"][0]["message"]["content"] or "[пустой ответ модели]"
        except (KeyError, IndexError, TypeError):
            raise ToolError("неожиданный формат ответа LLM API") from None
