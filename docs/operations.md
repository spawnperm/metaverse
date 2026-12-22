# Operations runbook — эксплуатация и мониторинг

> Diátaxis: **how-to** для сопровождения wiki-core в бою.

## Логи
- Уровень: `WIKI_LOG_LEVEL` (DEBUG/INFO/WARNING/ERROR).
- JSON-режим для машинной обработки: `WIKI_LOG_FORMAT=json` (см. `logging_setup.py`).
- Логи cron-задач: `~/UnslothWiki/.index/import.log`, `retro.log`; отчёт — `.index/last-retro.txt`.
- Ротация: logrotate или архивирование `.index/*.log` > 10M; не раздувать диск.

## Метрики
- Реестр `wiki_core.metrics`: потокобезопасные counters/durations.
- Ключевые: длительность индексации, hit-rate BM25-кэша, файлы/чанки, длительность скана.

## Health / мониторинг
```bash
wiki-health --json        # healthy + checks; exit 0/1 — готовый probe для cron/мониторинга
```
- Алерт при `healthy=false` или деградации checks (agents-catalog, configs, index).

## Расписание (cron)
```
0 8 * * *  wiki-import --agent all >> ~/UnslothWiki/.index/import.log 2>&1
0 9 * * 1  wiki-retro >> ~/UnslothWiki/.index/retro.log 2>&1
```
- Nightly CI (вс 03:00 UTC) — полный прогон + security для раннего обнаружения регрессий.

## Безопасность перед коммитом
```bash
python skills/repo-hygiene/hygiene.py secrets .
```
- Секреты только через env / файлы `chmod 600`; найденный секрет — ротация + чистка истории.

## Инциденты
- [Troubleshooting](guides/troubleshooting.md) — 12 типовых проблем.
- Откат: `git revert` + прогон CI; не force-push в main.
