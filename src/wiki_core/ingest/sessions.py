"""Сканирование сессий агентов и извлечение находок.

Дизайн: чистые функции + инъекция зависимостей (пути, паттерны) —
легко мокать в тестах, расширять новыми агентами без правки ядра.
"""

from __future__ import annotations

import glob
import os
import re
from pathlib import Path

from ..models import Finding

# Реестр агентов: имя → шаблон пути к сессиям (расширяем без правки кода ядра)
AGENT_SESSION_DIRS: dict[str, str] = {
    "pi": "~/.pi/agent/sessions",
    "dsh": "~/.dsh/sessions",
    "opencode": "~/.local/share/opencode",
    "hermes": "~/.hermes/sessions",
}

# Паттерны находок: (regex, kind). Порядок важен — первые совпадения приоритетнее.
FINDING_PATTERNS: list[tuple[re.Pattern, str]] = [
    (re.compile(r"(?:решение|solution|fix|решил)[^\n]{10,200}", re.IGNORECASE), "решение"),
    (re.compile(r"(?:оказалось|found|обнаружил|выяснил)[^\n]{10,200}", re.IGNORECASE), "факт"),
    (re.compile(r"(?:работает|works|успешно|success)[^\n]{5,150}", re.IGNORECASE), "проверено"),
    (
        re.compile(r"(?:не работает|fails|ошибк|error|failed)[^\n]{10,200}", re.IGNORECASE),
        "проблема",
    ),
    (re.compile(r"(?:команда|command|curl|npm|pip|git)[^\n]{10,250}", re.IGNORECASE), "команда"),
]

MAX_SNIPPET = 300
MAX_FILES_PER_AGENT = 20


def extract_findings(text: str) -> list[Finding]:
    """Извлекает потенциальные находки из текста сессии."""
    findings: list[Finding] = []
    for pattern, kind in FINDING_PATTERNS:
        for m in pattern.finditer(text):
            snippet = m.group(0).strip()
            if len(snippet) >= 15:
                findings.append(
                    Finding(agent="", source_file="", kind=kind, snippet=snippet[:MAX_SNIPPET])
                )
    return findings


def scan_sessions(agent: str = "all", max_files: int = MAX_FILES_PER_AGENT) -> list[Finding]:
    """Сканирует сессии указанных агентов, возвращает дедуплицированные находки."""
    agents = list(AGENT_SESSION_DIRS) if agent == "all" else [agent]
    seen: set[str] = set()
    results: list[Finding] = []
    for name in agents:
        template = AGENT_SESSION_DIRS.get(name)
        if not template:
            continue
        sdir = Path(os.path.expanduser(template))
        if not sdir.is_dir():
            continue
        files: list[Path] = []
        for ext in ("*.json", "*.jsonl", "*.log", "*.txt"):
            files.extend(Path(p) for p in glob.glob(str(sdir / "**" / ext), recursive=True))
        files.sort(key=lambda p: p.stat().st_mtime, reverse=True)
        for sf in files[:max_files]:
            try:
                text = sf.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            if len(text) < 100:
                continue
            for f in extract_findings(text):
                key = f.dedup_key()
                if key in seen:
                    continue
                seen.add(key)
                f.agent, f.source_file = name, sf.name
                results.append(f)
    return results
