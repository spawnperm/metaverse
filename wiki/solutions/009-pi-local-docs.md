# Решение 009: pi сообщает локальные пути доков и примеров в README пакета
Дата: 2026-12-22 · Статус: проверено · Теги: pi, docs, extensions, node-modules

**Проблема**: при чтении доков pi ссылки вида docs/... и examples/... не резолвятся
от рабочей директории — нужны реальные пути внутри установленного пакета.

**Решение**: README пакета @earendil-works/pi-coding-agent печатает «Additional docs» и
«Examples»: доки лежат в /home/mirovisor/.unsloth/node/lib/node_modules/@earendil-works/pi-coding-agent/docs,
примеры (extensions, custom tools, SDK) — в .../examples. Ссылки docs/... и examples/...
резолвить от этих каталогов (вывод pi в сессии от 2026-12-21).

**Где применимо**: навык external-agents-cli; разработка extensions/custom tools для pi;
чтение SDK-примеров без поиска в сети.

**Источник**: лог сессии pi 2026-12-21 (фрагменты 1–2 автоимпорта DRAFT-pi-2026-12-22),
проверено агентом по прямому выводу pi; смежное: решение 003 (подключение агентов).
