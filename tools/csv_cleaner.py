#!/usr/bin/env python3
"""Clean a messy CSV file.

Trims surrounding whitespace from every cell, drops fully empty rows,
and can optionally drop duplicate rows (keeping the first occurrence).

Usage:
    python csv_cleaner.py input.csv output.csv [--dedupe]
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path


def clean_rows(rows: list[list[str]], dedupe: bool = False) -> list[list[str]]:
    """Return cleaned rows: trimmed, no empty rows, optional de-duplication."""
    cleaned: list[list[str]] = []
    seen: set[tuple[str, ...]] = set()
    for row in rows:
        trimmed = [cell.strip() for cell in row]
        if not any(trimmed):
            continue
        key = tuple(trimmed)
        if dedupe:
            if key in seen:
                continue
            seen.add(key)
        cleaned.append(trimmed)
    return cleaned


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="CSV file to read")
    parser.add_argument("output", type=Path, help="CSV file to write")
    parser.add_argument(
        "--dedupe",
        action="store_true",
        help="drop duplicate rows, keeping the first occurrence",
    )
    args = parser.parse_args(argv)

    if args.input.resolve() == args.output.resolve():
        parser.error("output must be a different file from input")

    with args.input.open(newline="", encoding="utf-8-sig") as handle:
        rows = list(csv.reader(handle))

    cleaned = clean_rows(rows, dedupe=args.dedupe)

    with args.output.open("w", newline="", encoding="utf-8") as handle:
        csv.writer(handle).writerows(cleaned)

    print(f"{args.input}: {len(rows)} rows in, {len(cleaned)} rows out -> {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
