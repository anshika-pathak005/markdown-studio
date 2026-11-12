"""Centralised logging configuration for Markdown Studio.

Configures a root logger named ``"markdown_studio"`` with:

* A rotating file handler that writes to ``<AppData>/Markdown Studio/app.log``
  at INFO level (and above).
* A stream handler that writes to the console at DEBUG level.

Usage::

    from app.utils.logger import get_logger

    logger = get_logger(__name__)
    logger.debug("hello from %s", __name__)
"""

import logging
import logging.handlers
from pathlib import Path

from app.core.paths import get_app_data_dir

# ---------------------------------------------------------------------------
# Module-level setup – runs once when the module is first imported
# ---------------------------------------------------------------------------

_LOG_FORMAT = "%(asctime)s  %(levelname)-8s  %(name)s  %(message)s"
_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

_root_logger = logging.getLogger("markdown_studio")

if not _root_logger.handlers:
    _root_logger.setLevel(logging.DEBUG)

    # --- File handler (INFO+, rotating, 5 MB × 3 backups) ---
    _log_file: Path = get_app_data_dir() / "app.log"
    _file_handler = logging.handlers.RotatingFileHandler(
        str(_log_file),
        maxBytes=5 * 1024 * 1024,
        backupCount=3,
        encoding="utf-8",
    )
    _file_handler.setLevel(logging.INFO)
    _file_handler.setFormatter(logging.Formatter(_LOG_FORMAT, datefmt=_DATE_FORMAT))
    _root_logger.addHandler(_file_handler)

    # --- Console handler (DEBUG+) ---
    _console_handler = logging.StreamHandler()
    _console_handler.setLevel(logging.DEBUG)
    _console_handler.setFormatter(logging.Formatter(_LOG_FORMAT, datefmt=_DATE_FORMAT))
    _root_logger.addHandler(_console_handler)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def get_logger(name: str) -> logging.Logger:
    """Return a child logger of ``markdown_studio`` for *name*.

    Parameters
    ----------
    name:
        Typically ``__name__`` of the calling module, e.g.
        ``"app.models.document"``.

    Returns
    -------
    logging.Logger
        A logger that inherits handlers and level from the root
        ``"markdown_studio"`` logger.
    """
    if name.startswith("markdown_studio"):
        return logging.getLogger(name)
    return logging.getLogger(f"markdown_studio.{name}")
