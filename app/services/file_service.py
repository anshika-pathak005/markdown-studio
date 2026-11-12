"""File management service for Markdown Studio.

Handles Markdown file CRUD operations, favourites, and recent-files
tracking. All public methods return ``(success, error_message, ...)``
tuples so the UI never has to guard against uncaught exceptions.
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path
from typing import TYPE_CHECKING, Optional

from app.utils.logger import get_logger

if TYPE_CHECKING:
    from app.core.config import AppConfig

logger = get_logger(__name__)

# ---------------------------------------------------------------------------
# Lazy model / utility imports
# ---------------------------------------------------------------------------
try:
    from app.models.document import Document
except ImportError:  # pragma: no cover
    Document = None  # type: ignore[misc,assignment]

try:
    from app.utils.validators import validate_filename, ensure_md_extension, is_markdown_file
except ImportError:
    def validate_filename(name: str) -> tuple[bool, str]:  # type: ignore[misc]
        return (bool(name.strip()), "" if name.strip() else "Filename cannot be empty.")

    def ensure_md_extension(filename: str) -> str:  # type: ignore[misc]
        return filename if filename.endswith(".md") else filename + ".md"

    def is_markdown_file(path) -> bool:  # type: ignore[misc]
        return Path(path).suffix.lower() in (".md", ".markdown", ".mdown", ".mkd", ".mkdn")

try:
    from app.utils.file_helpers import atomic_write, safe_read, move_to_trash
except ImportError:
    def atomic_write(path: Path, content: str, encoding: str = "utf-8") -> bool:  # type: ignore[misc]
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding=encoding)
            return True
        except OSError:
            return False

    def safe_read(path: Path, encoding: str = "utf-8") -> Optional[str]:  # type: ignore[misc]
        try:
            return path.read_text(encoding=encoding)
        except OSError:
            return None

    def move_to_trash(path: Path) -> bool:  # type: ignore[misc]
        try:
            import send2trash
            send2trash.send2trash(str(path))
            return True
        except Exception:
            return False


class FileService:
    """Manages Markdown file lifecycle operations.

    Parameters
    ----------
    config:
        The application-wide :class:`AppConfig` singleton.
    """

    def __init__(self, config: "AppConfig") -> None:
        self.config = config

    # ------------------------------------------------------------------
    # Create / Open / Save
    # ------------------------------------------------------------------

    def create_file(
        self,
        name: str,
        location: Path,
        template_content: str = "",
    ) -> tuple[bool, str, Optional[Path]]:
        """Create a new Markdown file.

        Parameters
        ----------
        name:
            Filename (with or without ``.md`` extension).
        location:
            Directory in which to create the file.
        template_content:
            Initial text content written to the file.

        Returns
        -------
        tuple[bool, str, Optional[Path]]
            ``(True, "", path)`` on success;
            ``(False, error_message, None)`` on failure.
        """
        name = name.strip()
        filename = ensure_md_extension(name)

        valid, reason = validate_filename(filename)
        if not valid:
            return False, reason, None

        file_path = location / filename
        if file_path.exists():
            return False, f"A file named '{filename}' already exists in this folder.", None

        success = atomic_write(file_path, template_content)
        if not success:
            return False, "Failed to write file to disk.", None

        # Track in recent files
        workspace = self._guess_workspace(file_path)
        self.config.add_recent_file(str(file_path), filename, workspace)
        self.config.save()

        logger.info("Created file: %s", file_path)
        return True, "", file_path

    def open_file(
        self,
        path: Path,
    ) -> tuple[bool, str, Optional["Document"]]:
        """Load a Markdown file from disk.

        Parameters
        ----------
        path:
            Path to the ``.md`` file.

        Returns
        -------
        tuple[bool, str, Optional[Document]]
            ``(True, "", document)`` on success;
            ``(False, error_message, None)`` on failure.
        """
        if not path.exists():
            return False, f"File not found: {path}", None
        if not path.is_file():
            return False, f"Path is not a file: {path}", None

        content = safe_read(path)
        if content is None:
            return False, "Failed to read file from disk.", None

        # Build Document – fall back to a simple dict-like proxy if model missing
        document = self._build_document(path, content)

        # Track in recent files
        workspace = self._guess_workspace(path)
        self.config.add_recent_file(str(path), path.name, workspace)
        self.config.save()

        logger.info("Opened file: %s", path)
        return True, "", document

    def save_file(self, document: "Document") -> tuple[bool, str]:
        """Write *document* back to disk atomically.

        Parameters
        ----------
        document:
            A :class:`~app.models.document.Document` instance.  Must expose
            ``path`` and ``content`` attributes.

        Returns
        -------
        tuple[bool, str]
            ``(True, "")`` on success, ``(False, error_message)`` on failure.
        """
        try:
            file_path: Path = document.path
            content: str = document.content
        except AttributeError as exc:
            return False, f"Invalid document object: {exc}"

        success = atomic_write(file_path, content)
        if not success:
            return False, "Atomic write failed – check disk space and permissions."

        # Keep document state up-to-date
        try:
            document.is_modified = False
        except AttributeError:
            pass

        # Refresh recent-files timestamp
        workspace = self._guess_workspace(file_path)
        self.config.add_recent_file(str(file_path), file_path.name, workspace)
        self.config.save()

        logger.info("Saved file: %s", file_path)
        return True, ""

    # ------------------------------------------------------------------
    # Rename / Delete / Duplicate / Move
    # ------------------------------------------------------------------

    def rename_file(
        self,
        path: Path,
        new_name: str,
    ) -> tuple[bool, str, Optional[Path]]:
        """Rename a file on disk.

        Parameters
        ----------
        path:
            Current file path.
        new_name:
            New filename (with or without ``.md`` extension).

        Returns
        -------
        tuple[bool, str, Optional[Path]]
            ``(True, "", new_path)`` on success;
            ``(False, error_message, None)`` on failure.
        """
        new_name = new_name.strip()
        new_filename = ensure_md_extension(new_name)

        valid, reason = validate_filename(new_filename)
        if not valid:
            return False, reason, None

        new_path = path.parent / new_filename
        if new_path.exists():
            return False, f"A file named '{new_filename}' already exists.", None

        try:
            path.rename(new_path)
        except OSError as exc:
            logger.error("rename_file %s -> %s: %s", path, new_path, exc)
            return False, f"Rename failed: {exc}", None

        logger.info("Renamed %s -> %s", path, new_path)
        return True, "", new_path

    def delete_file(self, path: Path, use_trash: bool = True) -> tuple[bool, str]:
        """Delete or trash a file.

        Parameters
        ----------
        path:
            File to delete.
        use_trash:
            When ``True`` (default) the file is moved to the system Recycle Bin
            rather than permanently deleted.

        Returns
        -------
        tuple[bool, str]
            ``(True, "")`` on success, ``(False, error_message)`` on failure.
        """
        if not path.exists():
            return False, f"File not found: {path}"

        if use_trash:
            success = move_to_trash(path)
            if not success:
                return False, "Could not move file to Recycle Bin."
        else:
            try:
                path.unlink()
            except OSError as exc:
                logger.error("delete_file %s: %s", path, exc)
                return False, f"Could not delete file: {exc}"

        logger.info("Deleted file (trash=%s): %s", use_trash, path)
        return True, ""

    def duplicate_file(
        self,
        path: Path,
    ) -> tuple[bool, str, Optional[Path]]:
        """Create a copy of *path* in the same directory.

        The copy is named ``<stem> (Copy).md`` (or numerically incremented
        variants to avoid collisions).

        Returns
        -------
        tuple[bool, str, Optional[Path]]
            ``(True, "", copy_path)`` on success;
            ``(False, error_message, None)`` on failure.
        """
        if not path.exists():
            return False, f"File not found: {path}", None

        copy_path = self._unique_copy_path(path)
        try:
            shutil.copy2(str(path), str(copy_path))
        except OSError as exc:
            logger.error("duplicate_file %s: %s", path, exc)
            return False, f"Could not duplicate file: {exc}", None

        logger.info("Duplicated %s -> %s", path, copy_path)
        return True, "", copy_path

    def move_file(
        self,
        path: Path,
        destination: Path,
    ) -> tuple[bool, str, Optional[Path]]:
        """Move *path* into the *destination* directory.

        Parameters
        ----------
        path:
            Source file.
        destination:
            Target directory (not full target file path).

        Returns
        -------
        tuple[bool, str, Optional[Path]]
            ``(True, "", new_path)`` on success;
            ``(False, error_message, None)`` on failure.
        """
        if not path.exists():
            return False, f"File not found: {path}", None
        if not destination.is_dir():
            return False, f"Destination is not a directory: {destination}", None

        new_path = destination / path.name
        if new_path.exists():
            return False, f"A file named '{path.name}' already exists in the destination.", None

        try:
            shutil.move(str(path), str(new_path))
        except OSError as exc:
            logger.error("move_file %s -> %s: %s", path, destination, exc)
            return False, f"Could not move file: {exc}", None

        logger.info("Moved %s -> %s", path, new_path)
        return True, "", new_path

    # ------------------------------------------------------------------
    # Metadata
    # ------------------------------------------------------------------

    def get_file_info(self, path: Path) -> dict:
        """Return basic metadata for a file.

        Returns
        -------
        dict
            Keys: ``name``, ``path``, ``size_bytes``, ``size_str``,
            ``modified`` (datetime), ``created`` (datetime).
        """
        info: dict = {
            "name": path.name,
            "path": path,
            "size_bytes": 0,
            "size_str": "0 B",
            "modified": None,
            "created": None,
        }
        try:
            stat = path.stat()
            info["size_bytes"] = stat.st_size
            info["size_str"] = _format_bytes(stat.st_size)
            import datetime
            info["modified"] = datetime.datetime.fromtimestamp(stat.st_mtime)
            info["created"] = datetime.datetime.fromtimestamp(stat.st_ctime)
        except OSError as exc:
            logger.warning("get_file_info %s: %s", path, exc)
        return info

    # ------------------------------------------------------------------
    # Favourites
    # ------------------------------------------------------------------

    def add_to_favorites(self, path: Path) -> None:
        """Add *path* to the favourites list."""
        favs = self._load_favorites()
        path_str = str(path)
        if path_str not in favs:
            favs.append(path_str)
            self._save_favorites(favs)
            logger.debug("Added to favourites: %s", path)

    def remove_from_favorites(self, path: Path) -> None:
        """Remove *path* from the favourites list."""
        favs = self._load_favorites()
        path_str = str(path)
        if path_str in favs:
            favs.remove(path_str)
            self._save_favorites(favs)
            logger.debug("Removed from favourites: %s", path)

    def get_favorites(self) -> list[Path]:
        """Return the list of favourited file paths."""
        return [Path(p) for p in self._load_favorites()]

    def is_favorite(self, path: Path) -> bool:
        """Return ``True`` when *path* is in the favourites list."""
        return str(path) in self._load_favorites()

    # ------------------------------------------------------------------
    # Shell integration
    # ------------------------------------------------------------------

    def copy_path_to_clipboard(self, path: Path) -> None:
        """Copy the full file path string to the system clipboard."""
        try:
            from PySide6.QtGui import QGuiApplication
            clipboard = QGuiApplication.clipboard()
            if clipboard:
                clipboard.setText(str(path))
        except Exception as exc:
            logger.error("copy_path_to_clipboard %s: %s", path, exc)

    def reveal_in_explorer(self, path: Path) -> None:
        """Open Windows Explorer with *path* selected."""
        try:
            if path.is_file():
                # /select highlights the file in its parent folder
                subprocess.Popen(["explorer", "/select,", str(path)])
            else:
                subprocess.Popen(["explorer", str(path)])
        except OSError as exc:
            logger.error("reveal_in_explorer %s: %s", path, exc)

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _guess_workspace(self, path: Path) -> str:
        """Return the workspace path string for a given file, best-effort."""
        last = self.config.get_last_workspace()
        if last and str(path).startswith(last):
            return last
        return str(path.parent)

    def _build_document(self, path: Path, content: str):
        """Construct a Document from path + content, with fallback."""
        if Document is not None:
            try:
                return Document(path=path, content=content)
            except Exception:
                pass
        # Lightweight stand-in until model is available
        class _Doc:
            def __init__(self, p: Path, c: str):
                self.path = p
                self.content = c
                self.is_modified = False
        return _Doc(path, content)

    def _unique_copy_path(self, path: Path) -> Path:
        """Generate a non-colliding copy path for *path*."""
        stem = path.stem
        suffix = path.suffix
        parent = path.parent
        candidate = parent / f"{stem} (Copy){suffix}"
        counter = 2
        while candidate.exists():
            candidate = parent / f"{stem} (Copy {counter}){suffix}"
            counter += 1
        return candidate

    def _load_favorites(self) -> list[str]:
        return list(self.config._data.get("favorites", []))  # type: ignore[attr-defined]

    def _save_favorites(self, favs: list[str]) -> None:
        self.config._data["favorites"] = favs  # type: ignore[attr-defined]
        self.config.save()


def _format_bytes(num: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if num < 1024:
            return f"{num:.1f} {unit}" if unit != "B" else f"{num} B"
        num //= 1024  # type: ignore[assignment]
    return f"{num:.1f} TB"
