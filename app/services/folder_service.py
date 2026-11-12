"""Folder / category management service for Markdown Studio.

Handles folder creation, renaming, deletion, moving, and listing.
The service performs the filesystem operations; confirmation dialogs
(for non-empty folder deletion, etc.) are the responsibility of the UI.
"""

from __future__ import annotations

import datetime
from pathlib import Path
from typing import Optional

from app.utils.logger import get_logger

logger = get_logger(__name__)

# ---------------------------------------------------------------------------
# Lazy imports
# ---------------------------------------------------------------------------
try:
    from app.models.file_item import FileItem
except ImportError:  # pragma: no cover
    from dataclasses import dataclass  # type: ignore[assignment]

    @dataclass  # type: ignore[no-redef]
    class FileItem:  # type: ignore[no-redef]
        """Minimal fallback FileItem."""
        path: Path
        is_dir: bool = False
        name: str = ""
        modified: Optional[datetime.datetime] = None
        created: Optional[datetime.datetime] = None
        size: int = 0

try:
    from app.utils.validators import validate_foldername
except ImportError:
    def validate_foldername(name: str) -> tuple[bool, str]:  # type: ignore[misc]
        return (bool(name.strip()), "" if name.strip() else "Folder name cannot be empty.")

try:
    from app.utils.file_helpers import move_to_trash
except ImportError:
    def move_to_trash(path: Path) -> bool:  # type: ignore[misc]
        try:
            import send2trash
            send2trash.send2trash(str(path))
            return True
        except Exception:
            return False

try:
    from app.core.constants import MARKDOWN_EXTENSIONS, SORT_RECENTLY_MODIFIED, SORT_ALPHA_AZ, SORT_ALPHA_ZA
except ImportError:
    MARKDOWN_EXTENSIONS = [".md", ".markdown", ".mdown", ".mkd", ".mkdn"]
    SORT_RECENTLY_MODIFIED = "recently_modified"
    SORT_ALPHA_AZ = "alpha_az"
    SORT_ALPHA_ZA = "alpha_za"


class FolderService:
    """Manages folder (category) operations for Markdown Studio workspaces."""

    # ------------------------------------------------------------------
    # Create / Rename / Delete / Move
    # ------------------------------------------------------------------

    def create_folder(
        self,
        name: str,
        parent: Path,
    ) -> tuple[bool, str, Optional[Path]]:
        """Create a new subdirectory inside *parent*.

        Parameters
        ----------
        name:
            New folder name.
        parent:
            Parent directory.

        Returns
        -------
        tuple[bool, str, Optional[Path]]
            ``(True, "", path)`` on success;
            ``(False, error_message, None)`` on failure.
        """
        name = name.strip()
        valid, reason = validate_foldername(name)
        if not valid:
            return False, reason, None

        folder_path = parent / name
        if folder_path.exists():
            return False, f"A folder named '{name}' already exists here.", None

        try:
            folder_path.mkdir(parents=True, exist_ok=False)
        except OSError as exc:
            logger.error("create_folder '%s' in %s: %s", name, parent, exc)
            return False, f"Could not create folder: {exc}", None

        logger.info("Created folder: %s", folder_path)
        return True, "", folder_path

    def rename_folder(
        self,
        path: Path,
        new_name: str,
    ) -> tuple[bool, str, Optional[Path]]:
        """Rename an existing folder.

        Parameters
        ----------
        path:
            Current folder path.
        new_name:
            Desired new name.

        Returns
        -------
        tuple[bool, str, Optional[Path]]
            ``(True, "", new_path)`` on success;
            ``(False, error_message, None)`` on failure.
        """
        new_name = new_name.strip()
        valid, reason = validate_foldername(new_name)
        if not valid:
            return False, reason, None

        new_path = path.parent / new_name
        if new_path.exists():
            return False, f"A folder named '{new_name}' already exists.", None

        try:
            path.rename(new_path)
        except OSError as exc:
            logger.error("rename_folder %s -> %s: %s", path, new_path, exc)
            return False, f"Rename failed: {exc}", None

        logger.info("Renamed folder %s -> %s", path, new_path)
        return True, "", new_path

    def delete_folder(
        self,
        path: Path,
        use_trash: bool = True,
    ) -> tuple[bool, str]:
        """Delete a folder.

        The UI is responsible for showing confirmation dialogs before calling
        this method, particularly for non-empty directories.

        Parameters
        ----------
        path:
            Folder to delete.
        use_trash:
            When ``True`` (default) the folder is moved to the Recycle Bin.

        Returns
        -------
        tuple[bool, str]
            ``(True, "")`` on success, ``(False, error_message)`` on failure.
        """
        if not path.exists():
            return False, f"Folder not found: {path}"
        if not path.is_dir():
            return False, f"Path is not a directory: {path}"

        if use_trash:
            success = move_to_trash(path)
            if not success:
                return False, "Could not move folder to Recycle Bin."
        else:
            try:
                import shutil
                shutil.rmtree(str(path))
            except OSError as exc:
                logger.error("delete_folder %s: %s", path, exc)
                return False, f"Could not delete folder: {exc}"

        logger.info("Deleted folder (trash=%s): %s", use_trash, path)
        return True, ""

    def move_folder(
        self,
        path: Path,
        destination: Path,
    ) -> tuple[bool, str, Optional[Path]]:
        """Move *path* into *destination*.

        Parameters
        ----------
        path:
            Source folder.
        destination:
            Target parent directory.

        Returns
        -------
        tuple[bool, str, Optional[Path]]
            ``(True, "", new_path)`` on success;
            ``(False, error_message, None)`` on failure.
        """
        if not path.is_dir():
            return False, f"Source is not a directory: {path}", None
        if not destination.is_dir():
            return False, f"Destination is not a directory: {destination}", None

        new_path = destination / path.name
        if new_path.exists():
            return False, f"A folder named '{path.name}' already exists in the destination.", None

        # Prevent moving a folder into itself or a descendant
        try:
            path.resolve().relative_to(destination.resolve())
            return False, "Cannot move a folder into itself or one of its subdirectories.", None
        except ValueError:
            pass  # destination is not inside path – that's what we want

        try:
            import shutil
            shutil.move(str(path), str(new_path))
        except OSError as exc:
            logger.error("move_folder %s -> %s: %s", path, destination, exc)
            return False, f"Could not move folder: {exc}", None

        logger.info("Moved folder %s -> %s", path, new_path)
        return True, "", new_path

    # ------------------------------------------------------------------
    # Listing / Counting
    # ------------------------------------------------------------------

    def list_contents(
        self,
        path: Path,
        sort_by: str = SORT_RECENTLY_MODIFIED,
    ) -> list["FileItem"]:
        """List the immediate children of *path*.

        Returns all subdirectories first, then Markdown files, both sorted
        according to *sort_by*.

        Parameters
        ----------
        path:
            Directory to inspect.
        sort_by:
            One of the ``SORT_*`` constants from :mod:`app.core.constants`.

        Returns
        -------
        list[FileItem]
            Sorted list of :class:`~app.models.file_item.FileItem` objects.
        """
        if not path.is_dir():
            logger.warning("list_contents: not a directory: %s", path)
            return []

        dirs: list[FileItem] = []
        files: list[FileItem] = []

        for child in path.iterdir():
            if child.name.startswith("."):
                continue
            item = self._build_file_item(child)
            if child.is_dir():
                dirs.append(item)
            elif child.is_file() and child.suffix.lower() in MARKDOWN_EXTENSIONS:
                files.append(item)

        dirs = self._sort_items(dirs, sort_by)
        files = self._sort_items(files, sort_by)
        return dirs + files

    def count_files(self, path: Path) -> int:
        """Recursively count Markdown files inside *path*.

        Parameters
        ----------
        path:
            Root directory to scan.

        Returns
        -------
        int
            Number of Markdown files found (0 on error or if *path* does not
            exist).
        """
        if not path.is_dir():
            return 0
        count = 0
        try:
            for item in path.rglob("*"):
                if item.is_file() and item.suffix.lower() in MARKDOWN_EXTENSIONS:
                    count += 1
        except OSError as exc:
            logger.error("count_files %s: %s", path, exc)
        return count

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _build_file_item(self, path: Path) -> "FileItem":
        """Construct a :class:`FileItem` for *path*, safe against stat errors."""
        try:
            return FileItem(
                path=path,
                is_directory=path.is_dir(),
            )
        except Exception:
            return FileItem(path=path, is_directory=False)

    def _sort_items(
        self,
        items: list["FileItem"],
        sort_by: str,
    ) -> list["FileItem"]:
        """Return *items* sorted according to *sort_by*."""
        if sort_by in (SORT_RECENTLY_MODIFIED, "recently_created"):
            # Newest first (None values fall to the end)
            return sorted(
                items,
                key=lambda i: getattr(i, "modified", None) or datetime.datetime.min,
                reverse=True,
            )
        if sort_by == "oldest_first":
            return sorted(
                items,
                key=lambda i: getattr(i, "modified", None) or datetime.datetime.max,
            )
        if sort_by == "newest_first":
            return sorted(
                items,
                key=lambda i: getattr(i, "modified", None) or datetime.datetime.min,
                reverse=True,
            )
        if sort_by == SORT_ALPHA_ZA:
            return sorted(items, key=lambda i: i.name.lower(), reverse=True)
        # Default: alphabetical A-Z
        return sorted(items, key=lambda i: i.name.lower())
