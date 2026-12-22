---
name: github-api-commits
description: 'Чтение репозиториев и атомарные коммиты/пуш через GitHub REST API
  (Git Data API), когда git-транспорт в песочнице зависает или недоступен.
  Использовать вместо git clone/push при фильтрованном egress: api.github.com
  доступен, а git-remote-https — нет. Токен только из env GITHUB_TOKEN.'
---

# Навык: коммиты в GitHub через REST API (без git-транспорта)

## Что это
Мини-клиент `github_api.py` (stdlib, без зависимостей): дерево репо, чтение файлов,
атомарный коммит набора файлов (blobs → tree → commit → update ref) и пуш в ветку.
Замена `git clone/push`, когда HTTPS-транспорт git заблокирован или зависает.

## Когда использовать
- `git clone`/`git push` зависает, но `https://api.github.com` отвечает (проверено 2026-12-22, решение 006).
- CI/агент без установленного git или без интерактивного терминала.
- Нужен один атомарный коммит из нескольких файлов без рабочего клона.

## Проверенные факты среды (2026-12-22)
- TCP github.com:443 может быть открыт, но git-remote-https не передаёт данные (clone висит >60 с).
- api.github.com при этом отвечает 200 — REST работает.
- Лимит вызова песочницы ~20 с: долгие операции запускай фоном (Popen + лог) или дроби на короткие шаги; блобы создавай параллельно.

## Как использовать
```bash
source ~/.config/api-keys/github.env   # export GITHUB_TOKEN=... (файл chmod 600)
python3 github_api.py whoami
python3 github_api.py tree owner/repo --branch main
python3 github_api.py read owner/repo wiki/INDEX.md
python3 github_api.py commit owner/repo --branch main \
    -m "feat: ..." --file docs/new.md=/tmp/new.md --file README.md=/tmp/README.md \
    --author-name "Agent" --author-email "agent@example.com"
```

## Жёсткие правила
- Токен только из env (GITHUB_TOKEN/GH_TOKEN); не передавать в URL, не печатать, не коммитить.
- Встроенный сканер секретов блокирует коммит при находке ключа/токена в файлах.
- Коммит атомарен: ref обновляется только после успешного создания tree+commit; force=False.
- Перед правкой существующих файлов читай их текущую версию через `read`, не перезаписывай вслепую.
- Тесты: `python3 test_github_api.py` (без сети).
