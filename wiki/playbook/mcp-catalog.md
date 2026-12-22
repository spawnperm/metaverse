# Каталог готовых MCP-серверов и фреймворков (GitHub)

## Проверенные в этой студии
| Сервер | Пакет | Статус | Назначение |
|---|---|---|---|
| markitdown-mcp | `uvx markitdown-mcp` | ✅ работает (handshake проверен вручную) | чтение docx/xlsx/pptx/pdf → markdown; инструмент convert_to_markdown(uri) |
| excel-mcp-server | `npx @negokaz/excel-mcp-server` | конфиг готов, не тестирован | xlsx чтение/запись/формулы |
| office-powerpoint-mcp | `uvx office-powerpoint-mcp-server` | конфиг готов | правка pptx |

## Каталог для подключения под задачи (проверять перед установкой!)
- **GitHub MCP**: `github/github-mcp-server` — репо, issues, PR (нужен токен).
- **Playwright MCP**: `microsoft/playwright-mcp` — веб-автоматизация со скриншотами.
- **Context7**: `upstash/context7` — актуальная документация библиотек в контекст агента.
- **Sequential Thinking**: `smithery-ai/server-sequential-thinking` — структурированное рассуждение.
- **Memory**: `@modelcontextprotocol/server-memory` — персистентная память знаний агента.
- **Filesystem**: `@modelcontextprotocol/server-filesystem` — безопасный доступ к файлам.

## Фреймворки/алгоритмы для RAG-БЗ (из практики)
- Хранение: markdown-файлы (человекочитаемо + grep-поиск) + векторный индекс поверх.
- Эмбеддинги: `sentence-transformers/all-MiniLM-L6-v2` (лёгкий, 384 dim, CPU).
- ВекХранилище: FAISS (простой) или Chroma (с метадатами); для <10k записей достаточно numpy cosine.
- Гибрид: BM25/grep для точных терминов + вектора для смысла (лучшее качество на практике).

## Правило выбора MCP
1. Сначала спроси: есть ли это уже как скил Unsloth? (навыки предпочтительнее MCP — нет серверного процесса).
2. Потом: готовый npm/pip пакет с активным репо (смотри stars + дату последнего коммита).
3. никогда не запускай MCP из непроверенного источника без чтения исходников (MCP = код с правами!).
