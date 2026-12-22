#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Тесты skill-creator: шаблон, kebab-case, запрет перезаписи."""
import tempfile
import unittest
import new_skill as ns


class TestCreator(unittest.TestCase):
    def test_create_with_tests(self):
        with tempfile.TemporaryDirectory() as d:
            files = ns.create_skill("demo-skill", root=d, with_tests=True)
            self.assertEqual(len(files), 2)
            text = open(files[0], encoding="utf-8").read()
            self.assertTrue(text.startswith("---"))
            self.assertIn("name: demo-skill", text)
            self.assertIn("## Жёсткие правила", text)

    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            ns.create_skill("demo-skill", root=d)
            with self.assertRaises(FileExistsError):
                ns.create_skill("demo-skill", root=d)

    def test_bad_names(self):
        with tempfile.TemporaryDirectory() as d:
            for bad in ("Demo Skill", "demo_skill", "-demo", "demo-"):
                with self.assertRaises(ValueError):
                    ns.create_skill(bad, root=d)


if __name__ == "__main__":
    unittest.main()
