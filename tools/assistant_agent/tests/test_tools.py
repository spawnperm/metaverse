import unittest

from assistant_agent.memory import MemoryStore
from assistant_agent.tools import ToolError, build_default_registry, calculator, make_python_exec


class CalculatorTests(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(calculator("2*(3+4)"), "14")
        self.assertEqual(calculator("2**10"), "1024")
        self.assertEqual(calculator("-7 // 2"), "-4")

    def test_rejects_code(self):
        with self.assertRaises(ToolError):
            calculator("__import__('os').system('id')")

    def test_division_by_zero(self):
        with self.assertRaises(ToolError):
            calculator("1/0")

    def test_pow_guard(self):
        with self.assertRaises(ToolError):
            calculator("9**99999")


class RegistryTests(unittest.TestCase):
    def setUp(self):
        self.reg = build_default_registry(MemoryStore())

    def test_missing_required(self):
        with self.assertRaises(ToolError):
            self.reg.call("calculator")

    def test_unknown_tool(self):
        with self.assertRaises(ToolError):
            self.reg.call("nope")

    def test_unknown_param(self):
        with self.assertRaises(ToolError):
            self.reg.call("calculator", expression="1+1", extra="x")

    def test_specs(self):
        names = {s["name"] for s in self.reg.specs()}
        self.assertTrue({"calculator", "python_exec", "web_search",
                         "memory_remember", "memory_recall", "memory_forget"} <= names)


class PythonExecTests(unittest.TestCase):
    def test_runs_code(self):
        out = make_python_exec(timeout=10)("print('hello')")
        self.assertIn("[exit=0]", out)
        self.assertIn("hello", out)

    def test_timeout(self):
        out = make_python_exec(timeout=0.5)("import time; time.sleep(5)")
        self.assertIn("timeout", out)


if __name__ == "__main__":
    unittest.main()
