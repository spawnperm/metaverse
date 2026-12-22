# Архитектура wiki-core v0.5.0

```mermaid
graph TB
    subgraph "Публичный API (стабильный контракт)"
        Models[models.py<br/>SolutionRecord, Chunk,<br/>Finding, Status]
        Exceptions[exceptions.py<br/>WikiCoreError + 5 подклассов]
    end
    
    subgraph "Ядро бизнес-логики"
        Index[index/<br/>BM25Index, build_index,<br/>tokenizer, builder]
        Ingest[ingest/<br/>scan_sessions,<br/>extract_findings]
        Retro[retro/<br/>analyze_solutions,<br/>parse_record]
        Security[security/<br/>scan_tree, safe_scan_tree,<br/>SECRET_RULES×15]
        Health[health/<br/>check_all,<br/>HealthReport]
    end
    
    subgraph "CLI слой (entry points)"
        CLI_Index[cli/index.py<br/>wiki-index]
        CLI_Search[cli/search.py<br/>wiki-search]
        CLI_Retro[cli/retro.py<br/>wiki-retro]
        CLI_Import[cli/import_sessions.py<br/>wiki-import]
        CLI_Health[cli/health.py<br/>wiki-health]
        Colors[cli/colors.py<br/>NO_COLOR/FORCE_COLOR]
    end
    
    subgraph "Инфраструктура"
        Logging[logging_setup.py<br/>WIKI_LOG_LEVEL, JSON mode]
        SafeScan[security/safe_scan.py<br/>ReDoS protection,<br/>allowlist]
    end
    
    Models --> Index
    Models --> Ingest
    Models --> Retro
    Exceptions --> Security
    Exceptions --> Health
    
    Index --> CLI_Index
    Index --> CLI_Search
    Ingest --> CLI_Import
    Retro --> CLI_Retro
    Security --> CLI_Health
    Health --> CLI_Health
    
    Colors --> CLI_Search
    Colors --> CLI_Retro
    Colors --> CLI_Health
    
    Logging --> Health
    SafeScan -.-> Security
    
    style Models fill:#e1f5fe
    style Exceptions fill:#fff3e0
    style Security fill:#fce4ec
    style SafeScan fill:#ffcdd2
```

## Текстовое описание схемы (для скринридеров)

Диаграмма mermaid выше недоступна для скринридеров — ниже её текстовая альтернатива.

Архитектура разделена на 4 слоя:
1. **Публичный API (стабильный контракт)** — models.py (SolutionRecord, Chunk, Finding, Status) и exceptions.py (WikiCoreError + 5 подклассов).
2. **Ядро бизнес-логики** — index (BM25), ingest (извлечение находок), retro (анализ решений), security (скан секретов), health (проверки).
3. **CLI слой (entry points)** — wiki-index, wiki-search, wiki-retro, wiki-import, wiki-health; цвета через NO_COLOR/FORCE_COLOR.
4. **Инфраструктура** — logging_setup (WIKI_LOG_LEVEL, JSON-режим), safe_scan (ReDoS-защита).

Потоки: модели feeding ядро; ядро feeding CLI; исключения используются security/health; инфраструктура поддерживает ядро и CLI. Runtime-зависимости — только stdlib.

## Контракты между модулями

| Поток | Вход | Выход | Гарантия |
|-------|------|-------|----------|
| `build_index(wiki)` | Path к markdown-дереву | BM25Index с чанками | Все .md проиндексированы; hidden dirs skipped |
| `search(query, top)` | query str + индекс | list[(Chunk, score)] | Score > 0 только; ранжирование по убыванию |
| `scan_tree(root)` | Path к репо | ScanResult(hits, files_scanned) | critical_count блокирует CI merge |
| `safe_scan_tree(root)` | Path + timeout | ScanResult (+skipped logs) | ReDoS-safe; allowlist игнорирует примеры |
| `check_all()` | wiki_root, configs_dir | HealthReport(healthy, warnings) | Exit code 0/1 для мониторинга |

## Зависимости

**Runtime**: stdlib only (re, dataclasses, pathlib, logging, signal).  
**Dev**: pytest, ruff, mypy (через pyproject.toml [dev]).  
**Внешние сервисы**: нет (всё локально; Kroki.io используется лишь skills'ами для диаграмм).

## Эволюция версий

- **v0.2.0**: Монолитные скрипты → пакетная архитектура (ADR-001).
- **v0.3.0**: Гигиена репо, унификация сканеров, BM25 кэш, health-check.
- **v0.4.0-prep**: Governance, exceptions, logging, NO_COLOR, контракт-тесты.
- **v0.5.0**: ReDoS protection (safe_scan), benchmark в CI, visual architecture.
