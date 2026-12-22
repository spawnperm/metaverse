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

__version__ = "0.11.1"

# Публичный API — всё остальное считается внутренним
__all__ = [
    "SECRET_RULES",
    # Agents
    "AgentCatalog",
    "AgentInfo",
    "AgentUnavailableError",
    # Index
    "BM25Index",
    "Check",
    "Chunk",
    "ConfigValidationError",
    "Finding",
    # Health
    "HealthReport",
    "IndexError_",
    # Metrics
    "MetricsRegistry",
    "PluginInfo",
    "PluginRegistry",
    "RecordParseError",
    "RetroIssue",
    # Retro
    "RetroReport",
    "ScanResult",
    "SecretFoundError",
    "SecretHit",
    "SecretScanner",
    # Models
    "SolutionRecord",
    "StabilityReport",
    "Status",
    # Versioning
    "Version",
    "WikiConfig",
    # Exceptions
    "WikiCoreError",
    "analyze_solutions",
    "build_index",
    "check_all",
    "check_api_stability",
    "check_repo_availability",
    "chunk_markdown",
    "emit_hook",
    "find_relevant_solutions",
    "get_agent",
    "get_config",
    "get_metrics",
    "get_plugin_registry",
    "get_version",
    "is_compatible",
    "load_config",
    "parse_catalog",
    "parse_record",
    "parse_version",
    "reset_metrics",
    "safe_scan_tree",
    # Security
    "scan_tree",
    "search",
    "validate_catalog_links",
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
from .config import WikiConfig, get_config, load_config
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
from .plugins import PluginInfo, PluginRegistry, emit_hook, get_plugin_registry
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
