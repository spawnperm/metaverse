# Playbook: верные способы поиска в интернете

## Проверенная тактика (из pracтики этой студии)
1. **Сначала точный запрос с кавычками** для nazvanie инструментов: `"tool-name" github install`.
   Обычные слова теряют точность; кавычки + имя пакета дают официальный репозиторий первым.
2. **GitHub API напрямую** (без браузера, быстрее веб-поиска для проверки существования):
   `curl -s https://api.github.com/repos/OWNER/REPO` → language, stars, default_branch;
   `.../releases/latest` → есть ли бинарные релизы;
   `.../contents/` → структура репо без клонирования.
3. **npm registry прежде установки**: `npm view PACKAGE versions --json` — проверяет реальное
   существование версий (ловит ETARGET до траты времени на install).
4. **pip index versions PACKAGE** — аналог для Python.
5. **Документация через browser_navigate** когда web_search даёт только сниппеты; якоря вида
   `docs.site/page#section` работают для чтения конкретных разделов.
6. **Kroki.io для рендеринга диаграмм без браузера**: POST mermaid-код → SVG/PNG
   (`curl -s https://kroki.io/mermaid/png --data-binary @file.mmd`). Обходит блокировку
   загрузки Chrome puppeteer в песочнице.
7. **Browser panel НЕ открывает localhost** сам — пользователь должен ввести адрес сам;
   для диагностики локальных серверов используй curl/логи, не браузер.

## Ловушки, замеченные в работе
- Web-поиск иногда выдаёт SEO-клоны документации (hermesagent.com, hermes-agent.ai и т.п.) —
  сверяйся с официальным GitHub-репозиторием проекта.
- Песочница Unsloth блокирует внешние ресурсы в HTML-страницах (CDN) — делай превью автономными
  (инлайн base64).
