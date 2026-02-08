"""I/O utilities for the CLI."""

from __future__ import annotations

from pathlib import Path


class FileReadError(RuntimeError):
    """Raised when an input file cannot be read."""


def read_text_file(path: Path) -> str:
    """Read a text file into a string.

    Args:
        path: Path to the input file.

    Returns:
        The file contents as a string.

    Raises:
        FileReadError: If the file cannot be read.
    """

    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        raise FileReadError(f"Unable to read input file: {path}") from exc
