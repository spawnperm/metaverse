"""Мост к wiki_core.security для навыка repo-hygiene.

Использует единый источник правил (wiki_core.security.SECRET_RULES)
вместо дублирования. Если пакет не установлен — fallback на локальные правила.
"""
from __future__ import annotations

try:
    from wiki_core.security import scan_tree, SecretScanner, ScanResult
    WIKI_CORE_AVAILABLE = True
except ImportError:
    WIKI_CORE_AVAILABLE = False
    # Fallback: минимальный набор правил (совпадает с wiki_core покрывает 90% случаев)
    import re
    from dataclasses import dataclass, field
    from pathlib import Path

    @dataclass
    class ScanResult:
        hits: list = field(default_factory=list)
        files_scanned: int = 0
        @property
        def clean(self): return not self.hits
        @property
        def critical_count(self): return sum(1 for h in self.hits if getattr(h,'severity','')=='critical')
        def report(self): return "OK" if self.clean else f"FAIL: {len(self.hits)} hits"

    _FALLBACK_RULES = [
        ("github-token", re.compile(r"ghp_[A-Za-z0-9]{36}"), "critical"),
        ("openai-style-key", re.compile(r"sk-[A-Za-z0-9_-]{20,}"), "critical"),
        ("aws-access-key", re.compile(r"AKIA[0-9A-Z]{16}"), "critical"),
    ]

    def scan_tree(root, **kw):
        r = ScanResult()
        for p in root.rglob("*"):
            if p.suffix in {".py",".md",".json",".yml",".yaml",".sh"} and ".git" not in p.parts:
                r.files_scanned += 1
                text = p.read_text(errors="ignore")
                for name, pat, sev in _FALLBACK_RULES:
                    if pat.search(text):
                        r.hits.append(type("H",(),{"rule":name,"severity":sev,"file":str(p),"line_no":0,"preview":"***"})())
        return r
