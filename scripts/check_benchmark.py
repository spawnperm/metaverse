#!/usr/bin/env python3
"""Check BM25 benchmark results against regression threshold."""

import json
import sys

with open("bench.json") as f:
    data = json.load(f)
benchmarks = data.get("benchmarks", [])
if not benchmarks:
    print("No benchmark results")
    sys.exit(1)

threshold_ms = 10
failed = False
for b in benchmarks:
    name = b.get("name", "")
    stats = b.get("stats", {})
    mean_ns = stats.get("mean", 0)
    mean_ms = mean_ns / 1_000_000
    status = "✅" if mean_ms < threshold_ms else "❌"
    print(f"{status} {name}: {mean_ms:.3f} ms (threshold {threshold_ms}ms)")
    if mean_ms >= threshold_ms:
        failed = True

sys.exit(1 if failed else 0)
