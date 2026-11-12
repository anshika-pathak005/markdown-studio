"""BreadcrumbWidget component for Markdown Studio.

Renders a navigation breadcrumb such as:
    ← My Workspace  >  Project Notes  >  Sub-folder
"""

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QCursor, QFont
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QWidget,
)

from app.core.constants import (
    COLOR_ACCENT_BLUE,
    COLOR_TEXT_MUTED,
    COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY,
)


class BreadcrumbWidget(QWidget):
    """Horizontal breadcrumb navigation bar.

    Signals
    -------
    navigate_requested(int)
        Emitted with the index of the crumb the user clicked.
    back_requested()
        Emitted when the back-arrow button is clicked.
    """

    navigate_requested = Signal(int)
    back_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._parts: list[tuple[str, object]] = []

        self.setStyleSheet("background: transparent;")
        self._layout = QHBoxLayout(self)
        self._layout.setContentsMargins(0, 0, 0, 0)
        self._layout.setSpacing(4)
        self._layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

        # Back button
        self._back_btn = QPushButton("←")
        self._back_btn.setFixedSize(28, 28)
        self._back_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self._back_btn.setToolTip("Go back")
        self._back_btn.setStyleSheet(
            f"""
            QPushButton {{
                color: {COLOR_TEXT_SECONDARY};
                background: transparent;
                border: none;
                font-size: 16px;
                border-radius: 4px;
            }}
            QPushButton:hover {{
                color: {COLOR_TEXT_PRIMARY};
                background-color: #21262D;
            }}
            """
        )
        self._back_btn.clicked.connect(self.back_requested)
        self._layout.addWidget(self._back_btn)

        # Crumb area – rebuilt on set_breadcrumb
        self._crumb_widgets: list[QWidget] = []

        self._layout.addStretch()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def set_breadcrumb(self, parts: list[tuple[str, object]]) -> None:
        """Rebuild the breadcrumb from *parts*.

        Parameters
        ----------
        parts:
            A list of ``(label, data)`` tuples.  *data* is any object the
            caller wants to associate (e.g. a ``Path`` or ``None``).
            The last segment is rendered as the current (non-clickable) page.
        """
        self._parts = list(parts)

        # Remove old crumb widgets
        for w in self._crumb_widgets:
            self._layout.removeWidget(w)
            w.deleteLater()
        self._crumb_widgets.clear()
        # Remove trailing stretch so we can re-add it at the end
        stretch_item = self._layout.takeAt(self._layout.count() - 1)

        for idx, (label, _data) in enumerate(self._parts):
            is_last = idx == len(self._parts) - 1

            if idx > 0:
                sep = QLabel(">")
                sep.setStyleSheet(
                    f"color: {COLOR_TEXT_MUTED}; background: transparent;"
                )
                sep_font = QFont()
                sep_font.setPointSize(11)
                sep.setFont(sep_font)
                self._layout.addWidget(sep)
                self._crumb_widgets.append(sep)

            if is_last:
                crumb = QLabel(label)
                crumb.setStyleSheet(
                    f"color: {COLOR_TEXT_PRIMARY}; background: transparent; font-weight: bold;"
                )
                crumb_font = QFont()
                crumb_font.setPointSize(11)
                crumb_font.setBold(True)
                crumb.setFont(crumb_font)
            else:
                crumb = QPushButton(label)
                crumb.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
                crumb.setStyleSheet(
                    f"""
                    QPushButton {{
                        color: {COLOR_TEXT_SECONDARY};
                        background: transparent;
                        border: none;
                        font-size: 11pt;
                        padding: 0;
                        margin: 0;
                        text-decoration: none;
                    }}
                    QPushButton:hover {{
                        color: {COLOR_ACCENT_BLUE};
                    }}
                    """
                )
                # Capture idx in closure
                crumb.clicked.connect(
                    lambda checked=False, i=idx: self.navigate_requested.emit(i)
                )

            crumb.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Preferred)
            self._layout.addWidget(crumb)
            self._crumb_widgets.append(crumb)

        # Restore trailing stretch
        self._layout.addStretch()
