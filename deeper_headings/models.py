"""Typed data models for deeper_headings."""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

OutcomeStatus = Literal["modified", "unchanged", "error"]


@dataclass(frozen=True, slots=True)
class HeadingMatch:
    """Represents a detected top-level ATX heading on a specific line."""

    line_index: int
    level: int
    indent_len: int


@dataclass(frozen=True, slots=True)
class TransformResult:
    """Result of transforming a single Markdown document's text."""

    changed: bool
    new_text: str
    headings_shifted: int
    h6_to_h7_count: int


@dataclass(frozen=True, slots=True)
class FileOutcome:
    """Outcome of processing a single Markdown file."""

    path: Path
    status: OutcomeStatus
    headings_shifted: int = 0
    h6_to_h7_count: int = 0
    error_message: str = ""


@dataclass(slots=True)
class RunSummary:
    """Aggregated summary for a directory run."""

    scanned_files: int = 0
    modified_files: int = 0
    unchanged_files: int = 0
    headings_shifted: int = 0
    h6_to_h7_count: int = 0
    skipped_symlinks: int = 0
    dry_run: bool = False
    h6_to_h7_files: list[Path] = field(default_factory=list)
    modified_paths: list[Path] = field(default_factory=list)
    skipped_symlink_paths: list[Path] = field(default_factory=list)
    errors: list[FileOutcome] = field(default_factory=list)
