"""Filesystem utility functions for Markdown Studio.

All functions catch exceptions internally, log them, and return a safe
sentinel value (``False`` or ``None``) so callers never have to guard
against crashes from filesystem errors.
"""

import math
import os
import shutil
import tempfile
from pathlib import Path

from app.utils.logger import get_logger

logger = get_logger(__name__)


# ---------------------------------------------------------------------------
# File I/O helpers
# ---------------------------------------------------------------------------

def atomic_write(path: Path, content: str, encoding: str = "utf-8") -> bool:
    """Write *content* to *path* atomically via a temporary file.

    The function writes to a ``.tmp`` sibling of *path* and renames it into
    place, so a crash mid-write cannot corrupt the target file.

    Parameters
    ----------
    path:
        Destination file.
    content:
        Text to write.
    encoding:
        Character encoding (default ``"utf-8"``).

    Returns
    -------
    bool
        ``True`` on success, ``False`` on any error.
    """
    tmp_path: Path | None = None
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp_str = tempfile.mkstemp(dir=str(path.parent), suffix=".tmp")
        tmp_path = Path(tmp_str)
        with os.fdopen(fd, "w", encoding=encoding) as fh:
            fh.write(content)
        tmp_path.replace(path)
        logger.debug("atomic_write: wrote %s (%d bytes)", path, len(content.encode(encoding)))
        return True
    except OSError as exc:
        logger.error("atomic_write failed for %s: %s", path, exc)
        if tmp_path and tmp_path.exists():
            try:
                tmp_path.unlink()
            except OSError:
                pass
        return False


def safe_read(path: Path, encoding: str = "utf-8") -> str | None:
    """Read and return the text content of *path*, or ``None`` on failure.

    Parameters
    ----------
    path:
        File to read.
    encoding:
        Character encoding (default ``"utf-8"``).
    """
    try:
        return path.read_text(encoding=encoding)
    except OSError as exc:
        logger.error("safe_read failed for %s: %s", path, exc)
        return None


def get_relative_path(path: Path, base: Path) -> str:
    """Return a relative path string from *base* to *path*, or the entry name on error."""
    try:
        return str(path.relative_to(base))
    except Exception:
        return path.name


def get_file_size_str(path: Path) -> str:
    """Return a human-readable file size string (e.g. ``"1.2 KB"``).

    Returns ``"0 B"`` for empty files and ``"? B"`` if the size cannot be
    determined.
    """
    try:
        size = path.stat().st_size
    except OSError as exc:
        logger.warning("get_file_size_str: cannot stat %s: %s", path, exc)
        return "? B"

    if size == 0:
        return "0 B"

    units = ["B", "KB", "MB", "GB", "TB"]
    exp = min(int(math.log(size, 1024)), len(units) - 1)
    value = size / (1024 ** exp)
    if exp == 0:
        return f"{size} B"
    return f"{value:.1f} {units[exp]}"


def copy_file_atomic(src: Path, dst: Path) -> bool:
    """Copy *src* to *dst* atomically (via a temporary file).

    Returns
    -------
    bool
        ``True`` on success, ``False`` on any error.
    """
    tmp_path: Path | None = None
    try:
        dst.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp_str = tempfile.mkstemp(dir=str(dst.parent), suffix=".tmp")
        tmp_path = Path(tmp_str)
        os.close(fd)
        shutil.copy2(str(src), str(tmp_path))
        tmp_path.replace(dst)
        logger.debug("copy_file_atomic: %s -> %s", src, dst)
        return True
    except OSError as exc:
        logger.error("copy_file_atomic failed (%s -> %s): %s", src, dst, exc)
        if tmp_path and tmp_path.exists():
            try:
                tmp_path.unlink()
            except OSError:
                pass
        return False


def move_to_trash(path: Path) -> bool:
    """Move *path* to the system Recycle Bin / Trash.

    Uses :mod:`send2trash` to ensure the file is recoverable.

    Returns
    -------
    bool
        ``True`` on success, ``False`` on any error.
    """
    try:
        import send2trash  # type: ignore[import-untyped]
        send2trash.send2trash(str(path))
        logger.debug("move_to_trash: trashed %s", path)
        return True
    except Exception as exc:  # send2trash can raise broad exceptions
        logger.error("move_to_trash failed for %s: %s", path, exc)
        return False


# ---------------------------------------------------------------------------
# Text analysis helpers
# ---------------------------------------------------------------------------

def count_words(text: str) -> int:
    """Return the number of whitespace-separated words in *text*.

    Empty tokens (caused by consecutive whitespace) are ignored.
    """
    return len([w for w in text.split() if w])


def count_chars(text: str) -> int:
    """Return the total character count of *text*."""
    return len(text)


def estimate_reading_time(text: str) -> str:
    """Estimate reading time at 200 words per minute.

    Parameters
    ----------
    text:
        The document text.

    Returns
    -------
    str
        ``"< 1 min read"`` for very short texts, otherwise ``"X min read"``.
    """
    words = count_words(text)
    minutes = words / 200.0
    if minutes < 1:
        return "< 1 min read"
    return f"{math.ceil(minutes)} min read"
