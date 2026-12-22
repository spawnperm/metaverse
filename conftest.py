"""Корневой conftest: делает тесты из всех каталогов запускаемыми одним pytest-прогоном.

Добавляет src/ и tools/ в sys.path, чтобы импорты wiki_core и assistant_agent
работали без установки пакета (для CI и локальной разработки).
"""
import sys
from pathlib import Path

ROOT = Path(__file__).parent
for subdir in ("src", "tools"):
    p = str(ROOT / subdir)
    if p not in sys.path:
        sys.path.insert(0, p)

# Тесты скилов имеют свои test_*.py рядом с кодом — собираем их через rootdir
collect_ignore_glob = ["*/node_modules/*", "*/.git/*"]
