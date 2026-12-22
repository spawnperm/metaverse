# Troubleshooting Guide

Частые проблемы и их решения. Формат: симптом → диагностика → решение.

## Установка и окружение

### `ModuleNotFoundError: No module named 'wiki_core'`
**Диагностика**: пакет не установлен или используется системный python вместо venv.
```bash
# Проверить какой python:
which python3 && python3 -c "import wiki_core" 2>&1
# Решение: установить в venv Unsloth Studio:
/home/mirovisor/.unsloth/studio/unsloth_studio/bin/pip install -e ".[dev]"
```
**Грабля**: системный pip блокируется PEP 668 (externally-managed-environment). Всегда используйте venv-питон.

### `error: externally-managed-environment` при pip install
**Решение**: используйте `$HOME/.unsloth/studio/unsloth_studio/bin/pip` или `pip install --user`.

## Индекс и поиск

### `FileNotFoundError: индекс не найден ... выполните wiki-index`
**Диагностика**: BM25-индекс ещё не построен для вашей wiki.
```bash
wiki-index ~/UnslothWiki        # построить
wiki-search "запрос"            # теперь работает
```

### Поиск медленный на большой wiki (>500 записей)
**Диагностика**: полный rebuild каждый раз.
**Решение**: инкрементальная индексация уже встроена — `incremental_build()` переиндексирует только изменённые файлы (mtime manifest). Убедитесь что `.index/manifest.json` существует рядом с `bm25.json`.

### Результаты поиска странные / нерелевантные
**Диагностика**: Possibly устаревший индекс после ручного редактирования wiki.
**Решение**: `wiki-index` для полного перестроения. Проверьте что файлы не в hidden dirs (`.git`, `.index` пропускаются).

## Агенты и каталог

### `wiki-agents list` показывает 0 агентов
**Диагностика**: каталог `docs/agents-catalog.md` не найден по ожидавому пути или пустая секция таблицы.
**Решение**: проверьте что вы в корне metaverse repo; секция называется `## Сводная таблица`; строки начинаются с `|`.

### Online-check агентов падает с 403
**Диагностика**: GitHub API rate limit (60 req/hour без токена).
**Решение**: подождите час или используйте GITHUB_TOKEN environment variable. Online-check опционален — offline validate достаточно для CI.

### Config sync не находит целевые директории
**Диагностика**: агент не установлен (нет ~/.dsh, ~/.pi и т.д.).
**Решение**: `scripts/sync_agent_configs.sh --dry-run` покажет что будет сделано; установите нужного агента сначала.

## Безопасность

### Сканер нашёл секрет в моём коде, но это тестовые данные
**Решение**: оберните литерал конкатенацией (`"sk-" + "test..."`) или добавьте `# noqa: secret-scan` для allowlist. Никогда не коммитьте literal ключи.

### Ложное срабатывание на легитимный паттерн
**Решение**: сообщите через SECURITY.md; временно используйте `extra_rules` параметр SecretScanner или override skip_dirs.

## Производительность

### Dashboard/scripts не находят wiki-core
**Диагностика**: $HOME резолвится в песочницу вместо реального home.
**Решение**: scripts/dashboard.sh уже использует абсолютный путь с fallback. Для своих скриптов проверяйте `[ -x "$VENV_PY" ]` перед использованием.

### Тесты падают по timeout в CI
**Диагностика**: медленная машина runner + large fixtures.
**Решение**: perf gates имеют запас (build<2s, load<500ms, search<10ms на 1000 chunks). Если падает стабильно — проверьте нет ли регрессии через benchmark напрямую.
