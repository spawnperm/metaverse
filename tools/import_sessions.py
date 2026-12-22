#!/usr/bin/env python3
# DEPRECATED (v0.2.0): используйте пакет wiki-core (pip install -e .). удаление в v0.3.0.
"""Автоимпорт находок из сессий внешних агентов в LLM-Wiki.
Сканирует директории сессий агентов, извлекает новые факты/решения,
предлагает их как черновики записей solutions/DRAFT-*.md для проверки агентом.
Запуск: python3 import_sessions.py [--agent pi|dsh|opencode|hermes|all]
"""
import os, sys, json, re, glob, hashlib
from datetime import date

WIKI = os.path.dirname(os.path.abspath(__file__))
DRAFTS = os.path.join(WIKI, "solutions")
TODAY = date.today().isoformat()

# Директории сессий агентов (проверенные пути этой студии)
AGENT_SESSION_DIRS = {
    "pi": os.path.expanduser("~/.pi/agent/sessions"),
    "dsh": os.path.expanduser("~/.dsh/sessions"),
    "opencode": os.path.expanduser("~/.local/share/opencode"),
    "hermes": os.path.expanduser("~/.hermes/sessions"),
}

# Ключевые паттерны «находок» в тексте сессии
FINDING_PATTERNS = [
    (r"(?:решение|solution|fix|решил)[^\n]{10,200}", "решение"),
    (r"(?:оказалось|found|обнаружил|выяснил)[^\n]{10,200}", "факт"),
    (r"(?:работает|works|успешно|success)[^\n]{5,150}", "проверено"),
    (r"(?:не работает|fails|ошибк|error|failed)[^\n]{10,200}", "проблема"),
    (r"(?:команда|command|curl|npm|pip|git)[^\n]{10,250}", "команда"),
]

def extract_findings(text):
    """Извлекает потенциальные находки из текста сессии."""
    findings = []
    for pattern, kind in FINDING_PATTERNS:
        for m in re.finditer(pattern, text, re.IGNORECASE):
            snippet = m.group(0).strip()
            if len(snippet) > 15:
                findings.append((kind, snippet[:300]))
    return findings

def dedup_key(text):
    return hashlib.md5(text.lower().encode()).hexdigest()[:12]

def main():
    agent_filter = "all"
    if "--agent" in sys.argv:
        ai = sys.argv.index("--agent")
        agent_filter = sys.argv[ai + 1] if ai + 1 < len(sys.argv) else "all"

    all_findings = []
    seen_keys = set()

    # Существующие записи wiki (для дедупликации)
    existing = set()
    for fn in os.listdir(DRAFTS):
        if fn.endswith(".md"):
            content = open(os.path.join(DRAFTS, fn)).read().lower()
            existing.add(dedup_key(content[:500]))

    agents = AGENT_SESSION_DIRS.keys() if agent_filter == "all" else [agent_filter]
    for agent in agents:
        sdir = AGENT_SESSION_DIRS.get(agent)
        if not sdir or not os.path.isdir(sdir):
            continue
        # Ищем файлы сессий (json/jsonl/log/txt)
        session_files = []
        for ext in ("*.json", "*.jsonl", "*.log", "*.txt", "*.zstd"):
            session_files.extend(glob.glob(os.path.join(sdir, "**", ext), recursive=True))
        # Берём свежие (последние 20 файлов по mtime)
        session_files.sort(key=os.path.getmtime, reverse=True)
        session_files = session_files[:20]

        for sf in session_files:
            try:
                if sf.endswith(".zstd"):
                    # Пропускаем сжатые (требуют доп. зависимости) — логируем
                    continue
                text = open(sf, errors="ignore").read()
                if len(text) < 100: continue
                findings = extract_findings(text)
                for kind, snippet in findings:
                    key = dedup_key(snippet)
                    if key in seen_keys or key in existing:
                        continue
                    seen_keys.add(key)
                    all_findings.append({
                        "agent": agent, "source_file": os.path.basename(sf),
                        "kind": kind, "snippet": snippet
                    })
            except Exception:
                continue

    if not all_findings:
        print("Новых находок не найдено (или все уже в wiki). ✅")
        return

    # Группируем по агенту и создаём DRAFT-записи
    drafts_dir = os.path.join(DRAFTS)
    created = 0
    by_agent = {}
    for f in all_findings:
        by_agent.setdefault(f["agent"], []).append(f)

    for agent, findings in by_agent.items():
        draft_path = os.path.join(drafts_dir, f"DRAFT-{agent}-{TODAY}.md")
        lines = [
            f"# Черновик находок из сессий: {agent}",
            f"Дата автоимпорта: {TODAY} · Статус: гипотеза (требует проверки агентом)",
            f"Источник: сессии {agent} ({len(findings)} находок)",
            "",
            "## Извлечённые фрагменты",
            ""
        ]
        for i, f in enumerate(findings[:30], 1):  # максимум 30 на черновик
            lines.append(f"{i}. [{f['kind']}] ({f['source_file']}): {f['snippet']}")
        lines += [
            "",
            "## Инструкция для агента",
            "Проверь каждый фрагмент: если это значимое решение/факт — оформи отдельную запись",
            "solutions/NNN-тема.md со статусом 'проверено' и удали этот черновик.",
            "Если фрагмент мусор — просто удали черновик."
        ]
        with open(draft_path, "w") as fh:
            fh.write("\n".join(lines))
        print(f"✅ Создан черновик: {os.path.basename(draft_path)} ({len(findings)} находок)")
        created += 1

    if created == 0:
        print("Все находки уже покрыты существующими записями или черновиками.")

if __name__ == "__main__":
    main()
