"""Tests for the three command-line tools."""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

from batch_rename import plan_renames
from csv_cleaner import clean_rows
from duplicate_finder import find_duplicates


class CleanRowsTest(unittest.TestCase):
    def test_trims_whitespace_and_drops_empty_rows(self):
        rows = [[" name ", " age"], ["", ""], ["Ada", " 36 "], []]
        self.assertEqual(clean_rows(rows), [["name", "age"], ["Ada", "36"]])

    def test_dedupe_keeps_first_occurrence(self):
        rows = [["a", "1"], ["b", "2"], [" a ", "1"]]
        self.assertEqual(clean_rows(rows, dedupe=True), [["a", "1"], ["b", "2"]])

    def test_without_dedupe_duplicates_stay(self):
        rows = [["a"], ["a"]]
        self.assertEqual(clean_rows(rows), [["a"], ["a"]])


class PlanRenamesTest(unittest.TestCase):
    def test_numbers_files_in_sorted_order(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "b.jpg").write_bytes(b"b")
            (folder / "a.jpg").write_bytes(b"a")
            plan = plan_renames(folder, prefix="trip", start=1)
            names = [(src.name, dst.name) for src, dst in plan]
            self.assertEqual(
                names, [("a.jpg", "trip_001.jpg"), ("b.jpg", "trip_002.jpg")]
            )

    def test_ignores_subdirectories(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "sub").mkdir()
            (folder / "one.txt").write_text("x")
            plan = plan_renames(folder, prefix="doc")
            self.assertEqual(len(plan), 1)


class FindDuplicatesTest(unittest.TestCase):
    def test_groups_identical_files_recursively(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.txt").write_text("same")
            nested = root / "nested"
            nested.mkdir()
            (nested / "copy.txt").write_text("same")
            (root / "different.txt").write_text("other")

            duplicates = find_duplicates(root)
            self.assertEqual(len(duplicates), 1)
            paths = next(iter(duplicates.values()))
            self.assertEqual({p.name for p in paths}, {"a.txt", "copy.txt"})

    def test_no_duplicates_returns_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.txt").write_text("one")
            (root / "b.txt").write_text("two")
            self.assertEqual(find_duplicates(root), {})


if __name__ == "__main__":
    unittest.main()
