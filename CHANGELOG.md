# Changelog

Формат: [Keep a Changelog](https://keepachangelog.com/ru/1.1.0/), семантическое версионирование.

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
