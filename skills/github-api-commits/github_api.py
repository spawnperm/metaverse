#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""github-api-commits: чтение репо и атомарные коммиты через GitHub REST API.

Для песочниц, где git-транспорт (git-remote-https) зависает, а api.github.com
доступен (проверено 2026-12-22, см. wiki/solutions/006-git-transport-api.md).
Только стандартная библиотека (PEP 668-friendly).

Токен: ТОЛЬКО из переменной окружения GITHUB_TOKEN (или GH_TOKEN).
Токен не печатается и не попадает в URL (заголовок Authorization).
Перед коммитом файлы проверяются встроенным сканером секретов.

Примеры:
  export GITHUB_TOKEN=...   # из файла ключей с правами 600
  python3 github_api.py whoami
  python3 github_api.py tree owner/repo --branch main
  python3 github_api.py read owner/repo README.md
  python3 github_api.py commit owner/repo --branch main -m "feat: ..." \\
      --file docs/new.md=/tmp/new.md --file README.md=/tmp/README.md
"""
import argparse
import base64
import json
import os
import re
import sys
import urllib.error
import urllib.request

API = "https://api.github.com"
SECRET_RX = [re.compile(p) for p in (
    r"\bghp_[A-Za-z0-9]{36}\b",
    r"\bgithub_pat_[A-Za-z0-9_]{60,}\b",
    r"\bgh[oaus]_[A-Za-z0-9]{36}\b",
    r"\bsk-[A-Za-z0-9_-]{20,}\b",
    r"\bAKIA[0-9A-Z]{16}\b",
    r"-----BEGIN (?:RSA |EC |DSA |OPENSSH )?PRIVATE KEY-----",
)]


class GitHubError(RuntimeError):
    pass


def get_token():
    tok = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not tok:
        raise GitHubError("нет токена: экспортируйте GITHUB_TOKEN (ключи через env, wiki/solutions/005)")
    return tok.strip()


def api(method, path, token=None, payload=None, raw=False, timeout=30):
    url = path if path.startswith("http") else API + path
    req = urllib.request.Request(url, method=method)
    req.add_header("User-Agent", "metaverse-github-api-commits")
    req.add_header("Accept", "application/vnd.github.raw" if raw else "application/vnd.github+json")
    if token:
        req.add_header("Authorization", "Bearer " + token)
    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, data=data, timeout=timeout) as r:
            body = r.read()
            return body.decode("utf-8", "replace") if raw else json.loads(body.decode() or "{}")
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")[:400]
        raise GitHubError("%s %s -> HTTP %s: %s" % (method, url, e.code, detail))
    except urllib.error.URLError as e:
        raise GitHubError("%s %s -> %s" % (method, url, e.reason))


def scan_or_raise(files):
    for path, content in files.items():
        text = content.decode("utf-8", "replace") if isinstance(content, bytes) else content
        for i, line in enumerate(text.splitlines(), 1):
            if "hygiene: allow" in line:
                continue
            for rx in SECRET_RX:
                m = rx.search(line)
                if m:
                    raise GitHubError("секрет в %s:%d (%s…): коммит заблокирован" % (path, i, m.group(0)[:6]))


def blob_payload(content):
    data = content.encode("utf-8") if isinstance(content, str) else content
    return {"content": base64.b64encode(data).decode("ascii"), "encoding": "base64"}


def head_sha(repo, branch, token):
    return api("GET", "/repos/%s/git/ref/heads/%s" % (repo, branch), token)["object"]["sha"]


def commit_files(repo, branch, files, message, token=None, author=None, dry_run=False):
    """Атомарный коммит набора файлов: blobs -> tree(base_tree) -> commit -> update ref."""
    scan_or_raise(files)
    if dry_run:
        return {"dry_run": True, "repo": repo, "branch": branch,
                "files": sorted(files), "message": message}
    token = token or get_token()
    parent = head_sha(repo, branch, token)
    base_tree = api("GET", "/repos/%s/git/commits/%s" % (repo, parent), token)["tree"]["sha"]
    entries = []
    for path, content in sorted(files.items()):
        blob = api("POST", "/repos/%s/git/blobs" % repo, token, blob_payload(content))
        entries.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    tree = api("POST", "/repos/%s/git/trees" % repo, token, {"base_tree": base_tree, "tree": entries})
    payload = {"message": message, "tree": tree["sha"], "parents": [parent]}
    if author:
        payload["author"] = author
        payload["committer"] = author
    commit = api("POST", "/repos/%s/git/commits" % repo, token, payload)
    api("PATCH", "/repos/%s/git/refs/heads/%s" % (repo, branch), token,
        {"sha": commit["sha"], "force": False})
    return {"sha": commit["sha"], "url": commit.get("html_url"), "files": sorted(files)}


def main(argv=None):
    ap = argparse.ArgumentParser(description="GitHub REST: tree/read/commit без git-транспорта")
    sub = ap.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("tree", help="список файлов репо")
    t.add_argument("repo"); t.add_argument("--branch", default="HEAD")
    r = sub.add_parser("read", help="прочитать файл (raw)")
    r.add_argument("repo"); r.add_argument("path"); r.add_argument("--branch", default="HEAD")
    c = sub.add_parser("commit", help="атомарный коммит набора файлов")
    c.add_argument("repo"); c.add_argument("--branch", default="main")
    c.add_argument("-m", "--message", required=True)
    c.add_argument("--file", action="append", required=True, metavar="REPO_PATH=LOCAL_PATH")
    c.add_argument("--author-name"); c.add_argument("--author-email")
    c.add_argument("--dry-run", action="store_true")
    sub.add_parser("whoami", help="логин владельца токена")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "whoami":
            print(api("GET", "/user", get_token()).get("login"))
        elif a.cmd == "tree":
            tr = api("GET", "/repos/%s/git/trees/%s?recursive=1" % (a.repo, a.branch), get_token())
            for x in tr.get("tree", []):
                if x["type"] == "blob":
                    print(x["path"])
        elif a.cmd == "read":
            print(api("GET", "/repos/%s/contents/%s?ref=%s" % (a.repo, a.path, a.branch), get_token(), raw=True))
        elif a.cmd == "commit":
            files = {}
            for spec in a.file:
                dst, _, src = spec.partition("=")
                if not src:
                    raise GitHubError("формат --file: REPO_PATH=LOCAL_PATH")
                with open(src, "rb") as f:
                    files[dst] = f.read()
            author = None
            if a.author_name and a.author_email:
                author = {"name": a.author_name, "email": a.author_email}
            res = commit_files(a.repo, a.branch, files, a.message, author=author, dry_run=a.dry_run)
            print(json.dumps(res, ensure_ascii=False, indent=2))
    except GitHubError as e:
        print("Ошибка: %s" % e, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
