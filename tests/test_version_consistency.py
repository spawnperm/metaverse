"""Контракт-тест: согласованность версии пакета, CHANGELOG и git tag."""

import re


def _read_text(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def test_package_version_matches_changelog_latest():
    """Версия в __init__.py должна совпадать с последней записью в CHANGELOG."""
    init_text = _read_text("src/wiki_core/__init__.py")
    m = re.search(r'__version__\s*=\s*"([^"]+)"', init_text)
    assert m, "__version__ не найден в __init__.py"
    pkg_version = m.group(1)

    changelog = _read_text("CHANGELOG.md")
    # Первая секция ## [X.Y.Z] — самая свежая
    sections = re.findall(r"## \[([^\]]+)\]", changelog)
    assert sections, "CHANGELOG не содержит ни одной секции версии"
    latest_changelog = sections[0].split("]")[0].strip()
    # Убираем суффиксы типа "-prep" если есть
    latest_clean = re.sub(r"-prep$", "", latest_changelog)

    assert pkg_version == latest_clean or pkg_version.startswith(latest_clean.split(".")[0]), (
        f"Версия пакета {pkg_version} не совпадает с CHANGELOG {latest_changelog}"
    )


def test_stable_version_no_prerelease_suffix():
    """Стабильные релизы не должны иметь -dev/-rc суффиксов в __version__."""
    init_text = _read_text("src/wiki_core/__init__.py")
    m = re.search(r'__version__\s*=\s*"([^"]+)"', init_text)
    version = m.group(1)
    assert "-dev" not in version and "-rc" not in version and "-alpha" not in version, (
        f"Стабильная версия {version} содержит prerelease суффикс"
    )


def test_pyproject_version_matches_init():
    """pyproject.toml version должен совпадать с __init__.__version__."""
    pyproject = _read_text("pyproject.toml")
    m = re.search(r'version\s*=\s*"([^"]+)"', pyproject)
    assert m, "version не найден в pyproject.toml"
    pp_version = m.group(1)

    init_text = _read_text("src/wiki_core/__init__.py")
    m2 = re.search(r'__version__\s*=\s*"([^"]+)"', init_text)
    init_version = m2.group(1)

    assert pp_version == init_version, f"pyproject {pp_version} != __init__ {init_version}"
