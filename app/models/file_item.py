"""FileItem model for Markdown Studio.

Provides a thin, sortable wrapper around a filesystem path so that the
UI layer can work with both files and directories through a single
interface.
"""

import datetime
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from app.core.constants import (
    MARKDOWN_EXTENSIONS,
    SORT_ALPHA_AZ,
    SORT_ALPHA_ZA,
    SORT_NEWEST_FIRST,
    SORT_OLDEST_FIRST,
    SORT_RECENTLY_CREATED,
    SORT_RECENTLY_MODIFIED,
)
from app.utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class FileItem:
    """A filesystem entry (file or directory) presented to the UI.

    Attributes
    ----------
    path:
        Absolute path to the entry.
    is_directory:
        ``True`` when *path* refers to a directory.
    """

    path: Path
    is_directory: bool

    # ------------------------------------------------------------------
    # Basic properties
    # ------------------------------------------------------------------

    @property
    def name(self) -> str:
        """Full entry name including extension (e.g. ``"notes.md"``)."""
        return self.path.name

    @property
    def stem(self) -> str:
        """Entry name without extension (e.g. ``"notes"``)."""
        return self.path.stem

    @property
    def modified_at(self) -> Optional[datetime.datetime]:
        """Last-modified timestamp, or ``None`` if unavailable."""
        try:
            return datetime.datetime.fromtimestamp(self.path.stat().st_mtime)
        except OSError:
            return None

    @property
    def created_at(self) -> Optional[datetime.datetime]:
        """Creation timestamp, or ``None`` if unavailable.

        On Linux/macOS this is the *change* time (ctime), which is not the
        same as creation time, but is the closest available approximation.
        """
        try:
            return datetime.datetime.fromtimestamp(self.path.stat().st_ctime)
        except OSError:
            return None

    @property
    def is_markdown(self) -> bool:
        """``True`` when this is a file with a recognised Markdown extension."""
        return (not self.is_directory) and (
            self.path.suffix.lower() in MARKDOWN_EXTENSIONS
        )

    @property
    def parent_name(self) -> str:
        """Name of the parent directory (e.g. a category folder)."""
        return self.path.parent.name

    # ------------------------------------------------------------------
    # Directory helpers
    # ------------------------------------------------------------------

    def get_children(self, sort_by: str = SORT_RECENTLY_MODIFIED) -> list["FileItem"]:
        """Return direct children of this directory as :class:`FileItem` objects.

        Parameters
        ----------
        sort_by:
            One of the ``SORT_*`` constants from :mod:`app.core.constants`.

        Returns
        -------
        list[FileItem]
            Sorted child entries.  Directories are listed before files.
            Returns an empty list if this item is not a directory or if the
            path cannot be iterated.
        """
        if not self.is_directory:
            return []
        return FileItem.list_directory(self.path, sort_by=sort_by)

    def count_markdown_files(self) -> int:
        """Recursively count Markdown files inside this directory.

        Returns ``0`` for non-directory items or on any filesystem error.
        """
        if not self.is_directory:
            return 0
        try:
            count = 0
            for ext in MARKDOWN_EXTENSIONS:
                count += sum(1 for _ in self.path.rglob(f"*{ext}"))
            return count
        except OSError as exc:
            logger.error("count_markdown_files failed for %s: %s", self.path, exc)
            return 0

    # ------------------------------------------------------------------
    # Static factory helpers
    # ------------------------------------------------------------------

    @staticmethod
    def from_path(path: Path) -> "FileItem":
        """Construct a :class:`FileItem` from *path*, auto-detecting the type.

        Parameters
        ----------
        path:
            Path to wrap.
        """
        return FileItem(path=path, is_directory=path.is_dir())

    @staticmethod
    def list_directory(
        path: Path, sort_by: str = SORT_RECENTLY_MODIFIED
    ) -> list["FileItem"]:
        """Return all direct children of *path* as sorted :class:`FileItem` objects.

        Directories are always grouped before files within each sort order.

        Parameters
        ----------
        path:
            Directory to list.
        sort_by:
            One of the ``SORT_*`` constants from :mod:`app.core.constants`.

        Returns
        -------
        list[FileItem]
            Sorted entries, or an empty list on any error.
        """
        try:
            entries = [FileItem.from_path(p) for p in path.iterdir()]
        except OSError as exc:
            logger.error("list_directory failed for %s: %s", path, exc)
            return []

        def _sort_key(item: "FileItem"):  # type: ignore[return]
            # Directories first within any ordering
            is_dir_flag = 0 if item.is_directory else 1

            if sort_by == SORT_RECENTLY_MODIFIED:
                ts = item.modified_at or datetime.datetime.min
                return (is_dir_flag, -ts.timestamp())
            elif sort_by == SORT_RECENTLY_CREATED:
                ts = item.created_at or datetime.datetime.min
                return (is_dir_flag, -ts.timestamp())
            elif sort_by == SORT_OLDEST_FIRST:
                ts = item.modified_at or datetime.datetime.max
                return (is_dir_flag, ts.timestamp())
            elif sort_by == SORT_NEWEST_FIRST:
                ts = item.created_at or datetime.datetime.min
                return (is_dir_flag, -ts.timestamp())
            elif sort_by == SORT_ALPHA_AZ:
                return (is_dir_flag, item.name.lower())
            elif sort_by == SORT_ALPHA_ZA:
                return (is_dir_flag, item.name.lower())
            # Default: recently modified
            ts = item.modified_at or datetime.datetime.min
            return (is_dir_flag, -ts.timestamp())

        reverse = sort_by == SORT_ALPHA_ZA  # only Z-A needs True
        # For Z-A we need to reverse only the name key; use a secondary sort
        if sort_by == SORT_ALPHA_ZA:
            entries.sort(key=lambda i: (0 if i.is_directory else 1, i.name.lower()), reverse=False)
            # Sort dirs ascending, files ascending, then reverse the whole list
            # per group – simpler: sort dirs and files separately then reverse files
            dirs = [e for e in entries if e.is_directory]
            files = [e for e in entries if not e.is_directory]
            dirs.sort(key=lambda i: i.name.lower(), reverse=True)
            files.sort(key=lambda i: i.name.lower(), reverse=True)
            return dirs + files

        entries.sort(key=_sort_key)
        return entries
