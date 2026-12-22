#!/usr/bin/env python3
# DEPRECATED (v0.2.0): используйте пакет wiki-core (pip install -e .). удаление в v0.3.0.
"""Ретроспектива LLM-Wiki: находит записи со статусом гипотеза/опровергнуто,
формирует отчёт с действиями для агента. Cron: еженедельно пн 09:00."""
import os, re, json, datetime

WIKI = os.path.dirname(os.path.abspath(__file__))
SOLUTIONS = os.path.join(WIKI, "solutions")
TODAY = datetime.date.today()

def parse_status(text):
    m = re.search(r"Статус:\s*(проверено|гипотеза|опровергнуто)", text)
    return m.group(1) if m else None

def parse_date(text):
    m = re.search(r"Дата:\s*(\d{4}-\d{2}-\d{2})", text)
    return datetime.date.fromisoformat(m.group(1)) if m else None

def main():
    report = []
    hypotheses = []
    files = [f for f in sorted(os.listdir(SOLUTIONS)) if f.endswith(".md")]
    for fn in files:
        text = open(os.path.join(SOLUTIONS, fn)).read()
        status = parse_status(text)
        date = parse_date(text)
        age = (TODAY - date).days if date else None
        if status == "гипотеза":
            hypotheses.append(fn)
            report.append(f"[ГИПОТЕЗА] {fn}" + (f" — возраст {age} дн." if age else ""))
        elif status == "опровергнуто":
            topic = re.search(r"# Решение \d+: (.+)", text)
            if topic:
                key = topic.group(1)[:25].lower()
                newer = any(key in open(os.path.join(SOLUTIONS, o)).read().lower()
                            for o in files if o != fn)
                if not newer:
                    report.append(f"[ОПРОВЕРГНУТО без замены] {fn}: '{topic.group(1)}'")

    idx_path = os.path.join(WIKI, ".index", "bm25.json")
    n_chunks = 0
    if os.path.exists(idx_path):
        try: n_chunks = json.load(open(idx_path)).get("N", 0)
        except Exception: pass

    summary = f"""=== РЕТРОСПЕКТИВА WIKI · {TODAY.isoformat()} ===
Записей solutions: {len(files)} | Чанков в индексе: {n_chunks}
Гипотез к подтверждению: {len(hypotheses)}

{chr(10).join(report) if report else 'Все записи актуальны ✅'}

ДЕЙСТВИЯ ДЛЯ АГЕНТА:
1. Для каждой [ГИПОТЕЗА]: проверить comando/запуском; обновить статус.
2. Для [ОПРОВЕРГНУТО без замены]: создать новую запись-решение.
3. Перестроить индекс: python3 {WIKI}/build_index.py
"""
    print(summary)
    os.makedirs(os.path.join(WIKI, ".index"), exist_ok=True)
    with open(os.path.join(WIKI, ".index", "last-retro.txt"), "w") as f:
        f.write(summary)

if __name__ == "__main__":
    main()
