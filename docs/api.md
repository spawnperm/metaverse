# API wiki-core (публичный контракт v0.2.0)

Контракт стабилен в пределах мажорной версии. Изменения сигнатур = breaking change = новая мажорная версия.

## Модуль `wiki_core.models`
| Класс/Enum | Поля | Контракт |
|---|---|---|
| `Status` (Enum) | VERIFIED/HYPOTHESIS/REFUTED/DRAFT | Значения — строки для сериализации; не переименовывать без депркейшн-периода |
| `SolutionRecord` (frozen dataclass) | number:int, title:str, status:Status, recorded:date, tags:tuple, body:str, source:str, path:Path\|None | Frozen → нельзя мутировать после создания; новый файл = новая запись |
| `Chunk` | doc_id:str, file:str, header:str, text:str | Идентификатор чанка детерминирован: `{file}#{index}` |
| `Finding` | agent:str, source_file:str, kind:str, snippet:str | dedup_key() — md5[:12] от lowercase snippet |

## Модуль `wiki_core.index`
```python
BM25Index(k1=1.5, b=0.75)          # конструктор с дефолтами алгоритма BM25
  .add(chunk: Chunk) -> None        # инкрементальное добавление
  .search(query: str, top=5) -> list[tuple[Chunk, float]]   # сортировка по убыванию score; score > 0 только
  .save(path: Path)                 # JSON-персистентность
  BM25Index.load(path)              # обратно из JSON

build_index(wiki_root: Path, index_path: Path|None=None) -> BM25Index
search(query: str, top=5, index_path: Path|None=None) -> list[tuple[Chunk,float]]  # FileNotFoundError если индекса нет
chunk_markdown(text: str) -> list[tuple[str,str]]   # разбивка по секциям "## "
```

## Модуль `wiki_core.ingest`
```python
AGENT_SESSION_DIRS: dict[str,str]    # реестр агентов → пути сессий (расширяемый)
extract_findings(text: str) -> list[Finding]     # чистая функция, без I/O
scan_sessions(agent="all", max_files=20) -> list[Finding]   # дедуплицированные находки
```

## Модуль `wiki_core.retro`
```python
parse_record(path: Path) -> SolutionRecord|None   # None если формат не распознан
analyze_solutions(dir: Path, today: date|None=None) -> RetroReport
RetroReport.ok -> bool                            # True если issues пусты
RetroIssue(kind, record, detail)                  # kind: hypothesis|refuted_no_replacement|stale_verified
```

## Модуль `wiki_core.security`
```python
scan_tree(root: Path, extra_rules=None, skip_dirs=None) -> ScanResult
ScanResult.clean -> bool                # нет hits вообще
ScanResult.critical_count -> int        # только critical-severity
SecretHit(rule, severity, file, line_no, preview)   # preview маскирован (_mask)
SECRET_RULES: list[(name, Pattern, severity)]       # severity: critical|high|medium
```

## CLI (entry points)
| Команда | Аргументы | Exit codes |
|---|---|---|
| `wiki-index [wiki_root] [--index-path P]` | root default ~/UnslothWiki | 0 всегда |
| `wiki-search QUERY [--top N] [--index-path P]` | | 0 ок / 1 индекс отсутствует |
| `wiki-import [--agent X\|all] [--drafts-dir P] [--max-files N]` | | 0 |
| `wiki-retro [solutions_dir] [--save-report P]` | | 0 чисто / 1 есть проблемы |


## Модуль `wiki_core.exceptions` (v0.4.0 prep)
| Класс | Поля | Наследование |
|---|---|---|
| `WikiCoreError` | — | базовый |
| `IndexError_` | path:str, hint:str | WikiCoreError |
| `RecordParseError` | path:str, missing:list[str] | WikiCoreError |
| `ConfigValidationError` | path:str, reason:str | WikiCoreError |
| `SecretFoundError` | hits_count:int, critical_count:int | WikiCoreError |
| `AgentUnavailableError` | agent:str, available:list[str] | WikiCoreError |

Контракт: каждое исключение несёт структурированные поля для диагностики без парсинга сообщения.

## Модуль `wiki_core.logging_setup`
```python
get_logger(name="wiki_core") -> Logger       # именованный логгер
setup_logging(level=None, json_format=False)  # настройка root logger; уровень из WIKI_LOG_LEVEL
log_operation(logger, operation, **context)   # структурированный лог операции
```
Контракт: logs → stderr; данные/результаты → stdout (не ломают пайпы).

## Модуль `wiki_core.cli.colors`
```python
c(code, text) -> str          # ANSI обёртка respecting NO_COLOR/FORCE_COLOR/TTY
OK/WARN/CRIT/INFO/DIM/BOLD    # семантические функции (lambda t: c(code, t))
```
Контракт: при NO_COLOR=1 (любой код) все функции возвращают текст без escape-последовательностей.
