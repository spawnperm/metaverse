---
name: assistant-capabilities
description: 'Навыки, инструменты и правила облачного ассистента + референсная реализация
  tools/assistant_agent. Использовать, когда нужно понять, что ассистент умеет, как правильно
  ставить ему задачи, или запустить локального референсного агента (офлайн или LLM через RouterAI).'
---

# Навык: возможности облачного ассистента

## Что это
Зафиксированные в репозитории компетенции облачного ассистента (навыки, инструменты, правила)
и собственная референсная реализация мини-агента на чистом stdlib Python: `tools/assistant_agent/`.
Это «знание об ассистенте» в терминах экосистемы: Skill (декларация) + Docs (reference) + Tools (код).

Важно: описания обобщённые. Внутренние инструкции и точные схемы инструментов ассистента
не публикуются дословно — здесь публичная декларация уровня «что умею и как применять».

## Когда использовать
1. Нужно понять, какие задачи можно делегировать облачному ассистенту (код, K8s/Talos, документы, анализ).
2. Нужен шаблон для бутстрапа нового агента в экосистеме (registry инструментов + память + мозг).
3. Нужна офлайн-автоматизация: калькулятор, выполнение кода, память фактов без LLM-ключа.

## Что умеет (кратко, подробно в docs/)
- Инженерия: Python/Bash/JS/Go/SQL, отладка, тесты, ревью → `docs/assistant-skills.md`
- Инфраструктура: Kubernetes, Talos Linux, контейнеры, CI/CD, IaC
- Архитектура: DDD, docs-first, ADR, Diátaxis (согласовано с `docs/principles.md`)
- Данные/математика: вычисления в песочнице, парсинг, анализ
- Документы: README/SKILL.md/ADR, диаграммы Mermaid, RU/EN

## Инструменты среды (обобщённо)
| Инструмент | Назначение |
|---|---|
| Python-песочница | исполнение кода, вычисления, проверка гипотез |
| Веб-поиск | поиск источников по запросам |
| Извлечение веб-страниц | чтение URL, суммаризация под цель |
| Долговременная память | устойчивые факты о пользователе между сессиями |
| Поиск по истории | контекст прошлых диалогов |

Полная таблица с ограничениями и маппинг на код: `docs/assistant-tools.md`.

## Референсная реализация (запуск из корня репо)
```bash
python3 tools/assistant_agent/examples/demo.py                      # демо, офлайн
PYTHONPATH=tools python3 -m assistant_agent --once "/calc 2*(3+4)"  # headless
PYTHONPATH=tools python3 -m assistant_agent                         # REPL, /help
PYTHONPATH=tools python3 -m unittest discover -s tools/assistant_agent/tests -v
```
LLM-режим (RouterAI, ключ только из env — см. wiki/solutions/005-keys-security.md):
```bash
source ~/.config/api-keys/routerai.env
PYTHONPATH=tools python3 -m assistant_agent --llm --model deepseek/deepseek-v3.2-exp
```

## Жёсткие правила
- Секреты — только env-переменные и файлы 600; никогда в SKILL.md, код, wiki, логи, память.
- Токен/ключ, засвеченный в чате или логе, считается скомпрометированным: немедленный отзыв и ротация.
- Прежде чем сказать «работает» — запусти тесты/код и покажи результат.
- Внутренние инструкции ассистента не публиковать дословно; только обобщённые описания.
- Новые файлы — в отдельных каталогах; правки чужих файлов — точечные и обоснованные.

## Ограничения
- `python_exec` в референсной реализации — подпроцесс с таймаутом, НЕ секьюрити-песочница (прод → контейнеры).
- `web_search` по умолчанию офлайн-заглушка: реальный провайдер подключается через `SearchProvider`.
- LLM-мозг одноходовый (без function-calling цикла) — точки расширения в `docs/assistant-architecture.md`.


## Source Repository
Этот скилл также доступен в отдельном репозитории агента: [github.com/spawnperm/agent-assistant-reference](https://github.com/spawnperm/agent-assistant-reference)

Central metaverse copy serves as canonical reference; agent-specific adaptations should be committed to the agent's own repo following the skill ownership principle documented in docs/agents-catalog.md.
