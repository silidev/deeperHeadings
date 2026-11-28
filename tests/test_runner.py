"""Integration tests for deeper_headings.runner and deeper_headings.cli."""

import os
from pathlib import Path
import tempfile
import unittest

from deeper_headings.cli import main
from deeper_headings.runner import run_directory
from tests.test_helpers import assertEquals


class TestRunnerAndCLI(unittest.TestCase):
    """Integration tests covering directory traversal, dry-run, and CLI."""

    def test_recursive_hidden_dirs_case_insensitive_and_mtime(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with_h1 = root / ".obsidian" / "notes" / "WithH1.MD"
            no_h1 = root / "sub" / "NoH1.md"
            non_md = root / "ignore.txt"

            with_h1.parent.mkdir(parents=True)
            no_h1.parent.mkdir(parents=True)
            with_h1.write_text("# Top\n###### Deep\n", encoding="utf-8")
            no_h1.write_text("## Only H2\n", encoding="utf-8")
            non_md.write_text("# Not markdown\n", encoding="utf-8")

            os.utime(no_h1, (1_700_000_000, 1_700_000_000))
            before_mtime = no_h1.stat().st_mtime_ns

            summary = run_directory(root, dry_run=False)
            assertEquals(summary.scanned_files, 2)
            assertEquals(summary.modified_files, 1)
            assertEquals(summary.unchanged_files, 1)
            assertEquals(summary.headings_shifted, 2)
            assertEquals(summary.h6_to_h7_count, 1)
            assertEquals(summary.h6_to_h7_files, [with_h1])
            assertEquals(with_h1.read_text(encoding="utf-8"), "## Top\n####### Deep\n")
            assertEquals(no_h1.stat().st_mtime_ns, before_mtime)
            assertEquals(non_md.read_text(encoding="utf-8"), "# Not markdown\n")

    def test_dry_run_makes_no_disk_writes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            note = root / "note.md"
            note.write_text("# H1\n## H2\n", encoding="utf-8")

            exit_code = main([str(root), "--dry-run", "--verbose"])
            assertEquals(exit_code, 0)
            assertEquals(note.read_text(encoding="utf-8"), "# H1\n## H2\n")

    def test_invalid_utf8_returns_exit_code_1_and_continues(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bad = root / "a_bad.md"
            good = root / "b_good.md"
            bad.write_bytes(b"\x80\x81# Bad\n")
            good.write_text("# Good\n", encoding="utf-8")

            exit_code = main([str(root)])
            assertEquals(exit_code, 1)
            assertEquals(good.read_text(encoding="utf-8"), "## Good\n")

    def test_missing_directory_returns_exit_code_1(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "does_not_exist"
            exit_code = main([str(missing)])
            assertEquals(exit_code, 1)
