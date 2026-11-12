"""Application path resolution for Markdown Studio.

This module centralises all path lookups so every part of the application
gets the same directories without hard-coding anything.

The AppData directory is created automatically on import so callers never
need to worry about it not existing.
"""

import os
from pathlib import Path


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _build_app_data_dir() -> Path:
    """Return the platform AppData directory for Markdown Studio."""
    base = os.environ.get("APPDATA", str(Path.home() / "AppData" / "Roaming"))
    return Path(base) / "Markdown Studio"


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def get_app_data_dir() -> Path:
    """Return (and guarantee the existence of) the application data directory."""
    return _APP_DATA_DIR


def get_settings_file() -> Path:
    """Return the path to ``settings.json``."""
    return _APP_DATA_DIR / "settings.json"


def get_workspaces_file() -> Path:
    """Return the path to ``workspaces.json``."""
    return _APP_DATA_DIR / "workspaces.json"


def get_recent_files_file() -> Path:
    """Return the path to ``recent_files.json``."""
    return _APP_DATA_DIR / "recent_files.json"


def get_default_workspace_base() -> Path:
    """Return the default base directory where new workspaces are created."""
    return Path.home() / "Documents" / "Markdown Studio"


# ---------------------------------------------------------------------------
# Module-level initialisation – create the AppData directory on import
# ---------------------------------------------------------------------------

_APP_DATA_DIR: Path = _build_app_data_dir()
_APP_DATA_DIR.mkdir(parents=True, exist_ok=True)
