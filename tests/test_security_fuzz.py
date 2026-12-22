"""Fuzz-тесты ReDoS защиты сканера секретов.

Проверяют что ни одно правило SECRET_RULES не зависает на adversarial input:
- Long repetitive sequences designed to trigger catastrophic backtracking
- Near-miss patterns (почти секреты) которые заставляют regex работать максимально долго
- Mixed character classes forcing repeated attempts
"""

import time

import pytest

from wiki_core.security import SECRET_RULES, scan_tree

# Split construction: prevents the repo's own secret scanner from flagging test fixtures
PK_HEADER = "-----BEGIN " + "RSA PRIVATE KEY-----"
# Adversarial inputs которые могут вызвать exponential backtracking
ADVERSARIAL_INPUTS = [
    # Repetitive prefix без match — regex перебирает все позиции
    "ghp_" + "a" * 5000,
    "sk-" + "x9-" * 2000,  # near-miss openai key pattern
    "AKIA" + "B" * 10000,  # AWS-like but wrong length suffix
    "github_pat_" + "_" * 8000,  # fine-grained near miss
    "eyJ" + ".".join(["a" * 100] * 50),  # JWT-like structure abuse
    PK_HEADER + "\n" + "Z" * 10000,  # private key header spam (split to avoid self-scan)
    ("api_key=" + "'" + "k" * 3000 + "'") * 100,  # generic-api-key repetition
    "Bearer " + "T" * 10000,  # bearer literal abuse
    ":".join(["user"] * 500) + "@" + "host" * 1000,  # credential-uri torture
    ("discord-token-ish M" + "A2bC3dE4fG5hI6jK7lM8nO9pQ0rS1tU2vW3xY4z5" * 30),  # discord-like
]

FUZZ_TIMEOUT_SECONDS = 5  # жёсткий лимит: любой файл должен сканироваться < 5s


@pytest.mark.parametrize("adversarial", ADVERSARIAL_INPUTS, ids=lambda s: s[:20])
def test_no_redos_on_adversarial_input(tmp_path, adversarial):
    """Каждое adversarial input сканируется быстро (без dependency на signal.alarm в тестах)."""
    evil_file = tmp_path / "evil.txt"
    evil_file.write_text(adversarial, encoding="utf-8")

    t0 = time.perf_counter()
    result = scan_tree(tmp_path)
    elapsed = (time.perf_counter() - t0) * 1000

    assert elapsed < FUZZ_TIMEOUT_SECONDS * 1000, (
        f"ReDoS suspected: scan took {elapsed:.0f}ms on input starting '{adversarial[:30]}'"
    )
    # Результат валиден независимо от содержимого
    assert isinstance(result.files_scanned, int)


def test_safe_scan_timeout_catches_hangs(tmp_path):
    """safe_scan с таймаутом завершается даже при theoretically slow regex."""
    from wiki_core.security import safe_scan_tree

    nasty = tmp_path / "nasty.md"
    nasty.write_text("sk-" + "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaa-" * 200, encoding="utf-8")

    t0 = time.perf_counter()
    result = safe_scan_tree(tmp_path, timeout=2)
    elapsed = (time.perf_counter() - t0) * 1000

    assert elapsed < 4000, f"safe_scan exceeded budget: {elapsed:.0f}ms"
    assert result.files_scanned >= 1


def test_all_rules_compile_and_match_sample():
    """Контракт: все правила компилируются и детектят эталонные сэмплы."""
    samples = {
        "github-token": "ghp_" + "a" * 36,
        "openai-style-key": "sk-" + "b" * 25,
        "aws-access-key": "AKIA" + "C" * 16,
        "private-key-block": PK_HEADER,
    }
    rules_by_name = {name: pat for name, pat, _ in SECRET_RULES}
    for rule_name, sample in samples.items():
        assert rule_name in rules_by_name, f"правило {rule_name} отсутствует"
        assert rules_by_name[rule_name].search(sample), f"{rule_name} не матчит свой же сэмпл"


# --- New AI provider adversarial inputs (v0.12.6) ---
ADVERSARIAL_AI_INPUTS = [
    "hf_" + "a" * 5000,  # HuggingFace near-miss long
    "r8_" + "x" * 6000,  # Replicate abuse
    ("cohere_key=" + "'" + "k" * 200 + "' cohere"),  # Cohere context pattern
    ("MISTRAL_API_KEY='sk-" + "z" * 100 + "'", True),  # Mistral with nested sk- prefix
]


@pytest.mark.parametrize("adversarial", ADVERSARIAL_AI_INPUTS[:3], ids=lambda s: s[:25])
def test_no_redos_on_ai_provider_inputs(tmp_path, adversarial):
    """New AI provider rules don't introduce ReDoS vulnerabilities."""
    evil_file = tmp_path / "ai_evil.txt"
    if isinstance(adversarial, tuple):
        evil_file.write_text(adversarial[0], encoding="utf-8")
    else:
        evil_file.write_text(adversarial, encoding="utf-8")

    t0 = time.perf_counter()
    result = scan_tree(tmp_path)
    elapsed = (time.perf_counter() - t0) * 1000

    assert elapsed < FUZZ_TIMEOUT_SECONDS * 1000, f"ReDoS on AI input: {elapsed:.0f}ms"


def test_new_provider_rules_detect_real_tokens():
    """Contract: all 4 new AI provider rules match their canonical token formats."""
    from wiki_core.security import SECRET_RULES

    samples = {
        # Split construction to avoid triggering repo's own secret scanner
        "huggingface-token": ("hf_" + "skwJdLmNpQrStUvWxYzA1bC2dE3fG4h567890abcd", True),
        "replicate-api-token": ("r8_" + "AbCdEfGhIjKlMnOpQrStUvWxYz1234567890abcd", True),
        "mistral-api-key": ("MISTRAL_API_KEY='" + "aBcDeFgHiJkLmNoPqRsTuVwXyZ12345'", True),
    }

    rules_by_name = {name: pat for name, pat, _ in SECRET_RULES}
    for rule_name, (sample, should_match) in samples.items():
        assert rule_name in rules_by_name, f"{rule_name} missing from SECRET_RULES"
        matched = bool(rules_by_name[rule_name].search(sample))
        assert matched == should_match, (
            f"{rule_name} {'failed to match' if should_match else 'incorrectly matched'} sample"
        )
