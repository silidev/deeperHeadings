# AGENTS.md — `deeperHeadings`

## Purpose
One-time, zero-dependency Python 3.11 CLI tool that recursively scans a directory (including hidden dot-directories) for `.md` files (case-insensitive) and, if a file contains at least one top-level ATX H1 heading (`#`), demotes all top-level ATX headings in that file by one level (`#` -> `##`, ..., `######` -> `#######`).

## Key Design Decisions & Edge Cases
- **ATX-only**: Only `0`–`3` leading spaces + `1`–`6` `#` + space/tab/EOL. Setext headings, `7+` hashes, `#tags`, `\#` escapes, and blockquote/callout headings (`> #`) are untouched.
- **Ignored blocks**: Valid closed YAML frontmatter (`---` on line 1, closed by `---` or `...`), fenced code blocks (`` ``` ``+ or `~~~`+ with CommonMark closing rules), multi-line HTML comments (`<!-- ... -->`), and multi-line display math (`$$ ... $$`).
- **Byte preservation**: Reads raw bytes to preserve UTF-8 BOM, per-line endings (`\r\n`, `\n`, `\r`, mixed), and trailing newline presence. Files without H1 are never opened for writing.
- **Symlinks**: `followlinks=False` and symlinked `.md` files are skipped to prevent loops or out-of-tree writes.
- **Atomic writes**: Writes to a sibling temp file and calls `os.replace` with short retries on transient `PermissionError` (Windows/Dropbox sync locks).

## Conventions
- Python 3.11 stdlib only, strict typing (no `Any`), every source file under 5 KB.
- Run tests: `python -m unittest discover -s tests -v`
- Tests must use `assertEquals` from `tests/test_helpers.py` (never bare `assert(...)`).
