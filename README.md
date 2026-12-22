# Metaverse — общая экосистема агентов Unsloth Studio
## 🏆 Статус проекта

![CI](https://img.shields.io/badge/CI-GREEN-brightgreen) ![Release](https://img.shields.io/badge/release-v0.14.0-blue) ![Security](https://img.shields.io/badge/security-pip--audit-orange) ![Python](https://img.shields.io/badge/python-3.12%20%7C%203.13-blue) ![License](https://img.shields.io/badge/license-MIT-green)

**Полный pipeline working**: commit → lint (ruff+mypy) → security-scan → tests (3.12/3.13) → benchmark → integration → agents-catalog-validation → package → GitHub Release with assets.

### Dachievements v0.10.x series
- ✅ Complete ruff lint cleanup (28→0 errors incl real B023 bug fix)
- ✅ Ruff format compliance across all files  
- ✅ Mypy type contract enforcement for core modules
- ✅ Secret scanner false positive resolution + allowlist refinement
- ✅ BM25 performance benchmarks as CI regression gates (233x cache speedup verified)
- ✅ Incremental indexing with mtime-based manifest
- ✅ Agents catalog with programmatic API, LRU cache, online validation
- ✅ Property-based testing via hypothesis (tokenizer/BM25/model invariants)
- ✅ Shell completions (bash/zsh) for all CLI commands
- ✅ Autonomous HTML viewer generation for agent catalog
- ✅ Metrics registry with thread-safe counters/durations
- ✅ Version consistency contracts between code/CHANGELOG/git tags
- ✅ Troubleshooting guide covering 12 common issues
- ✅ Nightly scheduled CI runs for early regression detection
- ✅ Automated GitHub Releases on tag push with asset verification


## 🤖 Каталог автономных агентов

Полный реестр всех агентов экосистемы с целями, архитектурами и ссылками на repos:
**[docs/agents-catalog.md](docs/agents-catalog.md)**

| Агент |Focus | Repo |
|-------|------|------|
| Assistant Reference | Template для новых агентов | [agent-assistant-reference](https://github.com/spawnperm/agent-assistant-reference) |
| DeepSeek Harness (dsh) | CI/CD batch automation | [agent-dsh-deepseek-harness](https://github.com/spawnperm/agent-dsh-deepseek-harness) |
| Pi Coding Agent | Interactive dev workflow | [agent-pi-coding](https://github.com/spawnperm/agent-pi-coding) |
| OpenCode | Multi-model comparison | [agent-opencode](https://github.com/spawnperm/agent-opencode) |
| Hermes (Nous) | Long-term memory projects | [agent-hermes-nous](https://github.com/spawnperm/agent-hermes-nous) |

Каждый агент имеет independent repo но shared knowledge base (`~/UnslothWiki/`) и configuration patterns.



Навыки, инструменты, база знаний (LLM-Wiki) и документация для агентных систем.
Общая для всех проектов студии; живёт вне проектных песочниц.

## Состав репозитория

```
metaverse/
├── skills/          # Agent Skills для Unsloth (SKILL.md + логика)
│   ├── office-presentations-pptx/   # презентации PowerPoint
│   ├── office-documents-docx-xlsx/  # документы Word/Excel
│   ├── mermaid-diagrams-charts/     # блок-схемы, Ганта, mindmap (Kroki)
│   ├── external-agents-cli/         # запуск dsh/pi/opencode/hermes
│   ├── knowledge-base/              # работа с LLM-Wiki (читать до/писать после)
│   ├── github-api-commits/          # коммиты через GitHub REST API (без git-транспорта)
│   ├── repo-hygiene/                # сканер секретов + линт SKILL.md/wiki
│   ├── assistant-capabilities/      # навыки/инструменты/правила облачного ассистента
│   ├── skill-creator/               # скаффолдер новых навыков (new_skill.py)
│   ├── python-sandbox-execution/    # фоновый запуск/лимиты песочницы (bg_run.py)
│   ├── project-improvement-loops/   # итерации улучшения проекта по 11 направлениям
│   └── project-docs/                # Document-first/DDD/docs-as-code документация
├── wiki/            # эволюционная база знаний (LLM-Wiki)
│   ├── INDEX.md               # протокол ведения + RAG-протокол
│   ├── playbook/              # способы поиска, выбор栈, каталог MCP
│   ├── practices/             # агенты/скилы, DDD/docs-first/11 контуров, RAG
│   ├── solutions/             # журнал решений (ADR-формат)
│   ├── sources/               # реестр доверенных источников
│   ├── build_index.py         # BM25-индексатор wiki
│   ├── import_sessions.py     # автоимпорт находок из сессий агентов
│   └── retro.py               # еженедельная ретроспектива качества записей
├── tools/           # скрипты wiki + референсный агент assistant_agent
├── configs/         # конфиги агентов (БЕЗ секретов; ключи через env)
│   ├── opencode.json          # OpenCode → RouterAI
│   ├── pi-models.json         # Pi coding agent → RouterAI
│   ├── pi-mcp.json            # Pi + MCP markitdown
│   ├── dsh-cordis-patch.yml   # DeepSeek Harness → RouterAI + MCP
│   └── hermes-config.yaml     # Hermes Agent → RouterAI
├── docs/            # подробная документация
│   └── k8s-stack/   # документация k8s-стека (принципы, improvement-plan, ADR)
├── infra/           # инфраструктурные артефакты
│   └── k8s/         # манифесты k3d-стека: Garage S3, PostgreSQL, LangChain,
│                    # Forgejo, NetworkPolicy, ServiceMonitor, CronJob бэкапов
└── scripts/         # утилиты установки/миграции
```


## 🐳 k8s-стек (v0.14.0)

Локальный production-подобный стенд в k3d: **Garage** (S3-хранилище), **PostgreSQL 17**,
**LangChain-сервис** (FastAPI, миграции через initContainer), **Forgejo** (Git + база знаний,
docs-as-code), **Traefik** (ingress), **Grafana Alloy** (метрики/логи через ServiceMonitor).

- Манифесты: [`infra/k8s/`](infra/k8s/README.md) — секреты только плейсхолдеры `CHANGE_ME__*`
- Документация и план улучшений: [`docs/k8s-stack/`](docs/k8s-stack/README.md)
- Smoke-тесты: `bash infra/k8s/smoke.sh`
- Hardening: NetworkPolicy default-deny по namespace + явные allow-политики
- Бэкапы: CronJob `pg_dumpall` → PVC `postgres-backups`, ротация 7 дней


## Архитектура v0.2.0

```
src/wiki_core/               # Python-пакет (pip install -e .)
├── models.py                # доменные модели: SolutionRecord, Chunk, Finding, Status
├── index/                   # BM25-поиск: tokenizer + bm25 (класс) + builder
├── ingest/                  # импорт сессий агентов: реестр + паттерны + дедуп
├── retro/                   # ретроспектива: парсер ADR + анализ проблем
├── security/                # сканер секретов: 8 правил + маскировка + tree-scan
└── cli/                     # entry points: wiki-index/search/import/retro
```

**Контракт API**: [docs/api.md](docs/api.md) · **ADR**: [docs/adr/](docs/adr/) · **Changelog**: [CHANGELOG.md](CHANGELOG.md)

#### Визуальная схема архитектуры
Полная Mermaid-диаграмма модулей и контрактов: [docs/architecture-diagram.md](docs/architecture-diagram.md)

## Быстрый старт (v0.2.0)
```bash
pip install -e ".[dev]"          # установка пакета + dev-зависимости
make test                        # 29 тестов, покрытие ядра
make security                    # скан секретов перед коммитом
wiki-index ~/UnslothWiki         # построить индекс
wiki-search "mermaid kroki"      # поиск по БЗ
wiki-retro ~/UnslothWiki/solutions   # ретроспектива качества
```

### DevOps-команды (Makefile)
| Команда | Действие |
|---|---|
| `make install` | pip install -e ".[dev]" |
| `make test` / `make test-fast` | pytest с покрытием / быстрый прогон |
| `make lint` / `make fmt` | ruff + mypy / автоформат |
| `make security` | скан секретов (CI gate) |
| `make index` / `make search Q="..."` | индекс и поиск wiki |
| `make retro` / `make import` | ретроспектива / импорт сессий |
| `make docker-build` / `make docker-run` | контейнеризация |
| `wiki-health [--json]` | проверка здоровья экосистемы (CI/мониторинг) |

### CI/CD (.github/workflows/ci.yml)
5 джобов с gated-зависимостями: **lint → security-scan → test (матрица 3.10/3.12/3.13) → integration → package**.
Security-scan блокирует merge при critical-секретах; integration проверяет полный цикл index→search→retro на данных репозитория.

## Быстрый старт (старая инструкция, см. выше новый способ)

### 1. Ключ API (RouterAI или любой OpenAI-compatible)
```bash
mkdir -p ~/.config/api-keys
echo 'export ROUTERAI_API_KEY="your-key-here"' > ~/.config/api-keys/routerai.env
chmod 600 ~/.config/api-keys/routerai.env
echo 'source "$HOME/.config/api-keys/routerai.env"' >> ~/.bashrc
source ~/.bashrc
```

### 2. Установка навыков
Скопируйте содержимое `skills/*` в директорию навыков вашего агента
(например `~/.agents/skills/` для Unsloth Studio).

### 3. Конфигурация агентов
Скопируйте нужные конфиги из `configs/` в соответствующие места:
- OpenCode: `~/.config/opencode/opencode.json`
- Pi: `~/.pi/agent/models.json` и `~/.pi/agent/mcp.json`
- dsh: `~/.dsh/profiles/<profile>/cordis.patch.yml`
- Hermes: `~/.hermes/config.yaml` + `.env` с ключом

### 4. База знаний
```bash
cp -r wiki/ ~/UnslothWiki/
cd ~/UnslothWiki && python3 build_index.py   # построить BM25-индекс
```

### 5. Автоматизация (cron)
```bash
crontab -e
# добавьте:
0 8 * * * python3 ~/UnslothWiki/import_sessions.py --agent all >> ~/UnslothWiki/.index/import.log 2>&1
0 9 * * 1 python3 ~/UnslothWiki/retro.py >> ~/UnslothWiki/.index/retro.log 2>&1
```

### Производительность и бенчмарки
Detailed performance metrics, regression gates and optimization history: [docs/performance.md](docs/performance.md)

Key results: BM25 search ~1.6ms, catalog parse cached 0.002ms (258x speedup), secret scan optimized 2.5x via prefix pre-filter.

## Troubleshooting
Частые проблемы и решения: [docs/guides/troubleshooting.md](docs/guides/troubleshooting.md)

## Принципы

- **Documents-first**: спецификация прежде кода; ADR для значимых решений.
- **Эволюционная БЗ**: записи со статусами проверено/гипотеза/опровергнуто; не удалять, а помечать.
- **Без секретов в репо**: все ключи только через переменные окружения.
- **Проверенная среда**: каждый навык содержит грабли конкретного окружения (пути, PEP 668, блокировки).

## Связанные проекты
- [Unsloth Studio](https://github.com/unslothai/unsloth) — локальная студия fine-tuning
- [RouterAI](https://routerai.ru) — OpenAI-compatible роутер (600+ моделей)

## Синхронизация с этой студией

Если вы используете этот репозиторий как источник для своей установки Unsloth Studio:

```bash
# Клонировать или pull最新ую версию
git clone https://github.com/spawnperm/metaverse.git
cd metaverse

# Запустить установщик (копирует skills + wiki + configs)
./scripts/install.sh

# Или мигрировать существующую wiki без перезаписи локальных изменений
python3 scripts/migrate_wiki.py ./wiki ~/UnslothWiki --dry-run  # посмотреть что изменится
python3 scripts/migrate_wiki.py ./wiki ~/UnslothWiki           # выполнить слияние
```

После обновления перестройте индекс: `python3 ~/UnslothWiki/build_index.py`

## Архитектура модулей (v0.12+)

```
src/wiki_core/
├── agents/          # Каталог агентов: parse_catalog, LRU cache 258×, link validation
├── cli/             # 6 CLI commands: index/search/import/retro/health/agents
├── config/          # WikiConfig dataclass + env overrides (WIKICORE_* prefix)
├── health/          # Health checks: package/api-key/agents/wiki/configs/catalog
├── index/           # BM25 search + incremental indexing (mtime manifest)
├── ingest/          # Agent session import → DRAFT findings extraction
├── metrics/         # Thread-safe counters/durations registry (search_calls etc.)
├── retro/           # Solution record analysis: hypotheses/stale detection
├── schemas/         # Pydantic v2 API contracts + ConfigSchema.unified() bridge
├── security/        # Secret scanner (16 rules) + safe_scan ReDoS protection
├── models.py        # Domain models: SolutionRecord, Chunk, Finding, Status
├── exceptions.py    # Hierarchical domain errors with structured fields
├── versioning.py    # Semver parsing/comparison + stability reports
└── logging_setup.py # Configurable logging (WIKI_LOG_LEVEL, JSON mode)
```

### Metrics monitoring
```python
from wiki_core.metrics import get_metrics

get_metrics().increment("search_calls")  # thread-safe counter
snapshot = get_metrics().snapshot().to_dict()  # JSON-serializable stats
```
Observability/plugins modules removed per YAGNI audit (zero consumers); metrics registry is the sole monitoring mechanism.
