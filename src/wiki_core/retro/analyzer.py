"""Анализ записей solutions/: гипотезы, опровержения без замены, устаревание."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

from ..models import SolutionRecord, Status

_STATUS_RE = re.compile(r"Статус:\s*(проверено|гипотеза|опровергнуто)")
_DATE_RE = re.compile(r"Дата:\s*(\d{4}-\d{2}-\d{2})")
_TITLE_RE = re.compile(r"# Решение (\d+): (.+)")


@dataclass
class RetroIssue:
    kind: str  # hypothesis | refuted_no_replacement | stale_verified
    record: SolutionRecord
    detail: str


@dataclass
class RetroReport:
    total: int = 0
    issues: list[RetroIssue] = field(default_factory=list)
    generated: date = field(default_factory=date.today)

    @property
    def ok(self) -> bool:
        return not self.issues

    def render(self) -> str:
        lines = [
            f"=== РЕТРОСПЕКТИВА WIKI · {self.generated.isoformat()} ===",
            f"Записей: {self.total} | Проблем: {len(self.issues)}",
            "",
        ]
        for issue in self.issues:
            r = issue.record
            lines.append(f"[{issue.kind}] #{r.number:03d} {r.title}: {issue.detail}")
        if not self.issues:
            lines.append("Все записи актуальны ✅")
        return "\n".join(lines)


def parse_record(path: Path) -> SolutionRecord | None:
    """Парсит ADR-запись из markdown файла."""
    text = path.read_text(encoding="utf-8", errors="replace")
    sm, dm, tm = _STATUS_RE.search(text), _DATE_RE.search(text), _TITLE_RE.search(text)
    if not (sm and dm and tm):
        return None
    status_map = {
        "проверено": Status.VERIFIED,
        "гипотеза": Status.HYPOTHESIS,
        "опровергнуто": Status.REFUTED,
    }
    tags_m = re.search(r"Теги:\s*([a-zA-Zа-яА-Я0-9_,\s-]+)", text)
    tags = tuple(t.strip() for t in tags_m.group(1).split(",")) if tags_m else ()
    return SolutionRecord(
        number=int(tm.group(1)),
        title=tm.group(2).strip(),
        status=status_map[sm.group(1)],
        recorded=date.fromisoformat(dm.group(1)),
        tags=tags,
        body=text,
        path=path,
    )


def analyze_solutions(solutions_dir: Path, today: date | None = None) -> RetroReport:
    """Полный анализ каталога solutions/."""
    today = today or date.today()
    report = RetroReport(generated=today)
    records: list[SolutionRecord] = []
    for path in sorted(solutions_dir.glob("*.md")):
        if path.name.startswith("DRAFT-"):
            continue
        rec = parse_record(path)
        if rec:
            records.append(rec)
    report.total = len(records)

    all_texts = {r.number: r.body.lower() for r in records}
    for rec in records:
        if rec.status == Status.HYPOTHESIS:
            report.issues.append(
                RetroIssue("hypothesis", rec, f"age {rec.age_days} дн., требует подтверждения")
            )
        elif rec.status == Status.REFUTED:
            key = rec.title[:25].lower()
            replaced = any(key in t for n, t in all_texts.items() if n != rec.number)
            if not replaced:
                report.issues.append(
                    RetroIssue("refuted_no_replacement", rec, "нет новой записи по теме")
                )
        elif rec.status == Status.VERIFIED and rec.age_days > 180:
            report.issues.append(
                RetroIssue("stale_verified", rec, f"age {rec.age_days} дн. — перепроверить")
            )
    return report
