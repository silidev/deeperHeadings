"""Deterministic line-by-line Markdown ATX heading parser."""

import re

from deeper_headings.models import HeadingMatch

_LINE_RE = re.compile(r"[^\r\n]*(?:\r\n|\n|\r)|[^\r\n]+")


def split_lines_keepends(text: str) -> list[str]:
    """Split text into lines while preserving exact line endings."""
    if not text:
        return []
    return _LINE_RE.findall(text)


def _strip_eol(line: str) -> str:
    """Return line content without trailing CR/LF characters."""
    return line.rstrip("\r\n")


def _count_leading_spaces(body: str) -> int:
    """Count leading ASCII space characters."""
    idx = 0
    length = len(body)
    while idx < length and body[idx] == " ":
        idx += 1
    return idx


def _find_frontmatter_end(lines: list[str]) -> int | None:
    """Return closing line index of YAML frontmatter, or None if absent/unclosed."""
    if not lines or _strip_eol(lines[0]).rstrip(" \t") != "---":
        return None
    for idx in range(1, len(lines)):
        stripped = _strip_eol(lines[idx]).rstrip(" \t")
        if stripped in ("---", "..."):
            return idx
    return None


def _match_fence_open(body: str) -> tuple[str, int] | None:
    """Return (fence_char, fence_len) if line opens a fenced code block."""
    indent = _count_leading_spaces(body)
    if indent > 3 or indent >= len(body):
        return None
    ch = body[indent]
    if ch not in ("`", "~"):
        return None
    pos = indent
    while pos < len(body) and body[pos] == ch:
        pos += 1
    fence_len = pos - indent
    if fence_len < 3:
        return None
    if ch == "`" and "`" in body[pos:]:
        return None
    return (ch, fence_len)


def _is_fence_close(body: str, fence_char: str, fence_len: int) -> bool:
    """Return True if line closes the active fenced code block."""
    indent = _count_leading_spaces(body)
    if indent > 3 or indent >= len(body):
        return False
    pos = indent
    while pos < len(body) and body[pos] == fence_char:
        pos += 1
    if pos - indent < fence_len:
        return False
    return body[pos:].strip(" \t") == ""


def _update_html_comment_state(body: str, in_comment: bool) -> bool:
    """Track multi-line HTML comment state across a single line."""
    cursor = 0
    state = in_comment
    while cursor < len(body):
        if not state:
            start = body.find("<!--", cursor)
            if start == -1:
                break
            state = True
            cursor = start + 4
        else:
            end = body.find("-->", cursor)
            if end == -1:
                break
            state = False
            cursor = end + 3
    return state


def _match_atx_heading(body: str, line_index: int) -> HeadingMatch | None:
    """Match a top-level ATX heading (levels 1-6) on a single line."""
    indent = _count_leading_spaces(body)
    if indent > 3 or indent >= len(body):
        return None
    if body[indent] != "#":
        return None
    pos = indent
    while pos < len(body) and body[pos] == "#":
        pos += 1
    level = pos - indent
    if level > 6:
        return None
    if pos < len(body) and body[pos] not in (" ", "\t"):
        return None
    return HeadingMatch(line_index=line_index, level=level, indent_len=indent)


def find_atx_headings(lines: list[str]) -> list[HeadingMatch]:
    """Scan lines and return all top-level ATX headings outside ignored blocks."""
    matches: list[HeadingMatch] = []
    fm_end = _find_frontmatter_end(lines)
    start_idx = fm_end + 1 if fm_end is not None else 0

    fence: tuple[str, int] | None = None
    in_html_comment = False
    in_math_block = False

    for idx in range(start_idx, len(lines)):
        body = _strip_eol(lines[idx])

        if fence is not None:
            if _is_fence_close(body, fence[0], fence[1]):
                fence = None
            continue

        if in_html_comment:
            in_html_comment = _update_html_comment_state(body, True)
            continue

        if body.strip(" \t") == "$$":
            in_math_block = not in_math_block
            continue

        if in_math_block:
            continue

        opened_fence = _match_fence_open(body)
        if opened_fence is not None:
            fence = opened_fence
            continue

        in_html_comment = _update_html_comment_state(body, False)
        heading = _match_atx_heading(body, idx)
        if heading is not None:
            matches.append(heading)

    return matches
