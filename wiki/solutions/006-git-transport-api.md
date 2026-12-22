# Решение 006: git-транспорт зависает в песочнице — коммиты через GitHub REST API
Дата: 2026-12-22 · Статус: проверено · Теги: git, github, rest, sandbox, network, security

**Проблема**: `git clone https://github.com/…` зависает навсегда: TCP github.com:443 открыт,
но git-remote-https не передаёт данные; при этом `https://api.github.com` отвечает 200.
Лимит вызова песочницы ~20 с убивает долгие команды.

**Решение**: не использовать git-транспорт; читать репо через contents/trees API,
коммитить атомарно через Git Data API: blobs → tree(base_tree) → commit(parents=[head]) → PATCH ref (force=False).
Готовый клиент: `skills/github-api-commits/github_api.py` (stdlib, токен из env GITHUB_TOKEN,
встроенный сканер секретов). Долгие операции — фоном (Popen + лог) или короткими шагами;
блобы создавать параллельно (ThreadPoolExecutor).

**Где применимо**: песочницы с фильтрованным egress, CI без git, агенты без терминала;
любая автоматизация коммитов (в т.ч. автоимпорт wiki).

**Источник**: личный тест 2026-12-22 (сессия Claude): socket github.com:443 OK;
GET api.github.com/zen → 200; git clone hang >60 s; коммит через REST выполнен этим методом.
Смежное: решение 005 (ключи), навык repo-hygiene (сканер перед коммитом).
