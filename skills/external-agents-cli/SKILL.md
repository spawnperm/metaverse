---
name: external-agents-cli
description: 'Запуск и управление внешними CLI-агентами (DeepSeek Harness dsh, Pi
  coding agent, OpenCode) из Unsloth Studio через терминал: запуск разовых задач (headless/print),
  проверка авторизации, настройка провайдеров. Использовать когда пользователь просит
  запустить задачу через dsh/pi/opencode или подключить одного из этих агентов.'
---

# Навык: внешние CLI-агенты (dsh, pi, opencode)

## Что установлено (проверено 2026-12)
| Агент | Пакет | Бинарник | Статус |
|---|---|---|---|
| DeepSeek Harness | `@deepseek-ai/dsh` (global npm, версия ~0.3.0-rc) | `dsh` → симлинк в `~/.local/bin/dsh` | ✅ установлен |
| Pi coding agent | `@earendil-works/pi-coding-agent` | `pi` → симлинк в `~/.local/bin/pi` | ✅ установлен |
| OpenCode | системный | `opencode` (`/usr/bin/opencode`, v2.x) | ✅ установлен, без авторизации |

ВАЖНО: node/npm лежат в `/home/mirovisor/.unsloth/node/bin` — добавляй в PATH перед вызовом npm/npx:
```bash
export PATH="/home/mirovisor/.unsloth/node/bin:$PATH"
```

## Типичные операции

### Разовая задача без интерактива (headless/print)
```bash
# DeepSeek Harness — один промпт, ответ в stdout и выход
dsh headless "сделай X"

# Pi — режим печати (не TUI)
pi -p "кратко объясни, что такое рекурсия"   # флаги смотри: pi --help

# OpenCode — non-interactive run
opencode run "проанализируй этот файл"        # если нет subcommand run — см. opencode --help
```
Всегда запускай из рабочей директории проекта и с таймаутом (`timeout 120 ...`), чтобы не зависать.

### Авторизация провайдера модели (нужна API-ключ от пользователя!)
```bash
pi auth login <provider> --api-key     # спроси ключ у пользователя
pi auth check                          # готов ли провайдер
opencode auth list                     # текущие интеграции
```
НИКОГДА не выдумывай ключи; запрашивай у пользователя и не сохраняй в файлы навыков.

### Диагностика
```bash
dsh --version && pi --version && opencode --version
pi list            # расширения pi
opencode models    # доступные модели opencode
```

## Ограничения среды
- Интерактивные TUI (полноэкранные режимы) в этом терминале недоступны — используй только headless/print/replay режимы.
- dsh при первом запуске создаёт $DSH_HOME (~/.dsh) с профилями; ошибка «No matching version» означает, что пакет ставился без тега — ставь `npm i -g @deepseek-ai/dsh@latest`.
- Если агент требует подтверждения инструментов — ищи флаг вида `--auto` / `--yes` в `--help` и применяй только с разрешения пользователя.

## Завершение
После запуска покажи пользователю вывод (обрезанный до существенного) и название использованного агента.
