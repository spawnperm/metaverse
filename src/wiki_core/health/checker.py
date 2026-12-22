"""Health-check всей экосистемы metaverse.

Проверяет: установлен ли пакет, есть ли API-ключ, существует ли wiki,
построен ли индекс, доступны ли агенты, валидны ли конфиги.
Возвращает HealthReport с exit-code-ready статусом для CI/мониторинга.
"""

from __future__ import annotations

import os
import shutil
from dataclasses import dataclass, field
from pathlib import Path

from ..logging_setup import get_logger, log_operation

logger = get_logger(__name__)


@dataclass
class Check:
    name: str
    ok: bool
    detail: str = ""
    severity: str = "info"  # info | warn | critical


@dataclass
class HealthReport:
    checks: list[Check] = field(default_factory=list)

    @property
    def healthy(self) -> bool:
        return not any(c.severity == "critical" and not c.ok for c in self.checks)

    @property
    def warnings(self) -> int:
        return sum(1 for c in self.checks if c.severity == "warn" and not c.ok)

    def render(self) -> str:
        lines = ["=== HEALTH CHECK ==="]
        for c in self.checks:
            mark = "OK " if c.ok else ("!! " if c.severity == "critical" else "?  ")
            lines.append(f"[{mark}] {c.name}: {c.detail}")
        status = "HEALTHY" if self.healthy else "DEGRADED"
        lines.append(f"\nИтог: {status} ({self.warnings} предупреждений)")
        return "\n".join(lines)


def _cmd_exists(name: str) -> bool:
    return shutil.which(name) is not None


def check_wiki(wiki_root: Path) -> Check:
    if not wiki_root.is_dir():
        return Check("wiki", False, f"каталог не найден: {wiki_root}", "critical")
    n_md = len(list(wiki_root.rglob("*.md")))
    idx = wiki_root / ".index" / "bm25.json"
    if idx.exists():
        return Check("wiki", True, f"{n_md} записей, индекс построен")
    return Check("wiki", True, f"{n_md} записей, индекс НЕ построен (выполните wiki-index)", "warn")


def check_api_key() -> Check:
    key = os.environ.get("ROUTERAI_API_KEY", "")
    if key:
        masked = key[:6] + "***" if len(key) > 6 else "***"
        return Check("api-key", True, f"ROUTERAI_API_KEY задан ({masked})")
    return Check("api-key", False, "ROUTERAI_API_KEY не задан", "warn")


def check_agents() -> Check:
    found = []
    for agent in ("dsh", "pi", "opencode", "hermes"):
        if _cmd_exists(agent):
            found.append(agent)
    if len(found) >= 3:
        return Check("agents", True, f"доступны: {', '.join(found)}")
    return Check("agents", True, f"найдено только: {', '.join(found) or 'ни одного'}", "warn")


def check_package() -> Check:
    try:
        import wiki_core

        return Check("package", True, f"wiki-core v{wiki_core.__version__}")
    except ImportError:
        return Check("package", False, "wiki_core не установлен", "critical")


def check_configs(configs_dir: Path) -> Check:
    if not configs_dir.is_dir():
        return Check("configs", True, "каталог configs/ отсутствует (опционально)")
    bad = []
    for cfg in configs_dir.glob("*"):
        text = cfg.read_text(errors="ignore").lower()
        if "sk-" in text and "env" not in text:
            bad.append(cfg.name)
    if bad:
        return Check(
            "configs", False, f"потенциальные literal-ключи в: {', '.join(bad)}", "critical"
        )
    return Check("configs", True, f"{len(list(configs_dir.glob('*')))} конфигов, секретов нет")


def check_agents_catalog(catalog_path: Path | None = None) -> Check:
    """Проверяет каталог агентов: все ли активные, ссылки валидны."""
    try:
        from ..agents.catalog import parse_catalog

        path = catalog_path or (
            Path(__file__).parent.parent.parent.parent / "docs" / "agents-catalog.md"
        )
        catalog = parse_catalog(path)
        active = catalog.active_agents()
        if len(active) >= 4:
            return Check("agents-catalog", True, f"{len(active)} активных агентов в каталоге")
        return Check(
            "agents-catalog", True, f"только {len(active)} активных (ожидалось >=4)", "warn"
        )
    except Exception as e:
        return Check("agents-catalog", False, f"ошибка парсинга каталога: {e}", "warn")


def check_cli_availability() -> Check:
    """Проверяет что все CLI entry points импортируются без ошибок.

    Ловит сломанные установки/missing dependencies до того как пользователь
    столкнётся с them при первом запуске wiki-* команды.
    """
    modules = [
        "wiki_core.cli.index",
        "wiki_core.cli.search",
        "wiki_core.cli.retro",
        "wiki_core.cli.health",
        "wiki_core.cli.agents",
        "wiki_core.cli.import_sessions",
    ]
    failed = []
    for mod in modules:
        try:
            __import__(mod)
        except Exception as e:
            failed.append(f"{mod}: {e}")
    if failed:
        return Check(
            "cli-availability", False, f"сломанные модули: {'; '.join(failed)}", "critical"
        )
    return Check("cli-availability", True, f"{len(modules)} CLI модулей импортируются")


def check_all(wiki_root: Path | None = None, configs_dir: Path | None = None) -> HealthReport:
    logger.debug("начало health-check")
    report = HealthReport()
    report.checks.append(check_package())
    report.checks.append(check_api_key())
    report.checks.append(check_agents())
    report.checks.append(check_wiki(wiki_root or Path.home() / "UnslothWiki"))
    report.checks.append(check_configs(configs_dir or Path("configs")))
    report.checks.append(check_agents_catalog())
    report.checks.append(check_cli_availability())
    log_operation(
        logger,
        "health-check завершён",
        healthy=report.healthy,
        warnings=report.warnings,
        checks=len(report.checks),
    )
    return report
