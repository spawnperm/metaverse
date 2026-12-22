# Quickstart — первые 10 минут с wiki-core

> Diátaxis: **tutorial**. Цель — от установки до первого поиска и health-check.
> Справка по любой команде: `<команда> --help`.

## 1. Установка
```bash
git clone https://github.com/spawnperm/metaverse && cd metaverse
pip install -e ".[dev]"        # ядро wiki-core + CLI + dev-инструменты
# либо полная установка экосистемы (навыки + wiki):
bash scripts/install.sh
```

## 2. База знаний
По умолчанию wiki живёт в `~/UnslothWiki` (вне проектных песочниц).
Если её нет — скопируй шаблон: `cp -r wiki ~/UnslothWiki`.

## 3. Индексация и поиск
```bash
wiki-index                     # построить/обновить BM25-индекс
wiki-search "как подключить MCP" --top 5 --json
```

## 4. Здоровье и агенты
```bash
wiki-health --json             # exit 0 = healthy, 1 = degraded (для мониторинга)
wiki-agents list --json        # реестр автономных агентов
```

## 5. Ретроспектива и импорт находок
```bash
wiki-retro                     # гипотезы, требующие подтверждения
wiki-import --agent all        # автоимпорт находок из сессий агентов
```

## Дальше
- [Архитектура](architecture-diagram.md) · [API](api.md) · [Glossary](glossary.md)
- [Operations runbook](operations.md) · [Troubleshooting](guides/troubleshooting.md)
- Принципы ведения wiki: `wiki/INDEX.md` (читать ДО задачи, писать ПОСЛЕ).
