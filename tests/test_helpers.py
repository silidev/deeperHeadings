"""Shared test assertion helper per GMD Rule 5."""

import inspect
import logging
from pathlib import Path
from typing import TypeVar

T = TypeVar("T")

_LOGGER = logging.getLogger("deeper_headings.tests")


def assertEquals(actual: T, expected: T, message: str = "") -> None:
    """Assert equality and log test function name, file name, and full path on failure."""
    if actual == expected:
        return

    frame = inspect.currentframe()
    caller = frame.f_back if frame is not None else None
    if caller is not None:
        func_name = caller.f_code.co_name
        full_path = str(Path(caller.f_code.co_filename).resolve())
        file_name = Path(full_path).name
        line_no = caller.f_lineno
    else:
        func_name = "<unknown>"
        full_path = "<unknown>"
        file_name = "<unknown>"
        line_no = 0

    detail = (
        f"Assertion failed in {func_name} "
        f"({file_name}:{line_no} | {full_path}): "
        f"expected {expected!r}, got {actual!r}"
    )
    if message:
        detail = f"{detail} — {message}"

    _LOGGER.error(detail)
    raise AssertionError(detail)
