"""Command-line interface for deeper_headings."""

import argparse
from pathlib import Path
import sys
from typing import Sequence

from deeper_headings.models import RunSummary
from deeper_headings.runner import run_directory


def build_parser() -> argparse.ArgumentParser:
    """Build the CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="deeper_headings",
        description=(
            "Demote all top-level ATX headings by one level in .md files "
            "that contain at least one H1 heading."
        ),
    )
    parser.add_argument(
        "directory",
        type=Path,
        help="Root directory to scan recursively (including hidden folders).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview changes without modifying any files.",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Print every modified file path and skipped symlink.",
    )
    return parser


def format_summary(summary: RunSummary, verbose: bool = False) -> str:
    """Format a RunSummary into a human-readable report."""
    mod_label = "Would modify" if summary.dry_run else "Modified"
    lines: list[str] = [
        f"Mode:             {'DRY RUN' if summary.dry_run else 'APPLY'}",
        f"Scanned .md:      {summary.scanned_files}",
        f"{mod_label + ':':<18}{summary.modified_files}",
        f"Unchanged:        {summary.unchanged_files}",
        f"Headings shifted: {summary.headings_shifted}",
        f"H6 -> H7 count:   {summary.h6_to_h7_count}",
        f"Skipped symlinks: {summary.skipped_symlinks}",
        f"Errors:           {len(summary.errors)}",
    ]

    if summary.h6_to_h7_files:
        lines.append("\nFiles with H6 -> H7:")
        for path in summary.h6_to_h7_files:
            lines.append(f"  - {path}")

    if verbose and summary.modified_paths:
        lines.append(f"\n{mod_label} files:")
        for path in summary.modified_paths:
            lines.append(f"  - {path}")

    if verbose and summary.skipped_symlink_paths:
        lines.append("\nSkipped symlinks:")
        for path in summary.skipped_symlink_paths:
            lines.append(f"  - {path}")

    if summary.errors:
        lines.append("\nErrors:")
        for err in summary.errors:
            lines.append(f"  - {err.path}: {err.error_message}")

    return "\n".join(lines)


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point returning process exit code."""
    parser = build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)

    try:
        summary = run_directory(args.directory, dry_run=args.dry_run)
    except (FileNotFoundError, NotADirectoryError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(format_summary(summary, verbose=args.verbose))
    return 1 if summary.errors else 0
