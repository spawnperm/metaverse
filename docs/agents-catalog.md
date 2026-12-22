# Каталог автономных агентов Unsloth Studio

Центральный реестр всех агентов экосистемы с описанием целей, architectures и ссылок на repos.

## Сводная таблица

| Агент | Репозиторий | Версия | Provieder | Статус | Назначение |
|-------|-------------|--------|-----------|--------|------------|
| **Assistant Reference** | [agent-assistant-reference](https://github.com/spawnperm/agent-assistant-reference) | 0.1.0 | stdlib-only | ✅ Активен | Референсный template для создания новых агентов |
| **DeepSeek Harness (dsh)** | [agent-dsh-deepseek-harness](https://github.com/spawnperm/agent-dsh-deepseek-harness) | 0.3.0-rc.4 | RouterAI | ✅ Активен | Headless coding automation, bash/file tools |
| **Pi Coding Agent** | [agent-pi-coding](https://github.com/spawnperm/agent-pi-coding) | 1.11.0 | RouterAI | ✅ Активен | Lightweight TUI/print agent с extensions |
| **OpenCode** | [agent-opencode](https://github.com/spawnperm/agent-opencode) | 2.5.1 | RouterAI | ✅ Активен | Multi-model polyglot agent, MCP native |
| **Hermes (Nous)** | [agent-hermes-nous](https://github.com/spawnperm/agent-hermes-nous) | 0.19.0 | RouterAI | ✅ Активен | Memory-first agent с gateway integrations |

## Архитектурные паттерны

### Общие принципы
1. **RouterAI как unified provider**: все агенты подключены к OpenAI-compatible endpoint https://routerai.ru/api/v1
2. **Env-based secrets**: API ключи только через переменные окружения (`ROUTERAI_API_KEY`), никогда в конфигах
3. **Wiki integration**: каждый агент читает `~/UnslothWiki/` перед сложными задачами, пишет находки после
4. **Health-check uniformity**: `wiki-health --agent <name>` проверяет готовность любого агента единообразно

### Различия по focus
| Аспект | dsh | Pi | OpenCode | Hermes | Assistant Ref |
|--------|-----|----|----------|---------|---------------|
| **Primary mode** | headless batch | interactive TUI + print | multi-model switch | memory-centric | reference/template |
| **Extension model** | Cordis plugins | npm/git extensions | built-in + MCP | skills marketplace | none (stdlib) |
| **State persistence** | stateless by design | session JSONL | auto-save | memory store | manual JSON |
| **Best for** | CI/CD automation | dev workflow | model comparison | long-term projects | learning/new agents |

## Цели и назначение каждого агента

### 1. Assistant Reference (`agent-assistant-reference`)
**Цель**: Demo implementation минимального working агента без внешних зависимостей.  
**Для чего**: Template для обучения создание новых агентов; baseline для benchmarking.  
**Ключевые features**: calculator (AST-safe), python_exec (timeout), web_search adapter, memory store, RuleBasedBrain + OpenAICompatBrain.  
**Когда использовать**: Как стартовая точка при создании нового типа агента.

### 2. DeepSeek Harness (`agent-dsh-deepseek-harness`)
**Цель**: Автоматизация кодинг-задач в CI/CD пайплайнах и batch processing.  
**Для чего**: Написание/анализ/рефакторинг кода через headless команды; интеграция в shell scripts.  
**Ключевые features**: cordis patch system, pi-ai LLM adapter, tool registry (bash/read/write/edit/grep/web_fetch).  
**Когда использовать**: Когда нужен non-interactive agent для автоматизации.

### 3. Pi Coding Agent (`agent-pi-coding`)
**Цель**: Интерактивная работа разработчика с AI assistance в терминале.  
**Для чего**: Быстрые вопросы о коде, debugging, explanation через TUI или print mode.  
**Ключевые features**: models.json custom providers, extension system, MCP markitdown connected, auth check.  
**Когда使用时**: Для ежедневной разработки где нужен quick feedback loop.

### 4. OpenCode (`agent-opencode`)
**Цель**: Экспериментирование с разными моделями на одной задаче.  
**Для чего**: Сравнение качества ответов между DeepSeek/Qwen/Gemini/Kimi; finding best model per task type.  
**Ключевые features**: multi-provider config, runtime model switching via --model flag, native MCP support.  
**Когда использовать**: Когда нужно выбрать оптимальную модель под конкретную задачу.

### 5. Hermes Agent (`agent-hermes-nous`)
**Цель**: Долгосрочное proyecto с accumulation knowledge over time.  
**Для чего**: Projects где важны контекст из предыдущих сессий; automated reminders/cron tasks.  
**Ключевые features**: persistent memory store, skills marketplace, WhatsApp/Slack gateways, cron scheduler.  
**Когда использовать**: Для длительных проектов где важна преемственность contexto.

## Интеграционная схема
```
┌─────────────────────────────────────────────┐
│           Main Repository: metaverse         │
│  (skills, wiki, tools, configs, docs)        │
└──────────────────┬──────────────────────────┘
                   │ shared resources
                   ▼
┌─────────────────────────────────────────────┐
│          ~/UnslothWiki/ (shared KB)          │
│   solutions/, practices/, playbook/, sources │
└──────────────────┬──────────────────────────┘
                   │ read/write by all agents
                   ▼
┌──────┬──────┬──────────┬─────────┬──────────┐
│ dsh  │  pi  │ opencode │ hermes  │ assistant│
│ repo │ repo │   repo   │  repo   │   ref    │
└──────┴──────┴──────────┴─────────┴──────────┘
     Each agent has independent development lifecycle
     but shares knowledge base and configuration patterns
```

## Миграция и версионирование
- Каждый агент репо имеет собственную историю коммитов и releases
- Обновления конфигурации RouterAI синхронизируются через metaverse/configs/
- Breaking changes документируются в CHANGELOG каждого репо + ADR в metaverse/docs/adr/

---
*Catalog maintained by Unsloth Agent Ecosystem. Last updated: 2026-12-22.*
