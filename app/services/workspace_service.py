"""Workspace management service for Markdown Studio.

Handles creating, opening, switching, and querying workspaces.
Persists state via AppConfig.
"""

from __future__ import annotations

import datetime
from pathlib import Path
from typing import TYPE_CHECKING, Optional

from app.utils.logger import get_logger

if TYPE_CHECKING:
    from app.core.config import AppConfig

logger = get_logger(__name__)

# ---------------------------------------------------------------------------
# Lazy model import (core-foundation may still be writing these)
# ---------------------------------------------------------------------------
try:
    from app.models.workspace import Workspace
except ImportError:  # pragma: no cover
    from dataclasses import dataclass, field  # type: ignore[assignment]

    @dataclass  # type: ignore[no-redef]
    class Workspace:  # type: ignore[no-redef]
        """Minimal fallback Workspace dataclass."""
        name: str
        path: Path
        last_opened: Optional[datetime.datetime] = None

        @property
        def exists(self) -> bool:
            return self.path.exists()

        @property
        def display_name(self) -> str:
            return self.name or self.path.name


try:
    from app.core.constants import DEFAULT_CATEGORIES
except ImportError:
    DEFAULT_CATEGORIES = ["Project Notes", "Development", "Learning", "Personal"]


class WorkspaceService:
    """Manages workspace creation, opening, and switching.

    Parameters
    ----------
    config:
        The application-wide :class:`AppConfig` singleton.
    """

    def __init__(self, config: "AppConfig") -> None:
        self.config = config
        self.current_workspace: Optional[Workspace] = None

    # ------------------------------------------------------------------
    # Creation / Opening
    # ------------------------------------------------------------------

    def create_workspace(
        self,
        name: str,
        path: Path,
        create_default_categories: bool = True,
    ) -> tuple[bool, str]:
        """Create a new workspace directory on disk.

        Parameters
        ----------
        name:
            Human-readable workspace name.
        path:
            Target root directory for the workspace.
        create_default_categories:
            When ``True`` the default sub-category directories are also
            created inside *path*.

        Returns
        -------
        tuple[bool, str]
            ``(True, "")`` on success, ``(False, error_message)`` on failure.
        """
        name = name.strip()
        if not name:
            return False, "Workspace name cannot be empty."

        try:
            path.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            logger.error("create_workspace: cannot create directory %s: %s", path, exc)
            return False, f"Could not create workspace directory: {exc}"

        if create_default_categories:
            for category in DEFAULT_CATEGORIES:
                cat_path = path / category
                try:
                    cat_path.mkdir(exist_ok=True)
                except OSError as exc:
                    logger.warning("Could not create category '%s': %s", category, exc)

        workspace = Workspace(name=name, path=path, last_opened=datetime.datetime.now())
        self._persist_workspace(workspace)
        self.current_workspace = workspace
        logger.info("Created workspace '%s' at %s", name, path)
        return True, ""

    def open_workspace(self, path: Path) -> tuple[bool, str]:
        """Open an existing workspace directory.

        Parameters
        ----------
        path:
            Path to the workspace root.

        Returns
        -------
        tuple[bool, str]
            ``(True, "")`` on success, ``(False, error_message)`` on failure.
        """
        if not path.exists():
            return False, f"Workspace path does not exist: {path}"
        if not path.is_dir():
            return False, f"Path is not a directory: {path}"

        name = path.name  # derive name from folder name
        workspace = Workspace(name=name, path=path, last_opened=datetime.datetime.now())
        self._persist_workspace(workspace)
        self.current_workspace = workspace
        logger.info("Opened workspace '%s' at %s", name, path)
        return True, ""

    # ------------------------------------------------------------------
    # Session restoration
    # ------------------------------------------------------------------

    def restore_last_workspace(self) -> bool:
        """Try to reopen the last workspace recorded in config.

        Returns
        -------
        bool
            ``True`` when the workspace was successfully restored.
        """
        last_path_str = self.config.get_last_workspace()
        if not last_path_str:
            logger.debug("No last workspace recorded.")
            return False

        last_path = Path(last_path_str)
        success, error = self.open_workspace(last_path)
        if not success:
            logger.warning("Could not restore last workspace (%s): %s", last_path, error)
        return success

    # ------------------------------------------------------------------
    # Recent workspaces
    # ------------------------------------------------------------------

    def get_recent_workspaces(self) -> list[Workspace]:
        """Return recent workspaces from config, flagging missing ones.

        Missing workspaces are *included* in the list (with ``exists==False``)
        so the UI can decide whether to show a warning or remove them.

        Returns
        -------
        list[Workspace]
            Ordered from most-recently opened to least-recently opened.
        """
        raw: list[dict] = self.config.get_recent_workspaces()
        workspaces: list[Workspace] = []
        for entry in raw:
            path_str = entry.get("path", "")
            name = entry.get("name", Path(path_str).name if path_str else "Unknown")
            last_opened_str = entry.get("last_opened")
            last_opened: Optional[datetime.datetime] = None
            if last_opened_str:
                try:
                    last_opened = datetime.datetime.fromisoformat(last_opened_str)
                except ValueError:
                    pass
            ws = Workspace(name=name, path=Path(path_str), last_opened=last_opened)
            workspaces.append(ws)
        return workspaces

    def relocate_workspace(self, old_path: str, new_path: Path) -> bool:
        """Update a workspace entry in config to point to a new path.

        Parameters
        ----------
        old_path:
            The original path string as stored in config.
        new_path:
            The new directory path.

        Returns
        -------
        bool
            ``True`` when the entry was found and updated.
        """
        raw: list[dict] = self.config.get_recent_workspaces()
        found = False
        for entry in raw:
            if entry.get("path") == old_path:
                entry["path"] = str(new_path)
                entry["name"] = new_path.name
                found = True
                break

        if found:
            # Rebuild via config's internal data to keep it clean
            self.config._data["recent_workspaces"] = raw  # type: ignore[attr-defined]
            self.config.save()
            logger.info("Relocated workspace %s -> %s", old_path, new_path)
        else:
            logger.warning("relocate_workspace: '%s' not found in recent list.", old_path)
        return found

    def remove_from_recent(self, path: str) -> None:
        """Remove a workspace entry from the recent list.

        Parameters
        ----------
        path:
            The path string identifying the workspace to remove.
        """
        self.config.remove_recent_workspace(path)
        self.config.save()
        logger.debug("Removed workspace '%s' from recent list.", path)

    # ------------------------------------------------------------------
    # Switching
    # ------------------------------------------------------------------

    def switch_workspace(self, workspace: Workspace) -> bool:
        """Switch the active workspace to *workspace*.

        Parameters
        ----------
        workspace:
            The :class:`Workspace` to activate.

        Returns
        -------
        bool
            ``True`` when the switch succeeded.
        """
        success, error = self.open_workspace(workspace.path)
        if not success:
            logger.error("switch_workspace failed: %s", error)
        return success

    # ------------------------------------------------------------------
    # Statistics
    # ------------------------------------------------------------------

    def get_workspace_stats(self, workspace: Workspace) -> dict:
        """Collect basic statistics about *workspace*.

        Returns
        -------
        dict
            Keys: ``file_count`` (int), ``folder_count`` (int),
            ``total_size_bytes`` (int), ``total_size_str`` (str).
        """
        file_count = 0
        folder_count = 0
        total_bytes = 0

        try:
            from app.core.constants import MARKDOWN_EXTENSIONS
        except ImportError:
            MARKDOWN_EXTENSIONS = [".md", ".markdown", ".mdown", ".mkd", ".mkdn"]

        try:
            for item in workspace.path.rglob("*"):
                if item.is_dir():
                    folder_count += 1
                elif item.is_file() and item.suffix.lower() in MARKDOWN_EXTENSIONS:
                    file_count += 1
                    try:
                        total_bytes += item.stat().st_size
                    except OSError:
                        pass
        except OSError as exc:
            logger.error("get_workspace_stats failed: %s", exc)

        # Human-readable size
        total_size_str = _format_bytes(total_bytes)

        return {
            "file_count": file_count,
            "folder_count": folder_count,
            "total_size_bytes": total_bytes,
            "total_size_str": total_size_str,
        }

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _persist_workspace(self, workspace: Workspace) -> None:
        """Add workspace to config and persist."""
        self.config.add_recent_workspace(str(workspace.path), workspace.name)
        self.config.set_last_workspace(str(workspace.path))
        self.config.save()


def _format_bytes(num: int) -> str:
    """Return a human-readable file-size string."""
    for unit in ("B", "KB", "MB", "GB"):
        if num < 1024:
            return f"{num:.1f} {unit}" if unit != "B" else f"{num} B"
        num /= 1024  # type: ignore[assignment]
    return f"{num:.1f} TB"
