"""Контракт-тест: документация не ссылается на удалённые/несуществующие API.

Защита от documentation drift после рефакторингов (как было с observability
упрощением в 7bffaca где api.md остался описывать удалённый TraceContext).
"""

import re
from pathlib import Path

ROOT = Path(__file__).parent.parent


def _public_api_symbols():
    """Все символы из wiki_core.__all__."""
    import wiki_core

    return set(wiki_core.__all__)


def test_api_md_no_deleted_symbol_references():
    """api.md code blocks не упоминают TraceContext который был удалён при YAGNI simplification."""
    api_md = (ROOT / "docs" / "api.md").read_text(encoding="utf-8")

    # Извлекаем identifiers из python code blocks
    symbols_in_docs = set()
    for block in re.findall(r"```python\n(.*?)```", api_md, re.DOTALL):
        for line in block.split("\n"):
            line = line.strip()
            for m in re.finditer(r"^([A-Z][A-Za-z0-9_]+|[a-z_][A-Za-z0-9_]+)\(", line):
                symbols_in_docs.add(m.group(1))

    assert "TraceContext" not in symbols_in_docs, (
        "api.md всё ещё ссылается на TraceContext удалённый при YAGNI simplification (commit 7bffaca)"
    )


def test_readme_wiki_core_tree_modules_exist():
    """Python-модули wiki_core в README дереве существуют на диске."""
    readme = (ROOT / "README.md").read_text(encoding="utf-8")

    # Ищем строки вида "├── modulename/" или "└── modulename/" в секции architecture
    tree_lines = [ln for ln in readme.split("\n") if re.match(r"^[│├└─ ]*[├└]── \w+/", ln)]
    tree_modules = {
        re.search(r"[├└]── (\w+)/?", ln).group(1)
        for ln in tree_lines
        if re.search(r"[├└]── (\w+)/?", ln)
    }

    existing = {
        d.name
        for d in (ROOT / "src" / "wiki_core").iterdir()
        if d.is_dir() and d.name != "__pycache__"
    }

    # Фильтруем только те что похожи на python modules (не skills/wiki/configs которые верхнего уровня)
    package_like = {
        m
        for m in tree_modules
        if m in existing
        or m
        in {
            "agents",
            "cli",
            "config",
            "health",
            "index",
            "ingest",
            "metrics",
            "observability",
            "plugins",
            "retro",
            "schemas",
            "security",
        }
    }
    missing = package_like - existing

    assert not missing, f"README tree перечисляет несуществующие wiki_core модули: {missing}"


def test_cli_json_flags_documented_in_api_md():
    """api.md содержит упоминание --json для всех команд его поддерживающих."""
    api_md = (ROOT / "docs" / "api.md").read_text(encoding="utf-8")

    # Все шесть CLI модулей теперь имеют --json (v0.12.7+)
    commands_with_json = [
        "wiki-index",
        "wiki-search",
        "wiki-import",
        "wiki-retro",
        "wiki-health",
        "wiki-agents",
    ]

    missing_docs = [cmd for cmd in commands_with_json if cmd not in api_md]
    assert not missing_docs, f"Команды отсутствуют в api.md: {missing_docs}"

    # Ключевой индикатор: таблица должна содержать столбец JSON output или упоминание principle
    assert "JSON output" in api_md or "machine-readable" in api_md.lower(), (
        "api.md не документирует JSON режимы как feature"
    )
