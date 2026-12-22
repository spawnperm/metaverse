#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Тесты repo-hygiene. Фейковые токены собираются в рантайме, чтобы в репо
не попадало литералов, похожих на настоящие секреты (push protection)."""
import unittest
import hygiene


class TestSecrets(unittest.TestCase):
    def test_ghp_detected_and_masked(self):
        fake = "ghp_" + "A" * 36
        found = hygiene.scan_text("token = " + fake)
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0]["rule"], "GH_PAT_CLASSIC")
        self.assertNotIn(fake, found[0]["sample"])

    def test_allow_marker(self):
        fake = "ghp_" + "B" * 36
        self.assertEqual(hygiene.scan_text(fake + "  # hygiene: allow"), [])

    def test_env_reference_clean(self):
        self.assertEqual(hygiene.scan_text('key = os.environ["ROUTERAI_API_KEY"]'), [])

    def test_private_key(self):
        header = "-----BEGIN " + "RSA PRIVATE KEY-----"
        self.assertEqual(hygiene.scan_text(header)[0]["rule"], "PRIVATE_KEY")

    def test_aws(self):
        fake = "AKIA" + "B" * 16
        self.assertEqual(hygiene.scan_text(fake)[0]["rule"], "AWS_ACCESS_KEY")


if __name__ == "__main__":
    unittest.main()
