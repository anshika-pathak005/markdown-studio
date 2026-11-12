"""CategoryCard component for Markdown Studio.

A clickable dark card that represents a workspace category (top-level folder).
"""

from pathlib import Path

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QCursor, QFont
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QSizePolicy,
    QVBoxLayout,
)

from app.core.constants import (
    COLOR_ACCENT_BLUE,
    COLOR_BG_CARD,
    COLOR_BG_SECONDARY,
    COLOR_BORDER,
    COLOR_TEXT_MUTED,
    COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY,
)

# Map category names to representative icons
_CATEGORY_ICONS: dict[str, str] = {
    "Project Notes": "📁",
    "Development": "</>",
    "Learning": "📖",
    "Personal": "📝",
}
_DEFAULT_ICON = "📁"


class CategoryCard(QFrame):
    """Dark card widget representing a category folder.

    Signals
    -------
    clicked(Path)
        Emitted when the user clicks the card, carrying the folder path.
    """

    clicked = Signal(Path)

    def __init__(
        self,
        folder_path: Path,
        file_count: int,
        icon_char: str = "",
        parent=None,
    ):
        super().__init__(parent)
        self.folder_path = folder_path
        self.file_count = file_count
        self._icon_char = icon_char or _CATEGORY_ICONS.get(
            folder_path.name, _DEFAULT_ICON
        )

        self._normal_style = (
            f"QFrame {{"
            f"  background-color: {COLOR_BG_CARD};"
            f"  border: 1px solid {COLOR_BORDER};"
            f"  border-radius: 8px;"
            f"}}"
        )
        self._hover_style = (
            f"QFrame {{"
            f"  background-color: #1C2128;"
            f"  border: 1px solid {COLOR_ACCENT_BLUE};"
            f"  border-radius: 8px;"
            f"}}"
        )

        self.setStyleSheet(self._normal_style)
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setMinimumHeight(110)

        self._build_ui()

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(6)

        # Icon label
        icon_label = QLabel(self._icon_char)
        icon_font = QFont()
        icon_font.setPointSize(26)
        icon_label.setFont(icon_font)
        icon_label.setStyleSheet(f"color: {COLOR_TEXT_SECONDARY}; border: none; background: transparent;")

        # Folder name
        name_label = QLabel(self.folder_path.name)
        name_font = QFont()
        name_font.setPointSize(14)
        name_font.setBold(True)
        name_label.setFont(name_font)
        name_label.setStyleSheet(
            f"color: {COLOR_TEXT_PRIMARY}; border: none; background: transparent;"
        )

        # File count
        count_text = f"{self.file_count} file{'s' if self.file_count != 1 else ''}"
        count_label = QLabel(count_text)
        count_font = QFont()
        count_font.setPointSize(11)
        count_label.setFont(count_font)
        count_label.setStyleSheet(
            f"color: {COLOR_TEXT_MUTED}; border: none; background: transparent;"
        )

        layout.addWidget(icon_label)
        layout.addWidget(name_label)
        layout.addWidget(count_label)
        layout.addStretch()

    # ------------------------------------------------------------------
    # Mouse events
    # ------------------------------------------------------------------

    def mousePressEvent(self, event) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.folder_path)
        super().mousePressEvent(event)

    def enterEvent(self, event) -> None:  # noqa: N802
        self.setStyleSheet(self._hover_style)
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:  # noqa: N802
        self.setStyleSheet(self._normal_style)
        super().leaveEvent(event)
