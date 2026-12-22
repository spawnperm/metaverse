import unittest

from assistant_agent import Agent, MemoryStore, build_default_registry
from assistant_agent.llm import OpenAICompatBrain
from assistant_agent.tools import ToolError


def make_agent() -> Agent:
    mem = MemoryStore()
    return Agent(registry=build_default_registry(mem), memory=mem)


class AgentTests(unittest.TestCase):
    def test_calc_command(self):
        self.assertEqual(make_agent().run("/calc 2*(3+4)"), "14")

    def test_natural_language_calc(self):
        self.assertEqual(make_agent().run("посчитай 2+2"), "4")

    def test_help(self):
        self.assertIn("/tools", make_agent().run("/help"))

    def test_remember_recall(self):
        a = make_agent()
        a.run("/remember Kubernetes на Talos Linux")
        self.assertIn("Talos", a.run("/recall talos"))

    def test_history(self):
        a = make_agent()
        a.run("/calc 1+1")
        self.assertEqual([t.role for t in a.history], ["user", "assistant"])

    def test_fallback_mentions_help(self):
        self.assertIn("/help", make_agent().run("привет, кто ты?"))

    def test_llm_requires_key(self):
        brain = OpenAICompatBrain()
        brain.api_key = None  # даже если ключ есть в окружении
        with self.assertRaises(ToolError):
            brain.respond("тест", build_default_registry(MemoryStore()))


if __name__ == "__main__":
    unittest.main()
