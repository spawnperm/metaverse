#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""repo-hygiene: сканер секретов + линтер SKILL.md и wiki-записей (metaverse).

Только стандартная библиотека (PEP 668-friendly).
Exit codes: 0 — чисто, 1 — есть находки, 2 — ошибка использования.
Секреты в отчёте маскируются (первые 6 символов). Ложные срабатывания
подавляются комментарием '# hygiene: allow' на той же строке.
"""
import argparse
import os
import re
import sys

SECRET_RULES = [
    ("GH_PAT_CLASSIC", re.compile(r"\bghp_[A-Za-z0-9]{36}\b")),
    ("GH_PAT_FINE",    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{60,}\b")),
    ("GH_OAUTH",       re.compile(r"\bgh[oaus]_[A-Za-z0-9]{36}\b")),
    ("OPENAI_KEY",     re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b")),
    ("AWS_ACCESS_KEY", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("SLACK_TOKEN",    re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b")),
    ("PRIVATE_KEY",    re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH )?PRIVATE KEY-----")),
]
ALLOW_MARKER = "hygiene: allow"
SKIP_DIRS = {".git", ".index", "__pycache__", "node_modules", ".venv", "venv"}
MAX_BYTES = 1000000


def mask(secret):
    return secret[:6] + "…(" + str(len(secret)) + " симв.)"


def scan_text(text, path="<text>"):
    findings = []
    for n, line in enumerate(text.splitlines(), 1):
        if ALLOW_MARKER in line:
            continue
        for rule, rx in SECRET_RULES:
            for m in rx.finditer(line):
                findings.append({"path": path, "line": n, "rule": rule,
                                 "sample": mask(m.group(0))})
    return findings


def scan_file(path):
    try:
        with open(path, "rb") as f:
            data = f.read(MAX_BYTES + 1)
    except OSError as e:
        return [{"path": path, "line": 0, "rule": "IO_ERROR", "sample": str(e)}]
    if b"\x00" in data or len(data) > MAX_BYTES:
        return []
    return scan_text(data.decode("utf-8", "replace"), path)


def scan_tree(root):
    out = []
    for r, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in sorted(files):
            out.extend(scan_file(os.path.join(r, name)))
    return out


def lint_skill(path):
    problems = []
    with open(path, encoding="utf-8") as f:
        text = f.read()
    folder = os.path.basename(os.path.dirname(os.path.abspath(path)))
    if not text.startswith("---"):
        return [path + ": нет YAML frontmatter (name/description)"]
    end = text.find("\n---", 3)
    fm = text[3:end] if end != -1 else text[3:]
    name = re.search(r"^name:\s*(.+)$", fm, re.M)
    if not name:
        problems.append(path + ": во frontmatter нет поля name")
    elif name.group(1).strip().strip("\'\"") != folder:
        problems.append(path + ": name не совпадает с именем папки (" + folder + ")")
    if not re.search(r"^description:\s*\S", fm, re.M):
        problems.append(path + ": во frontmatter нет непустого description")
    return problems


def lint_solution(path):
    problems = []
    with open(path, encoding="utf-8") as f:
        text = f.read()
    base = os.path.basename(path)
    if not re.match(r"^(?:\d{3}-|DRAFT-)", base):
        problems.append(base + ": имя не по шаблону NNN-тема.md / DRAFT-*.md")
    if not re.search(r"^Дата:\s*\d{4}-\d{2}-\d{2}", text, re.M):
        problems.append(base + ": нет строки 'Дата: YYYY-MM-DD'")
    if not re.search(r"Статус:\s*(?:проверено|гипотеза|опровергнуто|✅|⚠|❌)", text):
        problems.append(base + ": нет статуса проверено/гипотеза/опровергнуто")
    if ("Источник" not in text) and ("Практика" not in text):
        problems.append(base + ": нет раздела Источник/Практика")
    return problems


def main(argv=None):
    ap = argparse.ArgumentParser(description="repo-hygiene: секреты + линт навыков/wiki")
    ap.add_argument("mode", choices=["secrets", "skills", "wiki", "all"])
    ap.add_argument("path", nargs="?", default=".")
    args = ap.parse_args(argv)
    root = os.path.abspath(args.path)
    findings, problems = [], []
    if args.mode in ("secrets", "all"):
        target = scan_file(root) if os.path.isfile(root) else scan_tree(root)
        findings.extend(target)
    if args.mode in ("skills", "all"):
        sdir = os.path.join(root, "skills") if os.path.isdir(root) else root
        for r, dirs, files in os.walk(sdir):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
            if "SKILL.md" in files:
                problems.extend(lint_skill(os.path.join(r, "SKILL.md")))
    if args.mode in ("wiki", "all"):
        sol = os.path.join(root, "wiki", "solutions")
        if os.path.isdir(sol):
            for name in sorted(os.listdir(sol)):
                if name.endswith(".md"):
                    problems.extend(lint_solution(os.path.join(sol, name)))
    for f in findings:
        print("SECRET %(rule)s %(path)s:%(line)s %(sample)s" % f)
    for p in problems:
        print("LINT " + p)
    print("Итого: секретов=%d, замечаний линта=%d" % (len(findings), len(problems)))
    return 1 if (findings or problems) else 0


if __name__ == "__main__":
    sys.exit(main())
