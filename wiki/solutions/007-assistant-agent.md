# Решение 007: облачный ассистент — навыки, правила и референсный агент в репо
Дата: 2026-12-22 · Статус: ✅ проверено · Теги: agents, skills, tools, python, routerai, security

**Проблема**: возможности облачного ассистента (навыки/инструменты/правила) жили только
внутри сессии и не были зафиксированы в экосистеме; не было офлайн-шаблона агента
для бутстрапа новых проектов.

**Решение**: добавлены (без изменения существующих навыков):
- `skills/assistant-capabilities/SKILL.md` — декларация навыка по шаблону студии;
- `docs/assistant-skills.md`, `docs/assistant-tools.md`, `docs/assistant-rules.md`,
  `docs/assistant-architecture.md` — обобщённые публичные описания (не дословные внутренние инструкции);
- `tools/assistant_agent/` — референсный агент на чистом stdlib: ToolRegistry, MemoryStore (JSON),
  calculator (AST-whitelist, без eval), python_exec (подпроцесс -I -S, таймаут),
  web_search (подключаемый SearchProvider), RuleBasedBrain (офлайн) и OpenAICompatBrain (RouterAI, ключ из env);
- README.md — дерево репо дополнено новыми пунктами.

Команды проверки (из корня репо):
```bash
PYTHONPATH=tools python3 -m unittest discover -s tools/assistant_agent/tests -v   # 21 тест, OK
python3 tools/assistant_agent/examples/demo.py                                    # офлайн-демо
PYTHONPATH=tools python3 -m assistant_agent --once "/calc 2*(3+4)"                # → 14
```

**Где применимо**: бутстрап новых агентов студии; шаблон SKILL.md + tools + docs одним коммитом;
офлайн-автоматизация без LLM-ключа; интеграция LLM через RouterAI (решение 003) с ключами по решению 005.

**Грабли/нюансы**: raw.githubusercontent.com из песочницы может давать connection reset —
надёжнее читать файлы через API `GET /repos/.../contents/...` с Accept `application/vnd.github.raw+json`.
Подпроцесс — не граница безопасности: для недоверенного кода нужен контейнер.

**Источник**: личный тест (unittest 21/21 OK, demo, headless) в сессии 2026-12-22; код в `tools/assistant_agent/`.
