# Реестр доверенных источников

## Проверенные лично (запуском/запросом) в этой студии
| Источник | Что подтверждено | Дата |
|---|---|---|
| kroki.io (API рендеринга) | mermaid→SVG/PNG без браузера | 2026-12 |
| routerai.ru/api/v1 | OpenAI-compatible эндпоинт, 600+ моделей, рублёвая оплата | 2026-12 |
| docs.pi.dev / docs.earendil.com/pi | schema models.json, location конфигов pi | 2026-12 |
| github.com/deepseek-ai/deepseek-harness | установка dsh, структура профилей, cordis.patch.yml | 2026-12 |
| github.com/earendil-works/pi | pi-coding-agent: install, auth, mcp, print-режим | 2026-12 |
| npm registry (npm view) | проверка существования пакетов/версий до установки | 2026-12 |
| GitHub REST API (api.github.com) | проверка репо/релизов/структуры без клонирования; атомарные коммиты Git Data API (blobs→tree→commit→ref) | 2026-12 |

## Официальные доки инструментов (по ссылкам из поиска, сверять с GitHub)
- opencode.ai/docs — CLI, конфигурация, MCP
- pi.dev/docs — models.json, providers, extensions
- deepseekagent.io / handbook — установка dsh, профили, web UI

## Правило проверки нового источника
1. Есть ли официальный репозиторий на GitHub? (сверяй stars + дата коммита)
2. Совпадает ли документация с реальным поведением CLI? (проверить命令)
3. SEO-клоны документации (несколько сайтов с одинаковым названием) — всегда выбирать официальный.
