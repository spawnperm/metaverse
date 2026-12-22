# Решение 003: Подключение CLI-агентов к OpenAI-совместимому роутеру (RouterAI)
Дата: 2026-12-22 · Статус: проверено · Теги: agents, routerai, dsh, pi, opencode, hermes

**Общий принцип**: все четыре агента говорят по OpenAI-compatible API; меняется только baseURL
и способ хранения ключа (через переменную окружения, не literal).

1. Pi coding agent: провайдеры описываются в models.json агент-директории (~/.pi/agent/models.json),
   не в settings.json. Поля провайдера: baseUrl, api: openai-completions, apiKey (или env-ссылка),
   compat.supportsDeveloperRole: false для совместимости. Проверка: pi auth check --provider <id>.

2. OpenCode: конфиг opencode.json в ~/.config/opencode; provider с npm-пакетом
   @ai-sdk/openai-compatible, options.baseURL, список моделей. Выбор модели флагом run.

3. DeepSeek Harness: всё настраивается через cordis.patch.yml профиля (headless НЕ читает
   settings.yaml профиля!). Entry llm-pi-ai объявляет роутер (baseURL, apiKeyEnv, models);
   entry agent-default-model выбирает модель по умолчанию. Ключ через переменную окружения.

4. Hermes Agent: config.yaml (model/provider/providers) + отдельный .env с ключом (права 600).

**Проверено реальными задачами**: каждый агент выполнил свою задачу и вернул корректный ответ.

**Нюансы среды**: node/npm лежат в отдельном каталоге (добавить в PATH); пакеты ставить с явной
версией (@latest может ловить ETARGET на rc-версиях); pnpm требуется для команд plugin dsh.
