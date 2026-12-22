"""Модуль каталога агентов: парсинг docs/agents-catalog.md, query API."""
from .catalog import AgentCatalog, AgentInfo, parse_catalog, get_agent

__all__ = ["AgentCatalog", "AgentInfo", "parse_catalog", "get_agent"]
