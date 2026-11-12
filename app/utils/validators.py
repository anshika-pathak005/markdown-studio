"""Filename and path validators for Markdown Studio.

Provides helpers that check user-supplied names against Windows filesystem
rules and the application's supported file-extension list.
"""

from pathlib import Path

from app.core.constants import MARKDOWN_EXTENSIONS

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

WINDOWS_RESERVED_NAMES: set[str] = {
    "CON", "PRN", "AUX", "NUL",
    "COM1", "COM2", "COM3", "COM4", "COM5", "COM6", "COM7", "COM8", "COM9",
    "LPT1", "LPT2", "LPT3", "LPT4", "LPT5", "LPT6", "LPT7", "LPT8", "LPT9",
}

# Characters that Windows (and many other filesystems) forbid in filenames
INVALID_CHARS: set[str] = set('\\/:*?"<>|')

_MAX_FILENAME_LENGTH: int = 255


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def validate_filename(name: str) -> tuple[bool, str]:
    """Validate *name* as a file name on Windows.

    Checks are performed against the *stem* (name without extension) so that
    a trailing ``.md`` does not trigger a false positive for reserved names
    such as ``"NUL.md"``.

    Parameters
    ----------
    name:
        The proposed filename (may include an extension).

    Returns
    -------
    tuple[bool, str]
        ``(True, "")`` when valid; ``(False, reason)`` when invalid.
    """
    if not name or not name.strip():
        return False, "Filename cannot be empty."

    if len(name) > _MAX_FILENAME_LENGTH:
        return False, f"Filename must not exceed {_MAX_FILENAME_LENGTH} characters."

    # Check the stem for reserved names (Windows treats "NUL.md" == "NUL")
    stem = Path(name).stem.upper()
    if stem in WINDOWS_RESERVED_NAMES:
        return False, f'"{stem}" is a reserved Windows device name.'

    invalid_found = INVALID_CHARS & set(name)
    if invalid_found:
        chars = " ".join(sorted(invalid_found))
        return False, f"Filename contains invalid characters: {chars}"

    return True, ""


def validate_foldername(name: str) -> tuple[bool, str]:
    """Validate *name* as a folder name on Windows.

    Unlike :func:`validate_filename` the full *name* (not just the stem) is
    checked against the reserved-names list, because folders never have
    meaningful extensions.

    Parameters
    ----------
    name:
        The proposed folder name.

    Returns
    -------
    tuple[bool, str]
        ``(True, "")`` when valid; ``(False, reason)`` when invalid.
    """
    if not name or not name.strip():
        return False, "Folder name cannot be empty."

    if len(name) > _MAX_FILENAME_LENGTH:
        return False, f"Folder name must not exceed {_MAX_FILENAME_LENGTH} characters."

    if name.upper() in WINDOWS_RESERVED_NAMES:
        return False, f'"{name.upper()}" is a reserved Windows device name.'

    invalid_found = INVALID_CHARS & set(name)
    if invalid_found:
        chars = " ".join(sorted(invalid_found))
        return False, f"Folder name contains invalid characters: {chars}"

    return True, ""


def sanitize_filename(name: str) -> str:
    """Replace every invalid character in *name* with an underscore.

    Parameters
    ----------
    name:
        The raw filename to sanitise.

    Returns
    -------
    str
        A filename safe for use on Windows (and most other filesystems).
    """
    return "".join("_" if ch in INVALID_CHARS else ch for ch in name)


def is_markdown_file(path: str | Path) -> bool:
    """Return ``True`` when *path* has a recognised Markdown extension.

    Parameters
    ----------
    path:
        A file path as a string or :class:`pathlib.Path`.
    """
    return Path(path).suffix.lower() in MARKDOWN_EXTENSIONS


def ensure_md_extension(filename: str) -> str:
    """Append ``.md`` to *filename* if it has no recognised Markdown extension.

    Parameters
    ----------
    filename:
        A filename that may or may not already carry a Markdown extension.

    Returns
    -------
    str
        The filename guaranteed to end with a Markdown extension.
    """
    if Path(filename).suffix.lower() in MARKDOWN_EXTENSIONS:
        return filename
    return filename + ".md"
