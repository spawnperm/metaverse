#!/usr/bin/env python3
"""Benchmark сканера секретов: сравнение scan_tree vs safe_scan_tree."""
import time
from pathlib import Path

from wiki_core.security import scan_tree, safe_scan_tree

def bench(func, root, **kwargs):
    times = []
    for _ in range(5):
        t0 = time.perf_counter()
        func(root, **kwargs)
        times.append((time.perf_counter() - t0) * 1000)
    avg = sum(times) / len(times)
    return f"{avg:.2f} ms (avg of 5)"

if __name__ == "__main__":
    repo_root = Path(__file__).parent.parent
    print("=== Scanner Benchmark ===")
    print(f"scan_tree (наивный):              {bench(scan_tree, repo_root)}")
    print(f"safe_scan_tree (timeout+allowlist): {bench(safe_scan_tree, repo_root, timeout=2)}")
    
    r1 = scan_tree(repo_root)
    r2 = safe_scan_tree(repo_root, timeout=2)
    print(f"\nCritical count: scan={r1.critical_count}, safe={r2.critical_count}")
    print(f"Files scanned: scan={r1.files_scanned}, safe={r2.files_scanned}")
