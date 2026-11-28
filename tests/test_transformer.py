"""Unit tests for deeper_headings.transformer."""

import unittest

from deeper_headings.transformer import transform_markdown
from tests.test_helpers import assertEquals


class TestTransformer(unittest.TestCase):
    """Tests for heading demotion logic and preservation guarantees."""

    def test_no_h1_leaves_document_unchanged(self) -> None:
        text = "## H2\n### H3\n###### H6\n"
        res = transform_markdown(text)
        assertEquals(res.changed, False)
        assertEquals(res.new_text, text)
        assertEquals(res.headings_shifted, 0)
        assertEquals(res.h6_to_h7_count, 0)

    def test_empty_and_whitespace_files_unchanged(self) -> None:
        for text in ("", "   \n\n\t\n"):
            res = transform_markdown(text)
            assertEquals(res.changed, False)
            assertEquals(res.new_text, text)

    def test_h1_triggers_demotion_including_h6_to_h7(self) -> None:
        text = "# H1\n## H2\n###### H6\n####### H7\n"
        res = transform_markdown(text)
        assertEquals(res.changed, True)
        assertEquals(res.new_text, "## H1\n### H2\n####### H6\n####### H7\n")
        assertEquals(res.headings_shifted, 3)
        assertEquals(res.h6_to_h7_count, 1)

    def test_preserves_leading_spaces_closing_hashes_and_line_endings(self) -> None:
        text = "  # Title #  \r\n## Sub\n### NoNewline"
        res = transform_markdown(text)
        assertEquals(res.changed, True)
        assertEquals(res.new_text, "  ## Title #  \r\n### Sub\n#### NoNewline")
        assertEquals(res.headings_shifted, 3)

    def test_idempotency_on_second_pass(self) -> None:
        text = "# Top\n## Mid\n"
        first = transform_markdown(text)
        assertEquals(first.changed, True)
        second = transform_markdown(first.new_text)
        assertEquals(second.changed, False)
        assertEquals(second.new_text, first.new_text)
        assertEquals(second.headings_shifted, 0)
