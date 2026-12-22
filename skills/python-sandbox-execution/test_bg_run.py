#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Тесты bg_run: фоновый запуск, ожидание маркера, tail (без сети)."""
import os
import sys
import tempfile
import unittest
import bg_run as bg


class TestBgRun(unittest.TestCase):
    def test_start_wait_tail(self):
        with tempfile.TemporaryDirectory() as d:
            log = os.path.join(d, "x.log")
            pid = bg.start([sys.executable, "-c", "print('MARKER-OK')"], log)
            self.assertIsInstance(pid, int)
            self.assertTrue(bg.wait_for(log, "MARKER-OK", timeout=8))
            self.assertIn("MARKER-OK", bg.tail(log))

    def test_wait_timeout(self):
        with tempfile.TemporaryDirectory() as d:
            log = os.path.join(d, "x.log")
            with open(log, "w") as f:
                f.write("nothing")
            self.assertFalse(bg.wait_for(log, "ABSENT", timeout=0.5, interval=0.1))

    def test_alive_self(self):
        self.assertTrue(bg.alive(os.getpid()))


if __name__ == "__main__":
    unittest.main()
