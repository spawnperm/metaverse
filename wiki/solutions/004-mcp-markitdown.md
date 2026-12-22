# Решение 004: MCP-сервер markitdown — статус интеграции
Дата: 2026-12-22 · Статус: частично решено · Теги: mcp, markitdown, dsh, pi

**Выяснено**:
1. Сам сервер исправен: ручной JSON-RPC handshake через stdio (initialize, notifications/initialized,
   tools/list) возвращает инструмент convert_to_markdown(uri).
2. В Pi агенте сервер подключён и виден (pi mcp list → connected, 1 tool). Конфиг: mcp.json в
   агент-директории.
3. В dsh тулзы не появляются. Причины-фильтры:
   - версия пакета-менеджера должна совпадать с версией dsh (ставить ровно ту же rc-ветку);
   - peer-зависимости ставить вручную точными версиями (autoInstallPeers выключен);
   - схема server-row запрещает поле enabled в конфиге — строка с ним молча падает валидацией;
   - profile-dependencies конфликтуют с bundled-версиями основного пакета;
   - образец правильной архитектуры: bundle cua-mcp с insert-секциями в cordis.patch.yml.

**Обходной путь**: конвертацию офисных документов делать через Pi (MCP работает) или прямой вызов
markitdown из venv-питона.
