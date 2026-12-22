"""wiki-core: ядро эволюционной базы знаний для агентных экосистем.

Публичный API (стабильный контракт v0.9.x):
- models: доменные модели (SolutionRecord, Chunk, Finding, Status)
- exceptions: иерархия доменных ошибок
- index: BM25-поиск (BM25Index, build_index, search)
- agents: каталог агентов (AgentCatalog, parse_catalog, validate_catalog_links)
- security: сканер секретов (scan_tree, safe_scan_tree, SECRET_RULES)
- health: health-check экосистемы (check_all, HealthReport)
- retro: ретроспектива качества записей (analyze_solutions)
- metrics: счётчики операций (get_metrics, MetricsRegistry)
- versioning: semver utilities (parse_version, is_compatible)
- logging_setup: конфигурация логирования

CLI entry points: wiki-index, wiki-search, wiki-import, wiki-retro,
wiki-health, wiki-agents.
"""
__version__ = "0.10.1"

# Публичный API — всё остальное считается внутренним
__all__ = [
    # Models
    "SolutionRecord", "Chunk", "Finding", "Status",
    # Exceptions
    "WikiCoreError", "IndexError_", "RecordParseError",
    "ConfigValidationError", "SecretFoundError", "AgentUnavailableError",
    # Index
    "BM25Index", "build_index", "search", "chunk_markdown",
    # Agents
    "AgentCatalog", "AgentInfo", "parse_catalog", "get_agent",
    "validate_catalog_links", "check_repo_availability", "find_relevant_solutions",
    # Security
    "scan_tree", "safe_scan_tree", "SecretScanner", "ScanResult",
    "SECRET_RULES", "SecretHit",
    # Health
    "HealthReport", "Check", "check_all",
    # Retro
    "RetroReport", "RetroIssue", "analyze_solutions", "parse_record",
    # Metrics
    "MetricsRegistry", "get_metrics", "reset_metrics",
    # Versioning
    "Version", "parse_version", "get_version", "is_compatible",
    "check_api_stability", "StabilityReport",
]

from .agents import (
    AgentCatalog,
    AgentInfo,
    check_repo_availability,
    find_relevant_solutions,
    get_agent,
    parse_catalog,
    validate_catalog_links,
)
from .exceptions import (
    AgentUnavailableError,
    ConfigValidationError,
    IndexError_,
    RecordParseError,
    SecretFoundError,
    WikiCoreError,
)
from .health import Check, HealthReport, check_all
from .index import BM25Index, build_index, chunk_markdown, search
from .metrics import MetricsRegistry, get_metrics, reset_metrics
from .models import Chunk, Finding, SolutionRecord, Status
from .retro import RetroIssue, RetroReport, analyze_solutions, parse_record
from .security import SECRET_RULES, ScanResult, SecretHit, SecretScanner, safe_scan_tree, scan_tree
from .versioning import (
    StabilityReport,
    Version,
    check_api_stability,
    get_version,
    is_compatible,
    parse_version,
)

__doc_summary__ = "Evolutionary knowledge base core for agent ecosystems"
