# deeperHeadings

Tool to get rid of all top level (one hashtag character) headings in a directory tree (e.g. Obsidian Vault) by demoting all Markdown hashtag headings by one level (that is prepend one # character) in every `.md` file that contains at least one H1 (`#`) heading.
Why? I did it b/c a wanted to from now on include level 1 headings in my Quick Switcher search, but the old ones where not made for that. You can do that with the Obsidian plugin Quick Switcher++.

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
