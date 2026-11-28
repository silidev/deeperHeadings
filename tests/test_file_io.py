"""Unit tests for deeper_headings.file_io."""

from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from deeper_headings.file_io import read_utf8_with_bom, write_utf8_atomic
from tests.test_helpers import assertEquals


class TestFileIO(unittest.TestCase):
    """Tests for BOM handling, strict UTF-8, and atomic writes."""

    def test_bom_round_trip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "note.md"
            path.write_bytes(b"\xef\xbb\xbf# Title\r\n")
            text, has_bom = read_utf8_with_bom(path)
            assertEquals(has_bom, True)
            assertEquals(text, "# Title\r\n")

            write_utf8_atomic(path, "## Title\r\n", has_bom=True)
            assertEquals(path.read_bytes(), b"\xef\xbb\xbf## Title\r\n")

    def test_no_bom_round_trip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "plain.md"
            path.write_bytes(b"# Plain\n")
            text, has_bom = read_utf8_with_bom(path)
            assertEquals(has_bom, False)
            write_utf8_atomic(path, "## Plain\n", has_bom=False)
            assertEquals(path.read_bytes(), b"## Plain\n")

    def test_invalid_utf8_raises_unicode_decode_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.md"
            path.write_bytes(b"\xff\xfe# Invalid\n")
            raised = False
            try:
                read_utf8_with_bom(path)
            except UnicodeDecodeError:
                raised = True
            assertEquals(raised, True)

    def test_atomic_write_retries_on_permission_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "locked.md"
            path.write_text("# Old\n", encoding="utf-8")

            real_replace = __import__("os").replace
            calls = {"count": 0}

            def flaky_replace(src: str | Path, dst: str | Path) -> None:
                calls["count"] += 1
                if calls["count"] < 2:
                    raise PermissionError("simulated lock")
                real_replace(src, dst)

            with patch("deeper_headings.file_io.os.replace", side_effect=flaky_replace):
                write_utf8_atomic(path, "## New\n", has_bom=False, retry_delay=0.001)

            assertEquals(calls["count"], 2)
            assertEquals(path.read_text(encoding="utf-8"), "## New\n")
