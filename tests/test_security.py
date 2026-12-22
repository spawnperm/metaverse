"""Тесты сканера секретов: все правила + маскировка + tree scan."""

from wiki_core.security.scanner import SECRET_RULES, SecretScanner, scan_tree


def _hit_for(line: str):
    scanner = SecretScanner()
    hits = []

    class FakePath:
        def read_text(self, **kw):
            return line

        def __truediv__(self, _):
            return self

    # Прямая проверка правил на строке
    for name, pattern, severity in SECRET_RULES:
        if pattern.search(line):
            hits.append((name, severity))
    return hits


def test_detects_github_token():
    hits = _hit_for("token ghp_" + "a" * 36)
    assert any(name == "github-token" for name, _ in hits)


def test_detects_openai_style_key():
    hits = _hit_for('apiKey: "sk-' + "x" * 30 + '"')
    assert any(name == "openai-style-key" for name, _ in hits)


def test_detects_aws_key():
    hits = _hit_for("AKIA" + "B" * 16)
    assert any(name == "aws-access-key" for name, _ in hits)


def test_detects_private_key_block():
    # Конкатенация, чтобы литерал не триггерил собственный сканер этого репо
    marker = "-----BEGIN " + "RSA PRIVATE KEY-----"
    hits = _hit_for(marker)
    assert any(name == "private-key-block" for name, _ in hits)


def test_no_false_positive_on_env_reference():
    hits = _hit_for('apiKey: "$ROUTERAI_API_KEY"')
    assert hits == []
    hits2 = _hit_for("apiKeyEnv: ROUTERAI_API_KEY")
    assert hits2 == []


def test_scan_tree_finds_secret_in_file(tmp_path):
    secret_file = tmp_path / "config.json"
    secret_file.write_text('{"key": "sk-' + "z" * 30 + '"}', encoding="utf-8")
    clean_file = tmp_path / "readme.md"
    clean_file.write_text("# Clean docs\nno secrets here", encoding="utf-8")
    result = scan_tree(tmp_path)
    assert not result.clean
    assert result.critical_count >= 1
    assert any(h.file.endswith("config.json") for h in result.hits)
    assert result.files_scanned == 2


def test_scan_tree_skips_git_dir(tmp_path):
    gitdir = tmp_path / ".git" / "hooks"
    gitdir.mkdir(parents=True)
    (gitdir / "pre-commit").write_text("#!/bin\nexport X=ghp_" + "q" * 36, encoding="utf-8")
    result = scan_tree(tmp_path)
    assert result.clean  # .git пропускается


def test_mask_redacts_secret():
    from wiki_core.security.scanner import _mask

    secret = "ghp_" + "a" * 36
    masked = _mask(f"token is {secret} end")
    # Маскировка скрывает сам секрет, оставляя только первые 6 символов
    assert secret not in masked
    assert "***REDACTED***" in masked
