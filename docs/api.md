# API wiki-core (публичный контракт v0.10.x)

Контракт стабилен в пределах мажорной версии. Изменения сигнатур = breaking change = новая мажорная версия + запись в CHANGELOG + ADR. Публичный API определён через `wiki_core.__all__` (42 символа); contract-тесты (`tests/test_public_api.py`) падают при дрейфе.

## Модуль `wiki_core.models`
| Класс/Enum | Поля | Контракт |
|---|---|---|
| `Status` (Enum) | VERIFIED/HYPOTHESIS/REFUTED/DRAFT | Значения — строки для сериализации |
| `SolutionRecord` (frozen) | number, title, status, recorded, tags, body, source, path | Frozen; age_days property; to_frontmatter() |
| `Chunk` | doc_id, file, header, text | id детерминирован: `{file}#{index}` |
| `Finding` | agent, source_file, kind, snippet | dedup_key() = md5[:12] lowercase |

## Модуль `wiki_core.exceptions`
`WikiCoreError` → `IndexError_`(path,hint), `RecordParseError`(path,missing), `ConfigValidationError`(path,reason), `SecretFoundError`(hits_count,critical_count), `AgentUnavailableError`(agent,available). Каждое исключение несёт структурированные поля.

## Модуль `wiki_core.index`
```python
BM25Index(k1=1.5, b=0.75)
  .add(chunk) / .search(query, top=5) -> list[(Chunk, float)]  # score>0 only
  .save(path) / BM25Index.load(path)   # JSON round-trip
build_index(wiki_root, index_path=None) -> BM25Index   # полный rebuild
search(query, top=5, index_path=None)                 # FileNotFoundError если нет индекса
chunk_markdown(text) -> list[(header, body)]          # разбивка по "## "
incremental_build(wiki, ...) -> (BM25Index, changed)  # mtime-based delta
needs_full_rebuild(wiki, manifest_path) -> bool       # quick check
```
**Производительность (benchmark)**: 1200 chunks build 24ms, load 4ms, search ~2ms; catalog parse cached 0.002ms (233x vs cold).

## Модуль `wiki_core.agents`
```python
parse_catalog(path) -> AgentCatalog        # LRU кэш keyed by (path,mtime), maxsize=8
AgentCatalog.by_name(name)                 # exact + fuzzy match
  .active_agents() / .by_provider(p) / .summary_table()
validate_catalog_links(catalog) -> problems  # offline: format/owner/prefix/dupes
check_repo_availability(url, timeout=5)    # online GitHub API, opt-in
find_relevant_solutions(agent, query, wiki_root, top)  # agents↔wiki BM25 bridge
```

## Модуль `wiki_core.security`
```python
scan_tree(root) -> ScanResult            # 16 правил, SKIP_DIRS, маскировка
safe_scan_tree(root, timeout=2)          # ReDoS protection + strict allowlist
SECRET_RULES: list[(name, Pattern, severity)]  # github/openai/anthropic/aws/gcp/stripe/slack/discord/jwt/credential-uri/private-key/bearer/generic
```

## Модуль `wiki_core.health`
```python
check_all(wiki_root?, configs_dir?) -> HealthReport
HealthReport.healthy / .warnings / .render()
Check(name, ok, detail, severity)         # checks: package/api-key/agents/wiki/configs/agents-catalog
```

## Модуль `wiki_core.retro`
```python
parse_record(path) -> SolutionRecord|None
analyze_solutions(dir, today?) -> RetroReport
RetroIssue kinds: hypothesis | refuted_no_replacement | stale_verified (>180d)
```

## Модуль `wiki_core.metrics`
```python
MetricsRegistry(): thread-safe counters + durations (memory bound 100)
  .increment(name, amt) / .record_duration(name, ms) / .snapshot()
get_metrics() -> singleton               # интегрирован в search() (search_calls counter)
reset_metrics()                          # для тестов
MetricSnapshot.to_dict()                 # avg/total durations serialization
```

## Модуль `wiki_core.versioning`
```python
Version(major, minor, patch, prerelease)  # frozen, comparison operators
parse_version(s) / get_version()          # ValueError на невалидный semver
is_compatible(v1, v2)                     # major match + stable/prerelease rules
check_api_stability(old, new) -> StabilityReport
```

## CLI entry points
| Команда | Аргументы | Exit codes |
|---|---|---|
| `wiki-index [root] [--index-path P]` | | 0 |
| `wiki-search QUERY [--top N] [--json]` | | 0 / 1 нет индекса |
| `wiki-import [--agent X\|all] [--max-files N]` | | 0 / 2 unknown agent |
| `wiki-retro [dir] [--save-report P] [--quiet]` | | 0 чисто / 1 проблемы |
| `wiki-health [--wiki-root P] [--configs P] [--json]` | | 0 healthy / 1 degraded |
| `wiki-agents {list\|info NAME\|validate\|active} [--json]` | | 0 / 1 not found |
| `assistant-agent` | REPL assistant_agent | 0 |

## Скрипты
- `scripts/dashboard.sh [--json]` — объединённый отчёт health+agents+metrics
- `scripts/sync_agent_configs.sh [--dry-run] [--agent NAME]` — синхронизация конфигов
- `scripts/generate_catalog_viewer.py` — автономный HTML viewer
- `scripts/install.sh` — установка пакета+skills+wiki+configs+cron+pre-commit


## Модуль `wiki_core.plugins` (v0.10.7+)
```python
PluginRegistry(): register(info) / unregister(name) / get(name) / list_plugins()
  .register_hook(hook_name, callback) / .get_hooks(hook_name)
PluginInfo(name, version, description, enabled=True, metadata={})
HookPoint(Enum): POST_INDEX_BUILD | PRE_SEARCH | POST_SEARCH | 
                 PRE_SCAN | POST_SCAN | HEALTH_CHECK_EXTRA | RETRO_EXTRA
emit_hook(point: HookPoint, **context) → None   # fires all callbacks gracefully
get_plugin_registry() → singleton               # global registry instance
```
Контракт: plugins не должны крэшить хост; ошибки в callbacks проглатываются (логировать в production).
Пример использования:
```python
from wiki_core.plugins import get_plugin_registry, PluginInfo, HookPoint, emit_hook
reg = get_plugin_registry()
reg.register(PluginInfo(name="my-indexer", version="1.0", description="Custom BM25 params"))
reg.register_hook(HookPoint.POST_INDEX_BUILD.value, lambda **ctx: print(f"Indexed {ctx['chunks']} chunks"))
```


## Две системы конфигурации + bridge (v0.12+)

Проект содержит **два параллельных config-механизма** с разным назначением:

| Система | Модуль | Стиль | Env-префикс | Назначение |
|---------|--------|-------|-------------|------------|
| `WikiConfig` | `wiki_core.config.settings` | dataclasses + рекурсивный env override | `WIKICORE_` | Runtime настройки ядра (BM25 top_k, scan timeout, health thresholds) |
| `ConfigSchema` | `wiki_core.schemas.config` | Pydantic v2 + field validators | `WIKI_` | API-контракты входных данных (валидация запросов/ответов CLI) |

### Bridge: `ConfigSchema.unified()`
Единая точка для кода которому нужны guarantees обеих систем:
```python
from wiki_core.schemas.config import ConfigSchema
cfg = ConfigSchema.unified()   # scanner.timeout_sec из WikiConfig, bm25 defaults явные
```
Разрешение приоритетов: значения Pydantic-полейhave приоритет; отсутствующие берутся из WikiConfig defaults. Валидация проходит через обе системы одновременно.

### Правило выбора
- **Runtime tuning / env overrides** → `WikiConfig` через `get_config()`
- **Валидация внешних данных / CLI contracts** → `ConfigSchema` (+ `from_env()` для WIKI_-переменных)
- **Кросс-системная согласованность** → `ConfigSchema.unified()`


## Модуль `wiki_core.observability` (v0.12+, упрощён в v0.12.3 по YAGNI)
```python
trace_operation(name, **metadata) → context manager   # инкрементирует metrics counter (<name>_calls)
get_current_trace() → None                            # no-op stub (nesting удалён: нулевое потребление)
emit_signal(*args, **kwargs) → None                   # no-op stub (signals не использовались)
HealthSignal / SignalType                             # deprecated placeholders для совместимости
register_listener(callback) → None                    # no-op stub
```
**История упрощения**: первоначальная версия содержала TraceContext с contextvars nesting (77 строк) и HealthSignal broadcast system (38 строк), но аудит показал нулевых внешних consumers — premature abstraction удалён. trace_operation теперь тонкая обёртка над существующим MetricsRegistry. Публичный контракт сохранён через no-op stubs чтобы не ломать потенциальных потребителей.

## Модуль `wiki_core.schemas` (v0.12+ Pydantic contracts)
```python
BM25Config(k1, b, epsilon)              # Field validators gt/lt/ge/le
ScannerConfig(timeout_sec, max_file_size_mb, exclude_patterns)
SearchQuery(query, top_k)               # CLI input validation
WikiIndexRequest(root, mode, max_workers)
HealthCheckResponse(...)                # structured output contract
ConfigSchema(bm25, scanner, log_level)  # env override WIKI_* prefix
  .from_env(prefix="WIKI_")             # pydantic v2 classmethod loader
  .unified()                            # bridge merging WikiConfig defaults
AgentCatalogEntry(name, capabilities, status)
```
Контракт: все CLI entry points валидируют вход через schemas BEFORE execution; errors surface as "CONTRACT ERROR: <detail>" with exit code 2. BLE001 noqa documented in cli/index.py + cli/search.py for user-facing error handling pattern.

## Интеграция observability ↔ metrics ↔ plugins
- `builder.search()` инкрементирует metrics counter AND может быть обёрнут в trace_operation (import established; full wrapping deferred)
- Metrics registry remains the primary observability mechanism (thread-safe counters/durations)
- Plugin hooks provide extension points without requiring signal infrastructure


### JSON Schema контракт каталога агентов (v0.12.3+)
`schemas/agents-catalog.schema.json` формально описывает структуру сводной таблицы каталога:
- `repo_url`: strict pattern `https://github.com/<owner>/agent-*` (конвенция именовання enforced)
- `version`: semver pattern с опциональным prerelease суффиксом
- `status`: enum ["Активен", "Не активен", "Архивирован"]
- Все 6 обязательных полей без additionalProperties

Валидация выполняется в трёх местах: unit-тест (`test_catalog_schema.py`, 4 теста включая negative cases),
CI job agents-catalog-validation (шаг Schema validation), и опционально локально через
`python3 -c "...validate(payload, schema)"`. Изменение формата каталога без обновления схемы уронит CI.


## Формальный контракт CLI (OpenAPI v0.12.3+)

`docs/openapi-cli.json` содержит machine-readable spec всех CLI entry points:

### Структура контракта
- **Commands**: wiki-index, wiki-search, wiki-health (минимум три core команды)
- **Args**: типизированные параметры с default values и required flags
- **Exit codes**: документированная семантика для каждого status code

### Использование в CI
```yaml
# В agents-catalog-validation job или отдельном lint step:
- name: Validate OpenAPI spec structure
  run: python3 -c "import json; s=json.load(open('docs/openapi-cli.json')); assert len(s['x-cli-commands'])>=3"
```

### Интеграция с pydantic schemas
CLI commands используют `wiki_core.schemas` для input validation через `SearchQuery`, `WikiIndexRequest`.  
OpenAPI spec документирует внешний interface; schemas обеспечивают internal consistency между layers.

### Генерация из source
Скрипт `scripts/generate_openapi_spec.py` извлекает актуальные команды и их сигнатуры.  
При добавлении новой CLI команды → regenerate + update tests/test_openapi_contract.py.
