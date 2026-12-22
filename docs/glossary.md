# Glossary — ubiquitous language экосистемы

Термины фиксируются здесь (DDD: единый язык). Обновляй при появлении новых понятий.

| Термин | Определение |
|--------|-------------|
| **LLM-Wiki** | Эволюционная база знаний студии (`~/UnslothWiki`), RAG-источник для всех агентов. |
| **RAG** | Retrieval-Augmented Generation: поиск релевантных чанков перед ответом агента. |
| **BM25** | Функция ранжирования (Okapi BM25) для полнотекстового поиска по wiki. |
| **Chunk** | Фрагмент markdown-документа, единица индексации и выдачи поиска. |
| **SolutionRecord** | Запись решения в `wiki/solutions/`: проблема → решение → источник → статус. |
| **Finding** | Находка, извлечённая из сессии агента (кандидат в SolutionRecord). |
| **Status** | Статус записи: проверено / гипотеза / опровергнуто. Устаревшее не удаляют, а помечают. |
| **ADR** | Architecture Decision Record: контекст → варианты → решение → последствия (`docs/adr/`). |
| **Diátaxis** | Организация доков: tutorials / how-to / reference / explanation. |
| **11 контуров** | Plan·Code·Build·Test·Release·Sustain·Monitor·Analyze·Manage·Govern·Secure. |
| **ReDoS** | Regular-expression Denial of Service; `safe_scan` ограничивает время regex-матчинга. |
| **safe_scan** | ReDoS-устойчивый скан секретов с allowlist для примеров/доков. |
| **allowlist** | Пометка `# hygiene: allow` / пути-примеры, исключаемые из скана секретов. |
| **NO_COLOR** | Стандарт отключения ANSI-цветов в CLI (NO_COLOR/FORCE_COLOR). |
| **Agent catalog** | Реестр автономных агентов (`docs/agents-catalog.md`) с программным API. |
| **Metrics registry** | Потокобезопасные счётчики/длительности (`wiki_core.metrics`). |
| **Incremental indexing** | Переиндексация только изменённых файлов (mtime-manifest). |
| **Entry point** | CLI-команда из `[project.scripts]`: wiki-index/search/retro/import/health/agents. |
