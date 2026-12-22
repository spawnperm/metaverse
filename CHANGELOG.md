# Changelog

Формат: [Keep a Changelog](https://keepachangelog.com/ru/1.1.0/), семантическое версионирование.

## [Unreleased]

### Добавлено
- Навык `skill-creator`: скаффолдер new_skill.py (шаблон SKILL.md + тест-заглушка, kebab-case валидация, запрет перезаписи) + 3 теста.
- Навык `python-sandbox-execution`: bg_run.py (фоновый запуск, wait по маркеру, tail/status) + 3 теста; проверенные грабли песочницы (лимит ~20 с, сброс ФС, fence-транспорт).
- Решения 008 (лимиты песочницы) и 009 (локальные доки pi); DRAFT-черновики обработаны (вердикты ревью, исходники в git-истории).

### Изменено
- CI test-job: pytest по testpaths вместо только tests/ — навыки гоняются в матрице 3.10/3.12/3.13.
- pyproject testpaths дополнены двумя новыми каталогами навыков.
- README, шпаргалка навыков, реестр источников актуализированы.

## [0.3.0] — 2026-12-22

### Добавлено
- Модуль `wiki_core.health`: HealthReport с проверками package/api-key/agents/wiki/configs; CLI `wiki-health` (--json для мониторинга).
- Единый test-runner: conftest.py + testpaths во всех 4 каталогах тестов → **66+ тестов одним pytest-прогоном**.
- Пакет assistant_agent включён в packages.find + CLI entry point `assistant-agent` (чинит ImportError в его тестах: 21/21 проходят).
- Мост `skills/repo-hygiene/hygiene_bridge.py`: унификация сканера секретов через wiki_core.security (убрано троекратное дублирование правил).
- Оптимизация BM25: кэш токенизированных чанков (`_token_cache`) — search ускорен до **0.01 мс** (убран повторный tokenize при каждом запросе).

### Изменено
- .gitignore расширен: артефакты сборки (*.egg-info, .coverage, htmlcov) больше не коммитятся.
- Удалены из git-индекса: .coverage, src/wiki_core.egg-info/ (мусор в истории).
- pyproject.toml: testpaths включает skills/*/test_*.py и tools/assistant_agent/tests.

### Производительность
- BM25 search: ~0.01 ms на 48 чанках (кэш токенов); build: ~5 ms.

## [0.2.0] — 2026-12-22

### Добавлено
- Пакет `wiki-core` с модульной архитектурой (ADR-001): models/index/ingest/retro/security/cli.
- BM25Index как класс с персистентностью (JSON round-trip) вместо плоского словаря.
- SecretScanner: 8 правил обнаружения (GitHub/OpenAI/AWS/private keys/slack/bearer), маскировка превью, tree-scan с пропусками (.git, node_modules).
- Ретроспектива как доменная логика: RetroReport/RetroIssue, статус stale_verified (>180 дней).
- CLI entry points: wiki-index, wiki-search, wiki-import, wiki-retro.
- CI: multi-job workflow (lint → security gate → test matrix 3.10/3.12/3.13 → integration → package).
- Pre-commit hooks: ruff + secret-scan + fast-tests.
- Dockerfile (non-root user) + Makefile (12 DevOps-команд).
- 29 юнит-тестов, покрытие ядра 67%.
- docs/api.md — публичный контракт v0.2.0; docs/adr/ — журнал architectural decisions.

### Изменено
- Скрипты tools/*.py помечены deprecated (будут удалены в 0.3.0; миграция на `pip install -e .`).
- README: раздел «Архитектура» со схемой модулей.

### Безопасность
- CI security-scan джоба блокирует пуш при critical-секретах.
- Config validation: literal ключи в configs/ запрещены grep-gate.

## [0.1.0] — 2026-12-22
### Добавлено
- Начальная экосистема: 5 skills, LLM-Wiki (playbook/practices/solutions/sources), конфиги 4 агентов → RouterAI, скрипты индексации/импорта/ретро.
