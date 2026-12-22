import os
import tempfile
import unittest

from assistant_agent.memory import MemoryStore


class MemoryTests(unittest.TestCase):
    def test_add_and_search(self):
        m = MemoryStore()
        m.add("Talos Linux — immutable ОС для Kubernetes", tags=["k8s", "talos"])
        m.add("RouterAI — OpenAI-compatible роутер", tags=["llm"])
        hits = m.search("talos")
        self.assertEqual(len(hits), 1)
        self.assertIn("Talos", hits[0].text)
        self.assertEqual(len(m.search("")), 2)

    def test_empty_text(self):
        with self.assertRaises(ValueError):
            MemoryStore().add("   ")

    def test_delete(self):
        m = MemoryStore()
        item = m.add("временный факт")
        self.assertTrue(m.delete(item.id))
        self.assertFalse(m.delete(item.id))
        self.assertEqual(m.all(), [])

    def test_persistence(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "memory.json")
            m1 = MemoryStore(path)
            m1.add("факт для проверки персистентности", tags=["test"])
            m2 = MemoryStore(path)
            self.assertEqual(len(m2.all()), 1)
            self.assertEqual(m2.all()[0].text, "факт для проверки персистентности")


if __name__ == "__main__":
    unittest.main()
