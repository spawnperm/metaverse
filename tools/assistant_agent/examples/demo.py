"""Демо референсного агента (офлайн, без ключей).

Запуск из корня репо:  python3 tools/assistant_agent/examples/demo.py
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from assistant_agent import Agent, MemoryStore, build_default_registry  # noqa: E402


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        memory = MemoryStore(os.path.join(tmp, "memory.json"))
        agent = Agent(registry=build_default_registry(memory), memory=memory)
        for msg in ["/help",
                    "/calc 2*(3+4)",
                    "/run print('hello from python_exec')",
                    "/remember Talos Linux — immutable ОС для Kubernetes",
                    "/recall talos",
                    "/search kubernetes operator patterns"]:
            print("> " + msg)
            print(agent.run(msg))
            print("-" * 60)


if __name__ == "__main__":
    main()
