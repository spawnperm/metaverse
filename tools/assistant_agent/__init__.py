"""Референсный агент экосистемы metaverse: инструменты, память, правила (stdlib-only)."""
from .agent import Agent, RuleBasedBrain, Turn
from .memory import MemoryItem, MemoryStore
from .tools import (
    OfflineSearchProvider,
    Tool,
    ToolError,
    ToolRegistry,
    build_default_registry,
    calculator,
)

__version__ = "0.1.0"
__all__ = [
    "Agent", "RuleBasedBrain", "Turn",
    "MemoryItem", "MemoryStore",
    "OfflineSearchProvider", "Tool", "ToolError", "ToolRegistry",
    "build_default_registry", "calculator", "__version__",
]
