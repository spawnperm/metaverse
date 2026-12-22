# assistant_agent — референсный агент экосистемы metaverse

Мини-агент на чистом stdlib Python (без зависимостей): реестр инструментов, долговременная
память, офлайн-«мозг» на правилах и опциональный LLM-«мозг» через OpenAI-compatible API
(RouterAI и др.). Фиксирует в коде возможности облачного ассистента:
см. `skills/assistant-capabilities/SKILL.md` и `docs/assistant-*.md`.

## Состав
```
assistant_agent/
├── agent.py     # Agent, Brain-протокол, RuleBasedBrain (офлайн-роутинг команд)
├── tools.py     # ToolRegistry, calculator (AST), python_exec, web_search, memory_*
├── memory.py    # MemoryStore: JSON, теги, поиск, атомарная запись
├── llm.py       # OpenAICompatBrain: RouterAI/OpenAI-compatible, ключ только из env
├── cli.py       # REPL и headless (--once), флаги --llm/--model/--base-url/--no-exec
├── examples/demo.py
└── tests/       # unittest: инструменты, память, агент (21 тест)
```

## Быстрый старт (из корня репозитория)
```bash
python3 tools/assistant_agent/examples/demo.py                      # демо без ключей
PYTHONPATH=tools python3 -m assistant_agent --once "/calc 2*(3+4)"  # → 14
PYTHONPATH=tools python3 -m assistant_agent                         # REPL: /help
PYTHONPATH=tools python3 -m unittest discover -s tools/assistant_agent/tests -v
```

## LLM-режим (RouterAI)
```bash
source ~/.config/api-keys/routerai.env    # ROUTERAI_API_KEY; файл 600, см. wiki/solutions/005
PYTHONPATH=tools python3 -m assistant_agent --llm --model deepseek/deepseek-v3.2-exp
# либо: --base-url https://routerai.ru/api/v1  (по умолчанию берётся из env/дефолта)
```

## Инструменты
| Имя | Назначение | Параметры (* — обязательные) |
|---|---|---|
| calculator | арифметика без eval (AST-whitelist) | expression* |
| python_exec | код в подпроцессе `-I -S` с таймаутом | code* |
| web_search | поиск через подключаемого SearchProvider | query*, limit |
| memory_remember | сохранить факт (теги через запятую) | text*, tags |
| memory_recall | поиск фактов (пустой запрос = все) | query |
| memory_forget | удалить факт по id | item_id* |

## Ограничения и безопасность
- `python_exec` — не секьюрити-песочница; для недоверенного кода нужен контейнер.
- `web_search` по умолчанию офлайн: подключите реальный провайдер (docs/assistant-architecture.md).
- Ключи только из env; секреты не попадают ни в память, ни в логи.
