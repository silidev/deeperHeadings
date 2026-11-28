# deeperHeadings

Zero-dependency Python 3.11 CLI tool to demote Markdown ATX headings by one level in every `.md` file that contains at least one H1 (`#`) heading.

## Usage

```powershell
# Preview changes without modifying any files
python -m deeper_headings "C:\Path\To\Vault" --dry-run

# Apply changes in-place
python -m deeper_headings "C:\Path\To\Vault"

# Verbose output (lists every modified file and skipped symlink)
python -m deeper_headings "C:\Path\To\Vault" --verbose
```

## Behavior

- Scans the target directory and **all** subdirectories (including hidden dot-directories).
- Matches `.md` files case-insensitively; skips symlinks and junctions.
- Only modifies files containing at least one top-level ATX H1 (`#`) heading.
- Ignores headings inside YAML frontmatter, fenced code blocks, multi-line HTML comments, display math (`$$`), and blockquotes/callouts (`> #`).
- Mechanically demotes `######` to `#######` and reports all H6->H7 occurrences in the summary.
- Preserves UTF-8 BOM, line endings (`\r\n`, `\n`, `\r`, mixed), and final newline presence.

## Tests

```powershell
python -m unittest discover -s tests -v
```
