"""Heading demotion transformer for Markdown documents."""

from deeper_headings.models import HeadingMatch, TransformResult
from deeper_headings.parser import find_atx_headings, split_lines_keepends


def transform_markdown(text: str) -> TransformResult:
    """Demote all top-level ATX headings by one level if an H1 heading exists."""
    lines = split_lines_keepends(text)
    matches = find_atx_headings(lines)

    if not any(match.level == 1 for match in matches):
        return TransformResult(
            changed=False,
            new_text=text,
            headings_shifted=0,
            h6_to_h7_count=0,
        )

    match_by_line: dict[int, HeadingMatch] = {m.line_index: m for m in matches}
    new_lines: list[str] = []
    h6_to_h7_count = 0

    for idx, line in enumerate(lines):
        match = match_by_line.get(idx)
        if match is None:
            new_lines.append(line)
            continue
        if match.level == 6:
            h6_to_h7_count += 1
        shifted = f"{line[:match.indent_len]}#{line[match.indent_len:]}"
        new_lines.append(shifted)

    return TransformResult(
        changed=True,
        new_text="".join(new_lines),
        headings_shifted=len(matches),
        h6_to_h7_count=h6_to_h7_count,
    )
