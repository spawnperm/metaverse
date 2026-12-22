"""Управление версиями wiki-core: semver parsing, comparison, compatibility checks.

Публичный контракт:
- get_version() → str ("0.5.0")
- parse_version(s) → Version tuple (major, minor, patch, prerelease)
- is_compatible(other) → bool (совместимы ли две версии по semver rules)
- check_api_stability(old_ver, new_ver) → StabilityReport
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from . import __version__

_SEMVER_RE = re.compile(r"^(\d+)\.(\d+)\.(\d+)(?:-([a-zA-Z0-9.]+))?$")


@dataclass(frozen=True)
class Version:
    """Semver-версия с поддержку prerelease суффиксов."""

    major: int
    minor: int
    patch: int
    prerelease: str | None = None

    @property
    def is_stable(self) -> bool:
        return self.prerelease is None

    def __str__(self) -> str:
        base = f"{self.major}.{self.minor}.{self.patch}"
        return f"{base}-{self.prerelease}" if self.prerelease else base

    def __lt__(self, other: Version) -> bool:
        return (self.major, self.minor, self.patch, self.prerelease or "") < (
            other.major,
            other.minor,
            other.patch,
            other.prerelease or "",
        )

    def __le__(self, other: Version) -> bool:
        return self == other or self < other

    def __gt__(self, other: Version) -> bool:
        return not self.__le__(other)

    def __ge__(self, other: Version) -> bool:
        return not self.__lt__(other)


def parse_version(s: str) -> Version:
    """Парсит semver строку в Version object. Бросает ValueError при невалидном формате."""
    m = _SEMVER_RE.match(s.strip())
    if not m:
        raise ValueError(f"невалидный semver: '{s}' (ожидается MAJOR.MINOR.PATCH[-prerelease])")
    return Version(int(m.group(1)), int(m.group(2)), int(m.group(3)), m.group(4))


def get_version() -> Version:
    """Возвращает текущую версию пакета как Version object."""
    return parse_version(__version__)


def is_compatible(v1: Version, v2: Version) -> bool:
    """Совместимость по правилам semver: одинаковый major + v2 >= v1 (minor/patch могут расти).

    Prerelease версии считаются НЕсовместимыми со стабильными (даже при том же major.minor.patch).
    """
    if v1.major != v2.major:
        return False
    # Прerelease vs stable = incompatible
    if v1.is_stable != v2.is_stable:
        return False
    # Стабильные: compatible если v2 >= v1 (backward compatible within same major)
    # Прerelease: compatible только если exact match
    if v1.is_stable:
        return v2 >= v1
    return str(v1) == str(v2)


@dataclass
class StabilityReport:
    """Результат проверки стабильности API между двумя версиями."""

    old: Version
    new: Version
    breaking: list[str]  # список potential breaking changes
    compatible: bool

    @property
    def is_safe_upgrade(self) -> bool:
        return self.compatible and not self.breaking

    def render(self) -> str:
        status = (
            "SAFE" if self.is_safe_upgrade else ("COMPATIBLE" if self.compatible else "BREAKING")
        )
        lines = [f"=== API Stability: {self.old} → {self.new} [{status}] ==="]
        if self.breaking:
            lines.append("Potential breaking changes:")
            for b in self.breaking:
                lines.append(f"  - {b}")
        else:
            lines.append("No detected breaking changes.")
        return "\n".join(lines)


def check_api_stability(old_str: str, new_str: str) -> StabilityReport:
    """Анализирует потенциальные breaking changes между версиями.

    Эвристики (на основе CHANGELOG + кода):
    - Major bump всегда potentially breaking;
    - Удаление/переименование публичных функций/классов (поgrep contract tests);
    - Изменение default parameters;
    - Новый обязательный аргумент.

    Для MVP: базовая проверка major/minor + placeholder для глубокого анализа.
    """
    old = parse_version(old_str)
    new = parse_version(new_str)

    breaking: list[str] = []

    if old.major != new.major:
        breaking.append(
            f"Major version bump ({old.major}→{new.major}): возможны несовместимые изменения контракта"
        )

    # Placeholder: здесь можно добавить AST-diff публичных сигнатур
    # Пока фиксируем только semantic level

    compatible = is_compatible(old, new) and not breaking

    return StabilityReport(old=old, new=new, breaking=breaking, compatible=compatible)
