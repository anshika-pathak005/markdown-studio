"""Document model for Markdown Studio."""

import datetime
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from app.utils.file_helpers import atomic_write, safe_read
from app.utils.logger import get_logger

logger = get_logger(__name__)

# Regex for the first ATX-style heading (# Title)
_HEADING_RE = re.compile(r"^#{1,6}\s+(.+)", re.MULTILINE)


@dataclass
class Document:
    """An in-memory representation of a single Markdown document.

    Attributes
    ----------
    path:
        Absolute path to the file on disk.  For brand-new, unsaved documents
        this may point to a non-existent path; check :attr:`is_new`.
    content:
        Current (possibly unsaved) text content.
    is_modified:
        ``True`` when *content* differs from the saved version.
    is_new:
        ``True`` when the document has never been saved to disk.
    """

    path: Path
    content: str = ""
    is_modified: bool = False
    is_new: bool = False

    # ------------------------------------------------------------------
    # Properties
    # ------------------------------------------------------------------

    @property
    def name(self) -> str:
        """Filename stem, e.g. ``"my-notes"`` for ``"my-notes.md"``."""
        return self.path.stem

    @property
    def title(self) -> str:
        """Document title extracted from the first ``#`` heading, or :attr:`name`.

        Strips surrounding whitespace from the heading text.
        """
        match = _HEADING_RE.search(self.content)
        if match:
            return match.group(1).strip()
        return self.name

    @property
    def modified_at(self) -> Optional[datetime.datetime]:
        """Last-modified timestamp of the file on disk, or ``None``.

        Returns ``None`` for new documents or if the file has been deleted.
        """
        try:
            return datetime.datetime.fromtimestamp(self.path.stat().st_mtime)
        except OSError:
            return None

    # ------------------------------------------------------------------
    # I/O
    # ------------------------------------------------------------------

    def load(self) -> bool:
        """Read the file from disk and populate :attr:`content`.

        Clears :attr:`is_modified` on success.

        Returns
        -------
        bool
            ``True`` on success, ``False`` if the file could not be read.
        """
        text = safe_read(self.path)
        if text is None:
            logger.error("Document.load: could not read %s", self.path)
            return False
        self.content = text
        self.is_modified = False
        self.is_new = False
        logger.debug("Document.load: loaded %s (%d chars)", self.path, len(text))
        return True

    def save(self) -> bool:
        """Atomically write :attr:`content` to :attr:`path`.

        Clears :attr:`is_modified` and :attr:`is_new` on success.

        Returns
        -------
        bool
            ``True`` on success, ``False`` on write error.
        """
        if atomic_write(self.path, self.content):
            self.is_modified = False
            self.is_new = False
            logger.debug("Document.save: saved %s", self.path)
            return True
        logger.error("Document.save: failed to save %s", self.path)
        return False

    def save_as(self, new_path: Path) -> bool:
        """Save :attr:`content` to *new_path* and update :attr:`path`.

        Parameters
        ----------
        new_path:
            Destination path (need not exist yet).

        Returns
        -------
        bool
            ``True`` on success, ``False`` on write error.
        """
        if atomic_write(new_path, self.content):
            self.path = new_path
            self.is_modified = False
            self.is_new = False
            logger.debug("Document.save_as: saved to %s", new_path)
            return True
        logger.error("Document.save_as: failed to save to %s", new_path)
        return False
