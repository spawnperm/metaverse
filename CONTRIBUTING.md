# Вклад в проект

## Antes anything: прочитайте wiki
Проект следует принципу **documents-first**: сначала спецификация, потом код.
Изучите `wiki/INDEX.md`, `docs/api.md` (контракт) и `docs/adr/` (архитектурные решения).

## Workflow
1. Fork → branch от `main` (`feat/<тема>` или `fix/<тема>`).
2. Изменения + тесты (новый код требует тестов; покрытие ядра держим ≥ 60%).
3. Локальная проверка перед PR:
   ```bash
   make test       # все тесты должны проходить
   make lint       # ruff + mypy чисто
   make security   # скан секретов чист
   wiki-health     # health-check зелёный
   ```
4. PR с описанием: что изменилось, зачем, как проверено.

## Контракты и версионирование
- Публичный API описан в `docs/api.md`; изменение сигнатур = breaking change = мажорная версия + запись в CHANGELOG + ADR.
- Cada значимое архитектурное решение → новый файл в `docs/adr/NNN-тема.md`.
- Записи базы знаний (`wiki/solutions/`) — по шаблону ADR со статусами (проверено/гипотеза/опровергнуто).

## Стиль кода
- Ruff (line-length 100) + ruff format; mypy для типизации ядра.
-Docstrings на публичных функциях/классах (русская или английская — единообразно в модуле).
- Никаких literal секретов: только env-ссылки. CI блокирует нарушителей.

## Тесты
- pytest; юнит-тесты модулей + интеграционные циклы в `tests/`.
- Новый модуль → свой `test_<модуль>.py`.
- Прогон всех тестов одним `pytest` (conftest.py собирает 4 каталога).


## Regeneration & Maintenance Commands

При изменении CLI аргументов, schemas или каталога агентов выполняйте соответствующую регенерацию перед коммитом:

```bash
# OpenAPI spec из live argparse introspection (CI проверит drift автоматически)
python3 scripts/generate_openapi_spec.py

# HTML dashboard + catalog viewer (WCAG 2.1 AA compliant)
python3 scripts/generate_dashboard.py
python3 scripts/generate_catalog_viewer.py

# BM25 индекс локальной wiki после изменений в контенте
make index          # или wiki-index ~/UnslothWiki для custom paths

# Benchmark history recording (запускается автоматически в CI, но можно вручную)
BENCH_METRICS='{"custom_metric": 42.0}' python3 benchmarks/record_history.py
python3 benchmarks/record_history.py --trend   # просмотр трендов за последние runs
```

**CI gates которые защитят от пропуска**: agents-catalog-validation job включает OpenAPI spec drift detection (semantic comparison), JSON Schema validation каталогаagents и config sync dry-run. Если вы forgot regenerate — CI упадёт с actionable message указывающим точную команду восстановления.

Makefile targets доступны для всех часто используемых операций: `make test`, `make lint`, `make security`, `make index`, `make search Q="..."`, `make health`, `make dashboard`. Полный список: `make help` или смотрите targets в Makefile directly.
