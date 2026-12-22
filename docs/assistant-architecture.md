# Архитектура референсного агента (tools/assistant_agent)

## Место в экосистеме (слои из architecture.md)
| Слой экосистемы | Вклад этого компонента |
|---|---|
| Skills | `skills/assistant-capabilities/SKILL.md` — декларация «когда и как» |
| Wiki | `wiki/solutions/007-assistant-agent.md` — журнал решения; MemoryStore повторяет паттерн атомарных записей |
| Tools | пакет `tools/assistant_agent/` — исполняемая реализация (stdlib-only) |
| Configs | ключи/модели только через env (`ROUTERAI_API_KEY`, `ROUTERAI_MODEL`, `ROUTERAI_BASE_URL`) |
| Docs | `docs/assistant-{skills,tools,rules,architecture}.md` |

## Внутреннее устройство
```
пользователь ──> cli.py (REPL | --once) ──> Agent.run(message)
                                              │
                                              ├── Brain (протокол respond)
                                              │     ├── RuleBasedBrain    — детерминированный, офлайн
                                              │     └── OpenAICompatBrain — RouterAI/любой OpenAI-compatible
                                              │
                                              ├── ToolRegistry.call(name, **args)
                                              │     ├── calculator       — AST-whitelist арифметика
                                              │     ├── python_exec      — подпроцесс -I -S, таймаут
                                              │     ├── web_search       — SearchProvider (офлайн-заглушка)
                                              │     └── memory_remember / memory_recall / memory_forget
                                              │
                                              ├── MemoryStore (JSON, атомарная запись .tmp→replace)
                                              └── history: list[Turn(role, content)]
```

## Точки расширения
1. **Function-calling цикл**: заменить одноходовый `OpenAICompatBrain` на цикл
   «модель → tool_call → результат → модель» поверх `ToolRegistry.specs()`.
2. **Реальный поиск**: реализовать `SearchProvider.search(query, limit)` (SerpAPI/DDG/свой индекс)
   и передать в `build_default_registry(memory, search_provider=...)`.
3. **Настоящая песочница**: `python_exec` запускать в контейнере (docker/gVisor/nsjail),
   с лимитами CPU/RAM/сети; подпроцесс — только для доверенного кода.
4. **Память**: SQLite/векторный индекс; BM25-поиск по аналогии с `wiki/build_index.py`.
5. **Импорт сессий**: скармливать находки агента в MemoryStore по аналогии с `wiki/import_sessions.py`.

## Контур безопасности
- Ключи только из env; в репо нет и не должно быть literal секретов (правило 005).
- `calculator` не использует `eval`: обход AST с белым списком узлов, лимит длины и степени.
- `python_exec`: таймаут, обрезка вывода, изолированный режим интерпретатора; НЕ граница безопасности.
- Ошибки инструментов типизированы (`ToolError`) и не валят агента.

## Проверка
```bash
PYTHONPATH=tools python3 -m unittest discover -s tools/assistant_agent/tests -v   # 21 тест
python3 tools/assistant_agent/examples/demo.py                                    # офлайн-демо
```
