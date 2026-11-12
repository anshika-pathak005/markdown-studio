"""FileListItem component for Markdown Studio.

A single row in a file/folder listing.  Shows icon, name, modification date,
and a "..." button that opens a context menu.
"""

from pathlib import Path

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QCursor, QFont
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QMenu,
    QPushButton,
    QSizePolicy,
    QWidget,
)

from app.core.constants import (
    COLOR_BG_CARD,
    COLOR_BORDER,
    COLOR_TEXT_MUTED,
    COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY,
)
from app.models.file_item import FileItem


class FileListItem(QWidget):
    """A single row representing a file or directory entry.

    Signals
    -------
    file_clicked(Path)
        Emitted when a *file* row is left-clicked.
    folder_clicked(Path)
        Emitted when a *folder* row is left-clicked.
    action_requested(Path, str)
        Emitted when the user selects an action from the context menu.
        The ``str`` argument is one of: ``"open"``, ``"rename"``,
        ``"duplicate"``, ``"move"``, ``"copy_path"``, ``"reveal"``,
        ``"favorite"``, ``"delete"``.
    """

    file_clicked = Signal(Path)
    folder_clicked = Signal(Path)
    action_requested = Signal(Path, str)

    def __init__(self, file_item: FileItem, parent=None):
        super().__init__(parent)
        self._item = file_item

        self.setFixedHeight(44)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))

        # Base / hover stylesheet (bottom border separator)
        self._base_style = (
            f"FileListItem {{"
            f"  background-color: transparent;"
            f"  border-bottom: 1px solid {COLOR_BORDER};"
            f"}}"
        )
        self._hover_style = (
            f"FileListItem {{"
            f"  background-color: {COLOR_BG_CARD};"
            f"  border-bottom: 1px solid {COLOR_BORDER};"
            f"}}"
        )
        self.setStyleSheet(self._base_style)

        self._build_ui()

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------

    def _build_ui(self) -> None:
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 0, 8, 0)
        layout.setSpacing(10)

        # Icon
        icon_text = "📁" if self._item.is_directory else "📄"
        icon_label = QLabel(icon_text)
        icon_label.setFixedWidth(24)
        icon_label.setStyleSheet("background: transparent; border: none;")
        layout.addWidget(icon_label)

        # Name
        name_label = QLabel(self._item.name)
        name_font = QFont()
        name_font.setPointSize(12)
        name_label.setFont(name_font)
        name_label.setStyleSheet(
            f"color: {COLOR_TEXT_PRIMARY}; background: transparent; border: none;"
        )
        name_label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        layout.addWidget(name_label)

        # Spacer is handled by name_label's expanding policy

        # Modified date
        date_label = QLabel(self._format_date())
        date_font = QFont()
        date_font.setPointSize(11)
        date_label.setFont(date_font)
        date_label.setStyleSheet(
            f"color: {COLOR_TEXT_SECONDARY}; background: transparent; border: none;"
        )
        date_label.setFixedWidth(110)
        date_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        layout.addWidget(date_label)

        # "..." context-menu button
        menu_btn = QPushButton("···")
        menu_btn.setFixedSize(28, 28)
        menu_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        menu_btn.setStyleSheet(
            f"""
            QPushButton {{
                color: {COLOR_TEXT_MUTED};
                background: transparent;
                border: none;
                font-size: 16px;
                border-radius: 4px;
            }}
            QPushButton:hover {{
                color: {COLOR_TEXT_PRIMARY};
                background-color: #30363D;
            }}
            """
        )
        menu_btn.clicked.connect(lambda: self.show_context_menu(menu_btn.mapToGlobal(menu_btn.rect().bottomLeft())))
        layout.addWidget(menu_btn)

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _format_date(self) -> str:
        """Return the modification date formatted as 'Nov 11, 2026'."""
        dt = self._item.modified_at
        if dt is None:
            return ""
        return dt.strftime("%b %d, %Y")

    # ------------------------------------------------------------------
    # Context menu
    # ------------------------------------------------------------------

    def show_context_menu(self, pos) -> None:
        """Display a context menu at *pos* (global coordinates)."""
        menu = QMenu(self)
        menu.setStyleSheet(
            f"""
            QMenu {{
                background-color: #161B22;
                border: 1px solid {COLOR_BORDER};
                color: {COLOR_TEXT_PRIMARY};
                border-radius: 6px;
                padding: 4px;
            }}
            QMenu::item {{
                padding: 6px 20px 6px 10px;
                border-radius: 4px;
            }}
            QMenu::item:selected {{
                background-color: #21262D;
            }}
            QMenu::separator {{
                height: 1px;
                background: {COLOR_BORDER};
                margin: 4px 0;
            }}
            """
        )

        actions = [
            ("Open",              "open"),
            ("Rename",            "rename"),
            ("Duplicate",         "duplicate"),
            ("Move",              "move"),
            ("Copy Path",         "copy_path"),
            ("Reveal in Explorer","reveal"),
            ("Add to Favorites",  "favorite"),
        ]
        for label, key in actions:
            act = menu.addAction(label)
            act.triggered.connect(
                lambda checked=False, k=key: self.action_requested.emit(self._item.path, k)
            )

        menu.addSeparator()
        delete_act = menu.addAction("Delete")
        delete_act.setStyleSheet("color: #DA3633;")
        delete_act.triggered.connect(
            lambda: self.action_requested.emit(self._item.path, "delete")
        )

        menu.exec(pos)

    # ------------------------------------------------------------------
    # Mouse events
    # ------------------------------------------------------------------

    def mousePressEvent(self, event) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            if self._item.is_directory:
                self.folder_clicked.emit(self._item.path)
            else:
                self.file_clicked.emit(self._item.path)
        super().mousePressEvent(event)

    def enterEvent(self, event) -> None:  # noqa: N802
        self.setStyleSheet(self._hover_style)
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:  # noqa: N802
        self.setStyleSheet(self._base_style)
        super().leaveEvent(event)
