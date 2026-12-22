#!/usr/bin/env python3
"""Merge wiki: copy new entries without overwriting locally modified ones."""

import filecmp
import os
import shutil
import sys


def merge(src, dst, dry=False):
    added = updated = skipped = 0
    for root, dirs, files in os.walk(src):
        dirs[:] = [d for d in dirs if not d.startswith(".")]
        rel = os.path.relpath(root, src)
        dr = os.path.join(dst, rel)
        os.makedirs(dr, exist_ok=True)
        for fn in files:
            if ".index" in root:
                continue
            sf, df = os.path.join(root, fn), os.path.join(dr, fn)
            if not os.path.exists(df):
                if not dry:
                    shutil.copy2(sf, df)
                added += 1
            elif not filecmp.cmp(sf, df, shallow=False) and os.path.getmtime(sf) > os.path.getmtime(
                df
            ):
                if not dry:
                    shutil.copy2(sf, df)
                updated += 1
            else:
                skipped += 1
    print(f"+{added} new, ~{updated} updated, {skipped} skipped")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: migrate_wiki.py <src> <dst> [--dry-run]")
        sys.exit(1)
    merge(sys.argv[1], sys.argv[2], "--dry-run" in sys.argv)
