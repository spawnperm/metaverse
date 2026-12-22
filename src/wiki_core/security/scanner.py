"""Сканер секретов: поиск literal ключей/токенов в файлах перед коммитом."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

SECRET_RULES: list[tuple[str, re.Pattern, str]] = [
    # --- GitHub ---
    ("github-token", re.compile(r"ghp_[A-Za-z0-9]{36}"), "critical"),
    ("github-fine-grained", re.compile(r"github_pat_[A-Za-z0-9_]{82}"), "critical"),
    ("github-installation", re.compile(r"ghs_[A-Za-z0-9]{36}"), "critical"),
    # --- AI провайдеры ---
    ("openai-style-key", re.compile(r"sk-[A-Za-z0-9_-]{20,}"), "critical"),
    ("anthropic-key", re.compile(r"sk-ant-[A-Za-z0-9_-]{20,}"), "critical"),
    # --- Облака ---
    ("aws-access-key", re.compile(r"AKIA[0-9A-Z]{16}"), "critical"),
    ("gcp-api-key", re.compile(r"AIza[0-9A-Za-z_-]{35}"), "high"),
    # --- Платежи ---
    ("stripe-secret", re.compile(r"[rs]k_live_[0-9a-zA-Z]{24,}"), "critical"),
    # --- Мессенджеры ---
    ("slack-token", re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}"), "high"),
    (
        "discord-token",
        re.compile(r"[MN][A-Za-z_d]{23,}\.[A-Za-z0-9_-]{6}\.[A-Za-z0-9_-]{27,}"),
        "high",
    ),
    # --- AI/ML providers (v0.12.6 addition after audit found gaps) ---
    ("huggingface-token", re.compile(r"hf_[A-Za-z0-9]{34,}"), "critical"),
    ("replicate-api-token", re.compile(r"r8_[A-Za-z0-9]{40,}"), "critical"),
    ("cohere-api-key", re.compile(r"[A-Za-z0-9]{40}(?=[\s'\"]*cohere)", re.IGNORECASE), "high"),
    (
        "mistral-api-key",
        re.compile(
            r"(?:MISTRAL_API_KEY|mistral[_-]?api[_-]?key)\s*[:=]\s*[\"'][A-Za-z0-9_\-]{20,}[\"']",
            re.IGNORECASE,
        ),
        "high",
    ),
    # --- Ключи и токены ---
    (
        "private-key-block",
        re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"),
        "critical",
    ),
    (
        "jwt-token",
        re.compile(r"eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}"),
        "medium",
    ),
    (
        "generic-api-key",
        re.compile(r"(?:api[_-]?key|apikey)\s*[:=]\s*[\"'][A-Za-z0-9_\-]{20,}[\"']", re.IGNORECASE),
        "high",
    ),
    ("bearer-literal", re.compile(r"[\"']Bearer\s+[A-Za-z0-9._\-]{20,}[\"']"), "medium"),
    # --- URI с creds ---
    (
        "credential-uri",
        re.compile(r"[a-z]+://[^/:\s]+:[^/@\s]+@[a-z0-9.-]+", re.IGNORECASE),
        "high",
    ),
]

SKIP_DIRS = {".git", "node_modules", "__pycache__", ".index", ".venv", "venv"}
SCAN_EXTENSIONS = {".py", ".md", ".json", ".yml", ".yaml", ".sh", ".toml", ".txt", ".cfg", ".ini"}


@dataclass
class SecretHit:
    rule: str
    severity: str
    file: str
    line_no: int
    preview: str


@dataclass
class ScanResult:
    hits: list[SecretHit] = field(default_factory=list)
    files_scanned: int = 0

    @property
    def clean(self) -> bool:
        return not self.hits

    @property
    def critical_count(self) -> int:
        return sum(1 for h in self.hits if h.severity == "critical")

    def report(self) -> str:
        if self.clean:
            return f"OK: secrets not found ({self.files_scanned} files scanned)"
        lines = [f"FAIL: {len(self.hits)} potential secrets ({self.critical_count} critical):"]
        for h in self.hits:
            lines.append(f"  [{h.severity}] {h.rule} at {h.file}:{h.line_no} -> {h.preview}")
        return "\n".join(lines)


def _mask(text: str) -> str:
    m = re.search(r"[A-Za-z0-9_\-]{20,}", text)
    if m:
        secret = m.group(0)
        return text.replace(secret, secret[:6] + "***REDACTED***")
    return text[:60]


class SecretScanner:
    def __init__(self, extra_rules=None, skip_dirs=None):
        self.rules = list(SECRET_RULES) + list(extra_rules or [])
        self.skip_dirs = skip_dirs or SKIP_DIRS

    def scan_file(self, path: Path) -> list[SecretHit]:
        hits: list[SecretHit] = []
        try:
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            return hits
        # Fast pre-filter: skip lines without any secret-like prefix chars
        # Secrets always contain at least one of these substrings
        _PREFIX_HINTS = (
            "sk-",
            "ghp_",
            "ghs_",
            "akia",
            "aiza",
            "xox",
            "eyj",
            "-----begin",
            "://",
            "api_key",
            "apikey",
            "token",
            "rk_live",
            "sk_live",
            "discord",
            "hf_",
            "r8_",
            "cohere",
            "mistral",
        )
        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            if len(stripped) < 8:
                continue  # too short to be a secret
            low = stripped.lower()
            if not any(hint in low for hint in _PREFIX_HINTS):
                continue  # no secret-like pattern → skip all regex checks for this line
            for rule_name, pattern, severity in self.rules:
                if pattern.search(line):
                    hits.append(
                        SecretHit(
                            rule=rule_name,
                            severity=severity,
                            file=str(path),
                            line_no=i,
                            preview=_mask(stripped),
                        )
                    )
                    break  # early-exit: one hit per line is sufficient for detection
        return hits

    def scan_tree(self, root: Path) -> ScanResult:
        result = ScanResult()
        for path in sorted(root.rglob("*")):
            if not path.is_file() or path.suffix not in SCAN_EXTENSIONS:
                continue
            if any(part in self.skip_dirs for part in path.parts):
                continue
            result.files_scanned += 1
            result.hits.extend(self.scan_file(path))
        return result


def scan_tree(root: Path, **kwargs) -> ScanResult:
    return SecretScanner(**kwargs).scan_tree(root)
