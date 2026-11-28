"""Unit tests for deeper_headings.parser."""

import unittest

from deeper_headings.models import HeadingMatch
from deeper_headings.parser import find_atx_headings, split_lines_keepends
from tests.test_helpers import assertEquals


class TestParser(unittest.TestCase):
    """Tests for ATX heading detection and ignored Markdown contexts."""

    def test_basic_atx_levels_and_leading_spaces(self) -> None:
        text = "# H1\n ## H2\n  ### H3\n   #### H4\n##### H5\n###### H6\n"
        matches = find_atx_headings(split_lines_keepends(text))
        expected = [
            HeadingMatch(0, 1, 0),
            HeadingMatch(1, 2, 1),
            HeadingMatch(2, 3, 2),
            HeadingMatch(3, 4, 3),
            HeadingMatch(4, 5, 0),
            HeadingMatch(5, 6, 0),
        ]
        assertEquals(matches, expected)

    def test_ignores_indented_code_and_7_plus_hashes(self) -> None:
        text = "    # 4 spaces\n\t# tab\n####### 7 hashes\n#RealHeading\n"
        matches = find_atx_headings(split_lines_keepends(text))
        assertEquals(matches, [])

    def test_ignores_obsidian_tags_escaped_and_callouts(self) -> None:
        text = "#tag\n#nested/tag\n#123\n\\# Escaped\n> # Callout\nTitle\n===\n"
        matches = find_atx_headings(split_lines_keepends(text))
        assertEquals(matches, [])

    def test_empty_headings_and_tab_after_hash(self) -> None:
        text = "#\n##\tTabTitle\n### \n"
        matches = find_atx_headings(split_lines_keepends(text))
        expected = [
            HeadingMatch(0, 1, 0),
            HeadingMatch(1, 2, 0),
            HeadingMatch(2, 3, 0),
        ]
        assertEquals(matches, expected)

    def test_yaml_frontmatter_closed_and_dots(self) -> None:
        text = "---\n# yaml comment\ntitle: Test\n...\n# Real H1\n"
        matches = find_atx_headings(split_lines_keepends(text))
        assertEquals(matches, [HeadingMatch(4, 1, 0)])

    def test_unclosed_frontmatter_is_not_treated_as_frontmatter(self) -> None:
        text = "---\n# Real H1\n"
        matches = find_atx_headings(split_lines_keepends(text))
        assertEquals(matches, [HeadingMatch(1, 1, 0)])

    def test_fenced_code_blocks_backticks_tildes_and_nesting(self) -> None:
        text = (
            "````markdown\n"
            "```python\n"
            "# Inside 4-backtick fence\n"
            "```\n"
            "# Still inside 4-backtick fence\n"
            "````\n"
            "~~~\n"
            "# Inside tilde fence\n"
            "~~~\n"
            "```inline``` still normal\n"
            "# Real H1\n"
        )
        matches = find_atx_headings(split_lines_keepends(text))
        assertEquals(matches, [HeadingMatch(10, 1, 0)])

    def test_unclosed_fence_extends_to_eof(self) -> None:
        text = "# Before\n```bash\n# Inside unclosed\n"
        matches = find_atx_headings(split_lines_keepends(text))
        assertEquals(matches, [HeadingMatch(0, 1, 0)])

    def test_html_comments_single_and_multiline(self) -> None:
        text = (
            "<!-- single line -->\n"
            "# H1 After Single\n"
            "<!-- multi\n"
            "# Inside Comment\n"
            "line -->\n"
            "# H2 After Multi\n"
        )
        matches = find_atx_headings(split_lines_keepends(text))
        assertEquals(matches, [HeadingMatch(1, 1, 0), HeadingMatch(5, 1, 0)])

    def test_display_math_blocks(self) -> None:
        text = (
            "$$ x^2 + y^2 $$\n"
            "# H1 Outside\n"
            "$$\n"
            "# Not a heading in math\n"
            "$$\n"
            "## H2 Outside\n"
        )
        matches = find_atx_headings(split_lines_keepends(text))
        assertEquals(matches, [HeadingMatch(1, 1, 0), HeadingMatch(5, 2, 0)])
