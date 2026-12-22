"""Каталог агентов: структурированный доступ к docs/agents-catalog.md.

Парсит markdown таблицу агентов из каталога metaverse repo,
предоставляет query API для поиска агентов по имени/focus/status.
Используется skills'ами и health-check для uniform agent management.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from functools import lru_cache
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
        lines = [
            "| Агент | Repo | Версия | Провайдер | Статус |",
            "|-------|------|--------|-----------|--------|",
        ]
        for a in self.agents:
            status_mark = "✅" if a.is_active else "❌"
            lines.append(
                f"| {a.name} | [{a.repo_name}]({a.repo_url}) | {a.version} | {a.provider} | {status_mark} {a.status} |"
            )
        return "\n".join(lines)


@lru_cache(maxsize=8)
def _parse_catalog_cached(path_str: str, mtime: float) -> AgentCatalog:
    """Внутренний кэшируемый парсер (key = path + mtime для инвалидации при изменении)."""
    return _do_parse_catalog(Path(path_str))


def parse_catalog(catalog_path: Path) -> AgentCatalog:
    """Парсит docs/agents-catalog.md с LRU-кэшированием (инвалидация по mtime)."""
    try:
        mtime = catalog_path.stat().st_mtime
    except OSError:
        mtime = 0.0
    return _parse_catalog_cached(str(catalog_path), mtime)


def _do_parse_catalog(catalog_path: Path) -> AgentCatalog:
    """Парсит docs/agents-catalog.md из метависа репозитория.

    Ожидаемый формат строки таблицы:
    | **Name** | [repo](url) | X.Y.Z | Provider | ✅ Статус | Описание |
    """
    if not catalog_path.exists():
        raise FileNotFoundError(f"каталог не найден: {catalog_path}")

    text = catalog_path.read_text(encoding="utf-8", errors="replace")
    catalog = AgentCatalog(source_path=str(catalog_path))

    # Ищем секцию сводной таблицы
    table_match = re.search(r"## Сводная таблица\s*\n(.*?)(?=\n##|\Z)", text, re.DOTALL)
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

        catalog.agents.append(
            AgentInfo(
                name=name_cell,
                repo_url=repo_url,
                version=cells[2],
                provider=cells[3],
                status=status_clean,
                purpose=cells[5] if len(cells) > 5 else "",
                focus=cells[5][:50] if len(cells) > 5 else "",
            )
        )

    return catalog


def get_agent(name: str, catalog_path: Path | None = None) -> AgentInfo | None:
    """Convenience: найти одного агента по имени."""
    path = catalog_path or (
        Path(__file__).parent.parent.parent.parent / "docs" / "agents-catalog.md"
    )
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


def check_repo_availability(repo_url: str, timeout: int = 5) -> tuple[bool, str]:
    """Online-проверка доступности репозитория через GitHub API (opt-in).

    Возвращает (available: bool, message: str).
    Не бросает исключений — сетевые ошибки превращаются в (False, reason).
    Использовать ОСОЗОЖНО: только явным запросом пользователя или в CI с rate-limit awareness.
    """
    import urllib.error
    import urllib.request

    # Извлекаем owner/repo из URL
    parts = repo_url.replace("https://github.com/", "").rstrip("/").split("/")
    if len(parts) != 2:
        return False, f"невалидный формат URL: {repo_url}"

    owner, repo = parts
    api_url = f"https://api.github.com/repos/{owner}/{repo}"

    req = urllib.request.Request(
        api_url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "wiki-core-agents-catalog/0.8",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status == 200:
                return True, f"{owner}/{repo} доступен (HTTP 200)"
            return False, f"HTTP {resp.status}"
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return False, f"{owner}/{repo} не найден (404) — проверьте название репо"
        if e.code == 403:
            return False, "rate limit exceeded (403) — подождите или используйте токен"
        return False, f"HTTP error {e.code}: {e.reason}"
    except urllib.error.URLError as e:
        return False, f"сетевая ошибка: {e.reason}"
    except Exception as e:
        return False, f"непредвиденная ошибка: {e}"


def check_all_repos(catalog: AgentCatalog, timeout: int = 5) -> dict[str, tuple[bool, str]]:
    """Проверяет все repo_url каталога. Возвращает {agent_name: (available, message)}."""
    results = {}
    for agent in catalog.agents:
        results[agent.name] = check_repo_availability(agent.repo_url, timeout)
    return results


def find_relevant_solutions(
    agent_name: str, query: str, wiki_root: Path | None = None, top: int = 3
) -> list[tuple[str, float]]:
    """Интеграция agents↔wiki: находит релевантные решения БЗ для агента.

    Возвращает список (file::header, score) из BM25-индекса wiki.
    Если индекс не построен — возвращает пустой список (graceful degradation).
    """
    root = wiki_root or (Path.home() / "UnslothWiki")
    index_path = root / ".index" / "bm25.json"
    if not index_path.exists():
        return []
    try:
        from ..index.builder import search as wiki_search

        # Обогащем запрос именем агента для boost релевантности
        enhanced_query = f"{agent_name} {query}"
        raw_results = wiki_search(enhanced_query, top=top, index_path=index_path)
        # Конвертируем Chunk tuples → (file::header, score) согласно контракту
        return [(f"{chunk.file}::{chunk.header}", score) for chunk, score in raw_results]
    except Exception:
        return []
