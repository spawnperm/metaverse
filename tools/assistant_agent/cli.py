"""CLI: интерактивный REPL или разовый headless-запрос (--once)."""
from __future__ import annotations

import argparse

from .agent import Agent
from .memory import MemoryStore
from .tools import build_default_registry


def build_agent(args: argparse.Namespace) -> Agent:
    memory = MemoryStore(args.memory)
    registry = build_default_registry(memory, enable_python_exec=not args.no_exec)
    brain = None
    if args.llm:
        from .llm import OpenAICompatBrain
        brain = OpenAICompatBrain(model=args.model, base_url=args.base_url)
    return Agent(registry=registry, memory=memory, brain=brain)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="assistant_agent",
        description="Референсный агент экосистемы metaverse (stdlib-only).")
    parser.add_argument("--memory", metavar="PATH", help="JSON-файл долговременной памяти")
    parser.add_argument("--once", metavar="MSG", help="один запрос и выход (headless)")
    parser.add_argument("--no-exec", action="store_true", help="отключить инструмент python_exec")
    parser.add_argument("--llm", action="store_true",
                        help="LLM-мозг через OpenAI-compatible API (ключ из env)")
    parser.add_argument("--model", help="идентификатор модели (или ROUTERAI_MODEL)")
    parser.add_argument("--base-url", help="base URL API (или ROUTERAI_BASE_URL)")
    args = parser.parse_args(argv)
    agent = build_agent(args)
    if args.once is not None:
        print(agent.run(args.once))
        return 0
    print(f"{agent.name}: /help — команды, /quit — выход.")
    while True:
        try:
            line = input("> ")
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if line.strip() in ("/quit", "/exit"):
            break
        print(agent.run(line))
    return 0
