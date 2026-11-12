"""Workspace model for Markdown Studio."""

import datetime
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from app.core.constants import MARKDOWN_EXTENSIONS
from app.utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class Workspace:
    """Represents a Markdown Studio workspace directory.

    A workspace is simply a root directory that contains category
    sub-directories, each of which holds Markdown files.
    """

    name: str
    path: Path
    last_opened: Optional[datetime.datetime] = None

    # ------------------------------------------------------------------
    # Properties
    # ------------------------------------------------------------------

    @property
    def exists(self) -> bool:
        """``True`` when the workspace directory exists on disk."""
        return self.path.exists()

    @property
    def display_name(self) -> str:
        """Human-readable name: falls back to the directory name when blank."""
        return self.name or self.path.name

    # ------------------------------------------------------------------
    # Serialisation
    # ------------------------------------------------------------------

    def to_dict(self) -> dict:
        """Serialise to a JSON-compatible dictionary."""
        return {
            "name": self.name,
            "path": str(self.path),
            "last_opened": (
                self.last_opened.isoformat() if self.last_opened is not None else None
            ),
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Workspace":
        """Deserialise from a dictionary produced by :meth:`to_dict`."""
        last_opened: Optional[datetime.datetime] = None
        raw = data.get("last_opened")
        if raw:
            try:
                last_opened = datetime.datetime.fromisoformat(raw)
            except (ValueError, TypeError) as exc:
                logger.warning("Could not parse last_opened %r: %s", raw, exc)

        return cls(
            name=data.get("name", ""),
            path=Path(data["path"]),
            last_opened=last_opened,
        )

    # ------------------------------------------------------------------
    # Directory helpers
    # ------------------------------------------------------------------

    def get_categories(self) -> list[Path]:
        """Return immediate sub-directories sorted by most-recently modified.

        Returns an empty list if the workspace does not exist or cannot be
        read.
        """
        if not self.exists:
            return []
        try:
            dirs = [p for p in self.path.iterdir() if p.is_dir() and not p.name.startswith(".")]
            return sorted(dirs, key=lambda p: p.stat().st_mtime, reverse=True)
        except OSError as exc:
            logger.error("get_categories failed for %s: %s", self.path, exc)
            return []

    def get_all_markdown_files(self) -> list[Path]:
        """Return all Markdown files inside the workspace (recursive).

        Files are sorted by most-recently modified first.
        """
        if not self.exists:
            return []
        try:
            files: list[Path] = []
            for ext in MARKDOWN_EXTENSIONS:
                files.extend(self.path.rglob(f"*{ext}"))
            # Deduplicate (rglob with different extensions may overlap on
            # case-insensitive filesystems) and sort
            seen: set[Path] = set()
            unique: list[Path] = []
            for f in files:
                resolved = f.resolve()
                if resolved not in seen:
                    seen.add(resolved)
                    unique.append(f)
            return sorted(unique, key=lambda p: p.stat().st_mtime, reverse=True)
        except OSError as exc:
            logger.error("get_all_markdown_files failed for %s: %s", self.path, exc)
            return []
