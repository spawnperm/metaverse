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


## Центральный агент-оркестратор

**Роль**: metaverse repository + wiki-core пакет служат central agent orchestrator для всей экосистемы.

### Функции оркестратора
1. **Чтение реестра**: `wiki_core.agents.parse_catalog(docs/agents-catalog.md)` предоставляет программный доступ к списку агентов через CLI (`wiki-agents list/info/validate/active`) и Python API
2. **Валидация**: JSON Schema (`schemas/agents-catalog.schema.json`) обеспечивает соответствие формата каталога при каждом CI run; `validate_catalog_links()` проверяет URL конвенции offline
3. **Health monitoring**: `check_agents_catalog()` интегрирован в health-check check_all —отчёт показывает количество активных агентов как first-class citizen alongside package/wiki/configs checks
4. **Config synchronization**: `scripts/sync_agent_configs.sh [--dry-run] [--agent NAME]` distributes shared RouterAI configuration from metaverse/configs/ to agent runtime directories
5. **Skill distribution**: Общие скиллы (knowledge-base, mermaid-diagrams-charts, office-documents, repo-hygiene, skill-creator) живут в metaverse/skills/ и доступны всем агентам; агент-специфичные скиллы хранятся в各自的 repos

### Как добавить нового агента
1. Создай GitHub repo `spawnperm/agent-<name>` following naming convention
2. Добавь README.md с sections: Назначение, Архитектура, Быстрый старт, Integration with metaverse, Метрики
3. Обнови этот каталог (новая строка в сводной таблице + раздел с целью)
4. Если агент использует RouterAI → скопируй config pattern из metaverse/configs/
5. Запусти health-check чтобы убедиться в готовности: `wiki-health --agent <name>`
6. Agent-specific skills размещаются в `<repo>/skills/<skill-name>/SKILL.md` внутри agent repo

### Матрица владения скиллами
| Скилл | Владелец | Расположение |
|-------|----------|--------------|
| assistant-capabilities | agent-assistant-reference | its own repo |
| dsh-headless-coding | agent-dsh-deepseek-harness | its own repo ✅ NEW |
| pi-interactive-coding | agent-pi-coding | its own repo ✅ NEW |
| opencode-multi-model | agent-opencode | its own repo ✅ NEW |
| hermes-memory-first | agent-hermes-nous | its own repo ✅ NEW |
| knowledge-base | ALL agents (shared) | metaverse/skills/ |
| external-agents-cli | ALL agents (shared) | metaverse/skills/ |
| github-api-commits | CI infrastructure | metaverse/skills/ |
| mermaid-diagrams-charts | ALL agents (shared) | metaverse/skills/ |
| office-documents-docx-xlsx | ALL agents (shared) | metaverse/skills/ |
| office-presentations-pptx | ALL agents (shared) | metaverse/skills/ |
| python-sandbox-execution | ALL agents (shared) | metaverse/skills/ |
| repo-hygiene | ALL agents (shared) | metaverse/skills/ |
| skill-creator | ALL agents (shared) | metaverse/skills/ |

Принцип: **agent-specific capabilities → agent's repo; cross-agent utilities → central metaverse repo.**
