"""Theme module for Markdown Studio.

Provides stylesheet generation, palette configuration, and helper
functions for styling individual widgets with the GitHub Dark theme.
"""

from __future__ import annotations

import os
from pathlib import Path

from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import QApplication, QPushButton

# ---------------------------------------------------------------------------
# Color constants (matches app/core/constants.py)
# ---------------------------------------------------------------------------

COLOR_BG_MAIN = "#0D1117"
COLOR_BG_SIDEBAR = "#010409"
COLOR_BG_CARD = "#161B22"
COLOR_BG_SECONDARY = "#21262D"
COLOR_BORDER = "#30363D"
COLOR_TEXT_PRIMARY = "#E6EDF3"
COLOR_TEXT_SECONDARY = "#8B949E"
COLOR_ACCENT_BLUE = "#4493F8"
COLOR_ACCENT_GREEN = "#238636"
COLOR_ACCENT_GREEN_HOVER = "#2EA043"
COLOR_TEXT_MUTED = "#6E7681"
COLOR_DANGER = "#DA3633"
COLOR_WARNING = "#D29922"
COLOR_EDITING = "#E3A44C"

# ---------------------------------------------------------------------------
# QSS loading
# ---------------------------------------------------------------------------

_QSS_PATH = Path(__file__).parent / "github_dark.qss"


def _load_qss() -> str:
    """Load the GitHub Dark QSS stylesheet from disk."""
    try:
        return _QSS_PATH.read_text(encoding="utf-8")
    except (OSError, FileNotFoundError) as exc:
        import logging
        logging.getLogger("markdown_studio.theme").warning(
            "Could not load github_dark.qss: %s", exc
        )
        return _fallback_qss()


def _fallback_qss() -> str:
    """Minimal inline stylesheet used when the QSS file cannot be read."""
    return f"""
        QWidget {{
            background-color: {COLOR_BG_MAIN};
            color: {COLOR_TEXT_PRIMARY};
            font-family: "Segoe UI", sans-serif;
            font-size: 13px;
        }}
        QPushButton {{
            background-color: {COLOR_BG_SECONDARY};
            border: 1px solid {COLOR_BORDER};
            border-radius: 6px;
            padding: 6px 16px;
            color: {COLOR_TEXT_PRIMARY};
        }}
        QPushButton:hover {{
            background-color: {COLOR_BORDER};
        }}
    """


def get_app_stylesheet() -> str:
    """Return the complete application QSS stylesheet as a string."""
    return _load_qss()


# ---------------------------------------------------------------------------
# Card style helpers
# ---------------------------------------------------------------------------

def get_card_style(hover: bool = False) -> str:
    """Return an inline ``setStyleSheet`` string for a category/file card.

    Args:
        hover: When ``True`` returns the highlighted hover style.

    Returns:
        CSS-like inline style string suitable for ``widget.setStyleSheet()``.
    """
    if hover:
        return (
            f"background-color: {COLOR_BG_SECONDARY};"
            f"border: 1px solid {COLOR_ACCENT_BLUE};"
            "border-radius: 8px;"
        )
    return (
        f"background-color: {COLOR_BG_CARD};"
        f"border: 1px solid {COLOR_BORDER};"
        "border-radius: 8px;"
    )


# ---------------------------------------------------------------------------
# Dark QPalette
# ---------------------------------------------------------------------------

def _build_dark_palette() -> QPalette:
    """Return a QPalette configured for the GitHub Dark theme."""
    p = QPalette()

    def c(hex_color: str) -> QColor:
        return QColor(hex_color)

    # Window / general backgrounds
    p.setColor(QPalette.ColorRole.Window, c(COLOR_BG_MAIN))
    p.setColor(QPalette.ColorRole.WindowText, c(COLOR_TEXT_PRIMARY))
    p.setColor(QPalette.ColorRole.Base, c(COLOR_BG_MAIN))
    p.setColor(QPalette.ColorRole.AlternateBase, c(COLOR_BG_SECONDARY))

    # Text
    p.setColor(QPalette.ColorRole.Text, c(COLOR_TEXT_PRIMARY))
    p.setColor(QPalette.ColorRole.PlaceholderText, c(COLOR_TEXT_MUTED))
    p.setColor(QPalette.ColorRole.BrightText, c("#FFFFFF"))

    # Buttons
    p.setColor(QPalette.ColorRole.Button, c(COLOR_BG_SECONDARY))
    p.setColor(QPalette.ColorRole.ButtonText, c(COLOR_TEXT_PRIMARY))

    # Highlights / selections
    p.setColor(QPalette.ColorRole.Highlight, c("#1F6FEB"))
    p.setColor(QPalette.ColorRole.HighlightedText, c("#FFFFFF"))

    # Links
    p.setColor(QPalette.ColorRole.Link, c(COLOR_ACCENT_BLUE))
    p.setColor(QPalette.ColorRole.LinkVisited, c(COLOR_ACCENT_BLUE))

    # Tooltips
    p.setColor(QPalette.ColorRole.ToolTipBase, c(COLOR_BG_SECONDARY))
    p.setColor(QPalette.ColorRole.ToolTipText, c(COLOR_TEXT_PRIMARY))

    # Disabled state
    p.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.WindowText, c(COLOR_TEXT_MUTED))
    p.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Text, c(COLOR_TEXT_MUTED))
    p.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.ButtonText, c(COLOR_TEXT_MUTED))
    p.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Button, c(COLOR_BG_CARD))

    # Mid / shadow tones
    p.setColor(QPalette.ColorRole.Mid, c(COLOR_BG_SECONDARY))
    p.setColor(QPalette.ColorRole.Midlight, c(COLOR_BORDER))
    p.setColor(QPalette.ColorRole.Dark, c(COLOR_BG_SIDEBAR))
    p.setColor(QPalette.ColorRole.Shadow, c("#000000"))

    return p


# ---------------------------------------------------------------------------
# Public entry-point
# ---------------------------------------------------------------------------

def apply_theme(app: QApplication) -> None:
    """Apply the GitHub Dark theme palette and stylesheet to *app*.

    Call this once during application initialisation, before showing any
    windows.

    Args:
        app: The ``QApplication`` instance to style.
    """
    # Apply the dark QPalette first so native widgets also look dark
    app.setPalette(_build_dark_palette())
    # Apply the full QSS stylesheet
    app.setStyleSheet(get_app_stylesheet())


# ---------------------------------------------------------------------------
# Widget-level helpers
# ---------------------------------------------------------------------------

def style_primary_button(btn: QPushButton, color: str = "green") -> None:
    """Style *btn* as a primary (filled) action button.

    Args:
        btn: The button to style.
        color: ``'green'`` (default, for create/save actions) or ``'blue'``
               (for open/link actions).
    """
    if color == "blue":
        btn.setProperty("class", "blue")
    else:
        btn.setProperty("class", "primary")
    # Force the style engine to re-evaluate the property
    btn.style().unpolish(btn)
    btn.style().polish(btn)


def style_secondary_button(btn: QPushButton) -> None:
    """Style *btn* as a secondary (outlined) button."""
    btn.setProperty("class", "secondary")
    btn.style().unpolish(btn)
    btn.style().polish(btn)


def style_ghost_button(btn: QPushButton) -> None:
    """Style *btn* as a ghost (text-only, no border) button."""
    btn.setProperty("class", "ghost")
    btn.style().unpolish(btn)
    btn.style().polish(btn)


def style_input(widget) -> None:  # QLineEdit | QComboBox
    """Apply standard dark input styling to *widget*.

    Works for any input widget that accepts ``setStyleSheet`` (``QLineEdit``,
    ``QComboBox``, ``QSpinBox``, etc.).  The global QSS already handles these
    generically; this helper can be used to override or complement the global
    rules when a widget lives inside a dialog that resets styles.
    """
    widget.setStyleSheet(
        f"""
        background-color: {COLOR_BG_MAIN};
        color: {COLOR_TEXT_PRIMARY};
        border: 1px solid {COLOR_BORDER};
        border-radius: 6px;
        padding: 6px 10px;
        font-size: 13px;
        min-height: 32px;
        selection-background-color: #1F6FEB;
        selection-color: #FFFFFF;
        """
    )
