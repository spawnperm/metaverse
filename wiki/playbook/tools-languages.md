# Playbook: выбор инструментов и языков под задачу

## Матрица выбора (проверено в среде Unsloth Studio)
| Задача | Инструмент | Язык | Примечание |
|---|---|---|---|
| Презентации PPTX | python-pptx | Python (venv studio!) | SVG не принимает — только PNG/JPG |
| Word/Excel/чтение офисных | python-docx, openpyxl, markitdown | Python | markitdown читает docx/xlsx/pptx/pdf |
| Диаграммы (flow/gantt/mindmap) | Mermaid → Kroki.io | CLI curl | mmdc/puppeteer в песочнице НЕ работает |
| Быстрые скрипты/утилиты | stdlib | Python 3.13 | venv: /home/mirovisor/.unsloth/studio/unsloth_studio/bin/python3 |
| CLI-агенты (coding tasks) | dsh / pi / opencode / hermes | — | все подключены к RouterAI |
| Веб-автоматизация без GUI | curl + JSON API | bash | GitHub/npm/Kroki API |
| ML/векторный поиск (RAG) | sentence-transformers + FAISS/Chroma | Python | для эмбеддингов БЗ |

## Критические факты среды
- Системный pip (/usr/bin) блокируется PEP 668 → ВСЕГДА venv Unsloth Studio.
- node/npm: /home/mirovisor/.unsloth/node/bin (добавить в PATH); pnpm установлен там же.
- uv/uvx доступны: `uvx PACKAGE` запускает Python-инструменты изолированно (markitdown-mcp и т.п.).
- ImageMagick `convert` есть: SVG→PNG локально.
- zip команды нет → архивируй через Python zipfile.

## Выбор linguagem по задаче (общее правило)
- Прототип/автоматизация/данные → Python.
- CLI-утилиты с.strict-типами → Go или Rust (если сборка доступна).
- Веб-интерфейсы/TUI → TypeScript/Node.
- Тяжёлый ML → Python + CUDA (среда студии имеет GPU-стек torch/cu130).
