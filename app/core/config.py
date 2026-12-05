"""Application configuration management for Markdown Studio.

Provides a singleton ``AppConfig`` instance (``config``) that persists
user settings, recent workspaces, recent files, window geometry, editor
preferences, and general preferences to ``settings.json`` inside the
application data directory.

Usage::

    from app.core.config import config

    config.add_recent_workspace("/path/to/ws", "My Workspace")
    config.save()
"""

import datetime
import json
import logging
import os
import tempfile
from pathlib import Path
from typing import Any

from app.core.constants import MAX_RECENT_FILES, MAX_RECENT_WORKSPACES
from app.core.paths import get_settings_file

logger = logging.getLogger("markdown_studio.config")


# ---------------------------------------------------------------------------
# Default values
# ---------------------------------------------------------------------------

_DEFAULT_EDITOR_SETTINGS: dict[str, Any] = {
    "font_family": "Consolas",
    "font_size": 14,
    "tab_size": 4,
    "word_wrap": True,
    "line_numbers": True,
    "autosave_interval": 0,
}

_DEFAULT_GENERAL_SETTINGS: dict[str, Any] = {
    "restore_last_session": True,
    "confirm_before_delete": True,
    "unsaved_warnings": True,
}

_DEFAULT_WINDOW_STATE: dict[str, Any] = {
    "x": -1,          # -1 → let the OS centre the window
    "y": -1,
    "width": 1200,
    "height": 800,
    "maximized": False,
}


# ---------------------------------------------------------------------------
# AppConfig
# ---------------------------------------------------------------------------

class AppConfig:
    """Singleton application configuration backed by ``settings.json``."""

    def __init__(self) -> None:
        self._data: dict[str, Any] = {}
        self.load()

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------

    def load(self) -> None:
        """Load settings from disk.  Missing or corrupt files are handled gracefully."""
        settings_file = get_settings_file()
        if not settings_file.exists():
            logger.debug("Settings file not found – using defaults.")
            return

        try:
            text = settings_file.read_text(encoding="utf-8")
            self._data = json.loads(text)
            logger.debug("Settings loaded from %s", settings_file)
        except (json.JSONDecodeError, OSError) as exc:
            logger.warning("Could not load settings (%s) – using defaults.", exc)
            self._data = {}

    def save(self) -> None:
        """Atomically write the current configuration to ``settings.json``."""
        settings_file = get_settings_file()
        tmp_path: Path | None = None
        try:
            dir_ = settings_file.parent
            dir_.mkdir(parents=True, exist_ok=True)
            fd, tmp_str = tempfile.mkstemp(dir=str(dir_), suffix=".tmp")
            tmp_path = Path(tmp_str)
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                json.dump(self._data, fh, indent=2, ensure_ascii=False)
            tmp_path.replace(settings_file)
            logger.debug("Settings saved to %s", settings_file)
        except OSError as exc:
            logger.error("Failed to save settings: %s", exc)
            if tmp_path and tmp_path.exists():
                try:
                    tmp_path.unlink()
                except OSError:
                    pass

    # ------------------------------------------------------------------
    # Recent workspaces
    # ------------------------------------------------------------------

    def get_recent_workspaces(self) -> list[dict]:
        """Return the list of recent workspaces (each has path, name, last_opened)."""
        return list(self._data.get("recent_workspaces", []))

    def add_recent_workspace(self, path: str, name: str) -> None:
        """Prepend a workspace to the recent list, deduplicating by path."""
        workspaces: list[dict] = self.get_recent_workspaces()
        pinned = any(w.get("path") == path and w.get("pinned") for w in workspaces)
        # Remove any existing entry with the same path
        workspaces = [w for w in workspaces if w.get("path") != path]
        entry = {
            "path": path,
            "name": name,
            "last_opened": datetime.datetime.now().isoformat(),
            "pinned": pinned,
        }
        workspaces.insert(0, entry)
        self._data["recent_workspaces"] = sorted(workspaces, key=lambda w: not w.get("pinned", False))[:MAX_RECENT_WORKSPACES]

    def remove_recent_workspace(self, path: str) -> None:
        """Remove the workspace with the given path from the recent list."""
        workspaces = self.get_recent_workspaces()
        self._data["recent_workspaces"] = [
            w for w in workspaces if w.get("path") != path
        ]

    def get_last_workspace(self) -> str | None:
        """Return the path of the last opened workspace, or ``None``."""
        return self._data.get("last_workspace")

    def set_last_workspace(self, path: str) -> None:
        """Persist the path of the most recently opened workspace."""
        self._data["last_workspace"] = path

    # ------------------------------------------------------------------
    # Recent files
    # ------------------------------------------------------------------

    def get_recent_files(self) -> list[dict]:
        """Return the list of recent files (each has path, name, workspace, last_opened)."""
        return list(self._data.get("recent_files", []))

    def add_recent_file(self, path: str, name: str, workspace: str) -> None:
        """Prepend a file to the recent list, deduplicating by path."""
        files: list[dict] = self.get_recent_files()
        files = [f for f in files if f.get("path") != path]
        entry = {
            "path": path,
            "name": name,
            "workspace": workspace,
            "last_opened": datetime.datetime.now().isoformat(),
        }
        files.insert(0, entry)
        self._data["recent_files"] = files[:MAX_RECENT_FILES]

    # ------------------------------------------------------------------
    # Window state
    # ------------------------------------------------------------------

    def get_window_state(self) -> dict:
        """Return window geometry with sensible defaults (1200×800, OS-centred)."""
        stored = self._data.get("window_state", {})
        result = dict(_DEFAULT_WINDOW_STATE)
        result.update(stored)
        return result

    def set_window_state(
        self,
        x: int,
        y: int,
        width: int,
        height: int,
        maximized: bool,
    ) -> None:
        """Persist the current window geometry."""
        self._data["window_state"] = {
            "x": x,
            "y": y,
            "width": width,
            "height": height,
            "maximized": maximized,
        }

    # ------------------------------------------------------------------
    # Editor settings
    # ------------------------------------------------------------------

    def get_editor_settings(self) -> dict:
        """Return editor settings with defaults filled in for missing keys."""
        stored = self._data.get("editor_settings", {})
        result = dict(_DEFAULT_EDITOR_SETTINGS)
        result.update(stored)
        return result

    def set_editor_settings(self, settings: dict) -> None:
        """Merge *settings* into the stored editor settings."""
        current = self.get_editor_settings()
        current.update(settings)
        self._data["editor_settings"] = current

    # ------------------------------------------------------------------
    # General settings
    # ------------------------------------------------------------------

    def get_general_settings(self) -> dict:
        """Return general settings with defaults filled in for missing keys."""
        stored = self._data.get("general_settings", {})
        result = dict(_DEFAULT_GENERAL_SETTINGS)
        result.update(stored)
        return result

    def set_general_settings(self, settings: dict) -> None:
        """Merge *settings* into the stored general settings."""
        current = self.get_general_settings()
        current.update(settings)
        self._data["general_settings"] = current

    # ------------------------------------------------------------------
    # Generic accessors
    # ------------------------------------------------------------------

    def get(self, key: str, default: Any = None) -> Any:
        """Return the value for *key*, or *default* if not set."""
        return self._data.get(key, default)

    def set(self, key: str, value: Any) -> None:
        """Store *value* under *key*."""
        self._data[key] = value


# ---------------------------------------------------------------------------
# Module-level singleton
# ---------------------------------------------------------------------------

config = AppConfig()
