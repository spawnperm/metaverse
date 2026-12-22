#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Тесты github-api-commits без сети: payload, dry-run, блокировка секретов."""
import base64
import unittest
import github_api as g


class TestApi(unittest.TestCase):
    def test_blob_payload_roundtrip(self):
        p = g.blob_payload("привет")
        self.assertEqual(p["encoding"], "base64")
        self.assertEqual(base64.b64decode(p["content"]).decode("utf-8"), "привет")

    def test_secret_blocks_commit(self):
        fake = "ghp_" + "C" * 36
        with self.assertRaises(g.GitHubError):
            g.commit_files("o/r", "main", {"a.txt": fake}, "m", dry_run=True)

    def test_dry_run_ok(self):
        res = g.commit_files("o/r", "main", {"a.txt": "ok"}, "m", dry_run=True)
        self.assertTrue(res["dry_run"])
        self.assertEqual(res["files"], ["a.txt"])

    def test_allow_marker(self):
        fake = "ghp_" + "D" * 36
        res = g.commit_files("o/r", "main", {"a.txt": fake + "  # hygiene: allow"}, "m", dry_run=True)
        self.assertTrue(res["dry_run"])


if __name__ == "__main__":
    unittest.main()
