"""Каталог агентов: структурированный доступ к docs/agents-catalog.md.

Парсит markdown таблицу агентов из каталога metaverse repo,
предоставляет query API для поиска агентов по имени/focus/status.
Используется skills'ами и health-check для uniform agent management.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class AgentInfo:
    """Одна запись агента из каталога."""
    name: str
    repo_url: str
    version: str
    provider: str
    status: str  # "Активен" | "Не активен" | ...
    purpose: str
    focus: str = ""  # краткое описание focus из comparison table

    @property
    def is_active(self) -> bool:
        return "активен" in self.status.lower() and "не" not in self.status.lower()

    @property
    def repo_name(self) -> str:
        """Извлекает имя репо из URL (spawnperm/agent-xxx → agent-xxx)."""
        parts = self.repo_url.rstrip("/").split("/")
        return parts[-1] if parts else self.name


@dataclass
class AgentCatalog:
    """Коллекция агентов с query методами."""
    agents: list[AgentInfo] = field(default_factory=list)
    source_path: str = ""

    def by_name(self, name: str) -> AgentInfo | None:
        """Найти агента по точному или частичному совпадению имени."""
        name_lower = name.lower()
        for agent in self.agents:
            if agent.name.lower() == name_lower:
                return agent
        # Fuzzy match
        for agent in self.agents:
            if name_lower in agent.name.lower():
                return agent
        return None

    def active_agents(self) -> list[AgentInfo]:
        """Все активные агенты."""
        return [a for a in self.agents if a.is_active]

    def by_provider(self, provider: str) -> list[AgentInfo]:
        """Агенты с указанным провайдером."""
        return [a for a in self.agents if provider.lower() in a.provider.lower()]

    def summary_table(self) -> str:
        """Markdown-таблица сводки (для вывода пользователю)."""
        lines = ["| Агент | Repo | Версия | Провайдер | Статус |",
                 "|-------|------|--------|-----------|--------|"]
        for a in self.agents:
            status_mark = "✅" if a.is_active else "❌"
            lines.append(f"| {a.name} | [{a.repo_name}]({a.repo_url}) | {a.version} | {a.provider} | {status_mark} {a.status} |")
        return "\n".join(lines)


def parse_catalog(catalog_path: Path) -> AgentCatalog:
    """Парсит docs/agents-catalog.md из метависа репозитория.

    Ожидаемый формат строки таблицы:
    | **Name** | [repo](url) | X.Y.Z | Provider | ✅ Статус | Описание |
    """
    if not catalog_path.exists():
        raise FileNotFoundError(f"каталог не найден: {catalog_path}")

    text = catalog_path.read_text(encoding="utf-8", errors="replace")
    catalog = AgentCatalog(source_path=str(catalog_path))

    # Ищем секцию сводной таблицы
    table_match = re.search(r"## Сводная таблица\s*\n(.*?)(?=\n##|\Z)", text, re.S)
    if not table_match:
        return catalog  # пустой каталог если секции нет

    table_text = table_match.group(1)

    # Парсим строки таблицы (пропускаем header и separator)
    for line in table_text.split("\n"):
        line = line.strip()
        if not line.startswith("|") or "---" in line:
            continue

        cells = [c.strip() for c in line.split("|")[1:-1]]  # убираем пустые края
        if len(cells) < 6:
            continue
        # Пропускаем header строку (первая ячейка == "Агент")
        if cells[0].strip("* ").lower() == "агент":
            continue

        # Извлекаем имя (может быть **bold**)
        name_cell = cells[0].strip("* ")
        # Извлекаем repo URL из markdown link
        url_match = re.search(r"\((https://github\.com/[^)]+)\)", cells[1])
        repo_url = url_match.group(1) if url_match else cells[1]
        # Статус может иметь emoji префикс
        status_clean = re.sub(r"[✅❌⚠️]\s*", "", cells[4]).strip()

        catalog.agents.append(AgentInfo(
            name=name_cell,
            repo_url=repo_url,
            version=cells[2],
            provider=cells[3],
            status=status_clean,
            purpose=cells[5] if len(cells) > 5 else "",
            focus=cells[5][:50] if len(cells) > 5 else "",
        ))

    return catalog


def get_agent(name: str, catalog_path: Path | None = None) -> AgentInfo | None:
    """ Convenience: найти одного агента по имени. """
    path = catalog_path or (Path(__file__).parent.parent.parent.parent / "docs" / "agents-catalog.md")
    try:
        catalog = parse_catalog(path)
        return catalog.by_name(name)
    except (FileNotFoundError, Exception):
        return None


def validate_catalog_links(catalog: AgentCatalog) -> list[str]:
    """Валидирует структуру всех repo_url в каталоге.

    Проверяет (offline, без сетевых запросов):
    - URL имеет формат https://github.com/OWNER/REPO
    - OWNER == spawnperm (ожидаемый owner экосистемы)
    - REPO начинается с agent- (конвенция именовання)
    - Дубликаты URL отсутствуют

    Возвращает список проблем (пустой = всё валидно).
    Для online-проверки доступности используй GitHub API отдельно.
    """
    problems: list[str] = []
    seen_urls: set[str] = set()

    for agent in catalog.agents:
        url = agent.repo_url

        # Формат URL
        if not url.startswith("https://github.com/"):
            problems.append(f"{agent.name}: URL не GitHub HTTPS: {url}")
            continue

        parts = url.replace("https://github.com/", "").rstrip("/").split("/")
        if len(parts) != 2:
            problems.append(f"{agent.name}: ожидался OWNER/REPO, получено: {url}")
            continue

        owner, repo = parts
        if owner != "spawnperm":
            problems.append(f"{agent.name}: неожиданный owner '{owner}' (ожидался spawnperm)")
        if not repo.startswith("agent-"):
            problems.append(f"{agent.name}: repo должен начинаться с agent-: {repo}")

        # Дубликаты
        if url in seen_urls:
            problems.append(f"{agent.name}: дублирующийся URL {url}")
        seen_urls.add(url)

    return problems
