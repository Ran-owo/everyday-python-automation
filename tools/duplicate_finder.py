#!/usr/bin/env python3
"""Find files with identical contents under a directory.

Files are grouped by SHA-256 hash. The tool is read-only: it reports
duplicate groups and never deletes or moves anything.

Usage:
    python duplicate_finder.py ./downloads
"""

from __future__ import annotations

import argparse
import hashlib
import sys
from collections import defaultdict
from pathlib import Path

_CHUNK = 64 * 1024


def file_hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(_CHUNK):
            digest.update(chunk)
    return digest.hexdigest()


def find_duplicates(root: Path) -> dict[str, list[Path]]:
    """Map content hash -> paths, keeping only hashes with more than one file."""
    by_hash: dict[str, list[Path]] = defaultdict(list)
    for path in sorted(root.rglob("*")):
        if path.is_file() and not path.is_symlink():
            by_hash[file_hash(path)].append(path)
    return {digest: paths for digest, paths in by_hash.items() if len(paths) > 1}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="directory to scan recursively")
    args = parser.parse_args(argv)

    if not args.folder.is_dir():
        parser.error(f"not a directory: {args.folder}")

    duplicates = find_duplicates(args.folder)
    if not duplicates:
        print("No duplicate files found.")
        return 0

    wasted = 0
    for paths in duplicates.values():
        size = paths[0].stat().st_size
        wasted += size * (len(paths) - 1)
        print(f"\n{len(paths)} identical files ({size} bytes each):")
        for path in paths:
            print(f"  {path}")
    print(f"\n{len(duplicates)} duplicate group(s), {wasted} bytes in extra copies.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
