"""BOM-preserving UTF-8 reader and atomic file writer with Windows retry."""

import os
from pathlib import Path
import tempfile
import time

_UTF8_BOM = b"\xef\xbb\xbf"


def read_utf8_with_bom(path: Path) -> tuple[str, bool]:
    """Read raw bytes as strict UTF-8, returning (decoded_text, has_bom)."""
    raw = path.read_bytes()
    has_bom = raw.startswith(_UTF8_BOM)
    payload = raw[len(_UTF8_BOM):] if has_bom else raw
    text = payload.decode("utf-8")
    return text, has_bom


def write_utf8_atomic(
    path: Path,
    text: str,
    has_bom: bool,
    max_retries: int = 5,
    retry_delay: float = 0.05,
) -> None:
    """Write text atomically to path, preserving optional UTF-8 BOM."""
    encoded = text.encode("utf-8")
    payload = (_UTF8_BOM + encoded) if has_bom else encoded

    tmp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="wb",
            dir=path.parent,
            prefix=f".{path.name}.",
            suffix=".tmp",
            delete=False,
        ) as handle:
            tmp_path = Path(handle.name)
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())

        for attempt in range(max_retries):
            try:
                os.replace(tmp_path, path)
                tmp_path = None
                return
            except PermissionError:
                if attempt == max_retries - 1:
                    raise
                time.sleep(retry_delay)
    finally:
        if tmp_path is not None and tmp_path.exists():
            try:
                tmp_path.unlink()
            except OSError:
                pass
