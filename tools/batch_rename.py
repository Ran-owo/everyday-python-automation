#!/usr/bin/env python3
"""Batch-rename files in a folder with a prefix and sequence number.

Dry run by default: the planned renames are printed and nothing on disk
changes unless --apply is passed. Existing files are never overwritten.

Usage:
    python batch_rename.py ./photos --prefix trip --start 1 [--apply]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


def plan_renames(
    folder: Path, prefix: str, start: int = 1, width: int = 3
) -> list[tuple[Path, Path]]:
    """Return (source, target) pairs for every file directly inside folder."""
    files = sorted(p for p in folder.iterdir() if p.is_file())
    plan: list[tuple[Path, Path]] = []
    for offset, source in enumerate(files):
        number = str(start + offset).zfill(width)
        target = folder / f"{prefix}_{number}{source.suffix}"
        if source != target:
            plan.append((source, target))
    return plan


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="folder containing the files")
    parser.add_argument("--prefix", required=True, help="prefix for the new names")
    parser.add_argument("--start", type=int, default=1, help="first sequence number")
    parser.add_argument(
        "--apply",
        action="store_true",
        help="actually rename (default is a dry run that only prints the plan)",
    )
    args = parser.parse_args(argv)

    if not args.folder.is_dir():
        parser.error(f"not a directory: {args.folder}")

    plan = plan_renames(args.folder, args.prefix, start=args.start)
    if not plan:
        print("Nothing to rename.")
        return 0

    collisions = [target for _, target in plan if target.exists()]
    if collisions:
        for target in collisions:
            print(f"refusing to overwrite existing file: {target}", file=sys.stderr)
        return 1

    for source, target in plan:
        print(f"{source.name} -> {target.name}")
        if args.apply:
            source.rename(target)

    print(f"{'Renamed' if args.apply else 'Would rename'} {len(plan)} file(s).")
    if not args.apply:
        print("Dry run only. Re-run with --apply to make the changes.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
