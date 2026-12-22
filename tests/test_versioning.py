"""Тесты модуля версионирования."""
import pytest

from wiki_core.versioning import (
    Version,
    check_api_stability,
    get_version,
    is_compatible,
    parse_version,
)


def test_parse_valid_semver():
    v = parse_version("1.2.3")
    assert v.major == 1 and v.minor == 2 and v.patch == 3 and v.prerelease is None
    
    v2 = parse_version("0.5.0-dev")
    assert v2.prerelease == "dev"
    assert not v2.is_stable


def test_parse_invalid_raises():
    with pytest.raises(ValueError):
        parse_version("not-a-version")
    with pytest.raises(ValueError):
        parse_version("1.2")  # missing patch
    with pytest.raises(ValueError):
        parse_version("")


def test_get_version_matches_package():
    import wiki_core
    v = get_version()
    assert str(v) == wiki_core.__version__


def test_comparison_operators():
    v1 = Version(1, 0, 0)
    v2 = Version(1, 1, 0)
    v3 = Version(2, 0, 0)
    
    assert v1 < v2
    assert v2 < v3
    assert v1 <= v1  # noqa: PLR0124 — testing reflexivity of <= operator
    assert v3 > v1
    assert v1 >= Version(0, 9, 9)


def test_is_compatible_same_major():
    assert is_compatible(Version(1, 0, 0), Version(1, 5, 0)) is True
    assert is_compatible(Version(1, 5, 0), Version(1, 0, 0)) is False  # downgrade не совместим
    assert is_compatible(Version(1, 0, 0), Version(2, 0, 0)) is False  # major mismatch


def test_prerelease_incompatible_with_stable():
    stable = Version(1, 0, 0)
    prerelease = Version(1, 0, 0, "rc1")
    assert is_compatible(stable, prerelease) is False
    assert is_compatible(prerelease, stable) is False
    # Прerelease совместим только с точно таким же
    assert is_compatible(prerelease, Version(1, 0, 0, "rc1")) is True


def test_check_api_stability_safe_upgrade():
    report = check_api_stability("1.0.0", "1.1.0")
    assert report.compatible is True
    assert report.is_safe_upgrade is True
    assert len(report.breaking) == 0


def test_check_api_stability_breaking_major():
    report = check_api_stability("1.0.0", "2.0.0")
    assert report.compatible is False
    assert any("Major" in b for b in report.breaking)
    assert report.render().find("BREAKING") != -1


def test_stability_report_render_format():
    report = check_api_stability("0.5.0", "0.6.0")
    text = report.render()
    assert "0.5.0" in text and "0.6.0" in text
    assert "SAFE" in text or "COMPATIBLE" in text
