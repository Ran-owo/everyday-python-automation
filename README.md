# Everyday Python Automation

Small, dependency-free Python utilities for the boring file and spreadsheet
chores that show up in everyday development work. Each tool is a single
readable script, does one job, and defaults to safe behaviour (dry runs,
no overwriting) so it can be pointed at real folders without surprises.

## Tools

### `tools/csv_cleaner.py`

Clean a messy CSV export: trim whitespace, drop fully empty rows, and
optionally drop duplicate rows while keeping the first occurrence.

```bash
python tools/csv_cleaner.py examples/messy.csv cleaned.csv --dedupe
```

### `tools/batch_rename.py`

Rename files in a folder by adding a prefix and a zero-padded sequence
number. Prints the planned renames first; nothing changes unless you
pass `--apply`.

```bash
python tools/batch_rename.py ./photos --prefix trip --start 1          # dry run
python tools/batch_rename.py ./photos --prefix trip --start 1 --apply  # for real
```

### `tools/duplicate_finder.py`

Find files with identical contents (SHA-256) under a directory and
report them grouped together. Read-only: it never deletes anything.

```bash
python tools/duplicate_finder.py ./downloads
```

## Design notes

- **Standard library only.** No `pip install` step; Python 3.10+ is enough.
- **Safe by default.** Renaming is a dry run unless `--apply` is given,
  the duplicate finder never deletes, and the CSV cleaner refuses to
  overwrite its input file.
- **Tested.** Behaviour is covered by `unittest` tests in `tests/`.

## Running the tests

```bash
python -m unittest discover -s tests -v
```

## License

MIT — see [LICENSE](LICENSE).
