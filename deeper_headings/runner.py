"""Recursive directory walker and per-file orchestration."""

import os
from pathlib import Path

from deeper_headings.file_io import read_utf8_with_bom, write_utf8_atomic
from deeper_headings.models import FileOutcome, RunSummary
from deeper_headings.transformer import transform_markdown


def process_file(path: Path, dry_run: bool = False) -> FileOutcome:
    """Read, transform, and optionally write a single Markdown file."""
    try:
        text, has_bom = read_utf8_with_bom(path)
    except (UnicodeDecodeError, OSError) as exc:
        return FileOutcome(
            path=path,
            status="error",
            error_message=f"{type(exc).__name__}: {exc}",
        )

    result = transform_markdown(text)
    if not result.changed:
        return FileOutcome(path=path, status="unchanged")

    if not dry_run:
        try:
            write_utf8_atomic(path, result.new_text, has_bom)
        except OSError as exc:
            return FileOutcome(
                path=path,
                status="error",
                error_message=f"{type(exc).__name__}: {exc}",
            )

    return FileOutcome(
        path=path,
        status="modified",
        headings_shifted=result.headings_shifted,
        h6_to_h7_count=result.h6_to_h7_count,
    )


def run_directory(root: Path, dry_run: bool = False) -> RunSummary:
    """Recursively process all .md files under root (including hidden dirs)."""
    if not root.exists():
        raise FileNotFoundError(f"Target directory does not exist: {root}")
    if not root.is_dir():
        raise NotADirectoryError(f"Target path is not a directory: {root}")

    summary = RunSummary(dry_run=dry_run)

    for current_root, dirnames, filenames in os.walk(root, followlinks=False):
        dirnames.sort()
        current_dir = Path(current_root)

        for dirname in dirnames:
            dir_path = current_dir / dirname
            if dir_path.is_symlink():
                summary.skipped_symlinks += 1
                summary.skipped_symlink_paths.append(dir_path)

        for filename in sorted(filenames):
            file_path = current_dir / filename
            if file_path.suffix.lower() != ".md":
                continue
            if file_path.is_symlink():
                summary.skipped_symlinks += 1
                summary.skipped_symlink_paths.append(file_path)
                continue

            summary.scanned_files += 1
            outcome = process_file(file_path, dry_run=dry_run)
            if outcome.status == "modified":
                summary.modified_files += 1
                summary.headings_shifted += outcome.headings_shifted
                summary.modified_paths.append(outcome.path)
                if outcome.h6_to_h7_count > 0:
                    summary.h6_to_h7_count += outcome.h6_to_h7_count
                    summary.h6_to_h7_files.append(outcome.path)
            elif outcome.status == "unchanged":
                summary.unchanged_files += 1
            else:
                summary.errors.append(outcome)

    return summary
