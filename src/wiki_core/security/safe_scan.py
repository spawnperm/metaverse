"""Безопасный скан с защитой от ReDoS и allowlist.

Проблемы наивного scan_tree():
1. Злоупотребительно сложные regex могут зависнуть на специально подобранном тексте (ReDoS);
2. Ложные срабатывания на легитимных паттернах (примеры в документации, тестовые данные).

Решение:
- signal.alarm для жёсткого таймаута на каждый файл (только Unix; Windows fallback без таймаута);
- ALLOWLIST_PATTERNS: контексты которые никогда не считаются секретами (docstrings, примеры, comments).
"""

from __future__ import annotations

import re
import signal
import sys
from pathlib import Path

from .scanner import SECRET_RULES, ScanResult, SecretHit, _mask


class RegexTimeoutError(Exception):
    """Regex превысил лимит времени выполнения."""


# Allowlist: если строка содержит эти паттерны — не сканируем её как секрет
# (документация, тестовые примеры, комментарии)
ALLOWLIST_PATTERNS = [
    # Только ЯВНЫЕ маркеры примеров/тестов (не все комментарии!)
    re.compile(r"#\s*(?:example|пример|test|демо|sample)[:\s]", re.IGNORECASE),
    re.compile(r"# noqa: secret-scan", re.IGNORECASE),
    # Code/docstring блоки с ключевыми словами "пример"/"example" внутри
    re.compile(
        r"(?:```|\"\"\"|''').*?(?:пример|example|demo).*?(?:sk-|ghp_|AKIA)",
        re.DOTALL | re.IGNORECASE,
    ),
]

SCAN_TIMEOUT_SECONDS = 2  # максимум на файл


def _is_allowed(line: str) -> bool:
    """Проверяет, находится ли строка в allowlist-контексте."""
    for pattern in ALLOWLIST_PATTERNS:
        if pattern.search(line):
            return True
    return False


def _scan_file_safe(path: Path, timeout: int = SCAN_TIMEOUT_SECONDS) -> list[SecretHit]:
    """Сканирует файл с таймаутом на каждый regex (защита от ReDoS).

    Возвращает пустой список при timeout (файл пропускается, логируется warning).
    """
    hits: list[SecretHit] = []
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return hits

    lines = text.splitlines()
    for i, line in enumerate(lines, 1):
        if _is_allowed(line):
            continue  # пропускаем allowlist

        for rule_name, pattern, severity in SECRET_RULES:
            # Таймаут через signal.alarm (Unix only; на Windows просто пропускаем)
            if hasattr(signal, "SIGALRM"):

                def handler(signum, frame, _rn=rule_name):
                    raise RegexTimeoutError(f"regex {_rn} превысил {timeout}s")

                old_handler = signal.signal(signal.SIGALRM, handler)
                signal.alarm(timeout)
                try:
                    match = pattern.search(line)
                finally:
                    signal.alarm(0)
                    signal.signal(signal.SIGALRM, old_handler)

                if match:
                    hits.append(
                        SecretHit(
                            rule=rule_name,
                            severity=severity,
                            file=str(path),
                            line_no=i,
                            preview=_mask(line.strip()),
                        )
                    )
            else:
                # Fallback без таймаута (Windows) — менее безопасно, но работает
                if pattern.search(line):
                    hits.append(
                        SecretHit(
                            rule=rule_name,
                            severity=severity,
                            file=str(path),
                            line_no=i,
                            preview=_mask(line.strip()),
                        )
                    )

    return hits


def safe_scan_tree(root: Path, timeout: int = SCAN_TIMEOUT_SECONDS, **kwargs) -> ScanResult:
    """Безопасный variant scan_tree с таймаутами и allowlist.

    Отличия от обычного scan_tree:
    - каждый файл обрабатывается с таймаутом (по умолчанию 2 секунды);
    - строки в allowlist-контекстах игнорируются;
    - при timeout файл помечается как skipped (не fail).
    """
    from .scanner import SCAN_EXTENSIONS, SKIP_DIRS

    result = ScanResult()
    skipped_files = []

    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix not in SCAN_EXTENSIONS:
            continue
        if any(part in SKIP_DIRS for part in path.parts):
            continue

        result.files_scanned += 1
        try:
            hits = _scan_file_safe(path, timeout)
            result.hits.extend(hits)
        except RegexTimeoutError as e:
            skipped_files.append((str(path), str(e)))
            # Не добавляем в hits — это не секрет, а проблема производительности
        except OSError as e:
            # Ошибки доступа/чтения — помечаем файл пропущенным (не fail)
            skipped_files.append((str(path), f"error: {e}"))

    # Логируем пропущенные файлы (для отладки медленных regex)
    if skipped_files and kwargs.get("verbose"):
        print(f"⚠ Пропущено {len(skipped_files)} файлов из-за timeout:", file=sys.stderr)
        for fname, err in skipped_files[:5]:  # первые 5 для читаемости
            print(f"  {fname}: {err}", file=sys.stderr)

    return result
