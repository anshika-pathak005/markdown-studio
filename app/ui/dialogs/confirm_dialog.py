"""Confirmation dialog matching the GitHub Dark theme."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
)
from app.core.constants import (
    COLOR_BG_CARD,
    COLOR_BG_MAIN,
    COLOR_BG_SECONDARY,
    COLOR_BORDER,
    COLOR_DANGER,
    COLOR_TEXT_MUTED,
    COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY,
)


class ConfirmDialog(QDialog):
    """Reusable confirmation dialog with dark styling and optional destructive button."""

    def __init__(
        self,
        title: str,
        message: str,
        detail: str = "",
        confirm_text: str = "Confirm",
        cancel_text: str = "Cancel",
        is_destructive: bool = False,
        parent=None,
    ):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setFixedWidth(460)
        self.setModal(True)

        self.setStyleSheet(f"""
            QDialog {{
                background-color: {COLOR_BG_CARD};
                border: 1px solid {COLOR_BORDER};
                border-radius: 8px;
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 20)
        layout.setSpacing(14)

        # Title
        title_label = QLabel(title)
        title_label.setStyleSheet(f"color: {COLOR_TEXT_PRIMARY}; font-size: 17px; font-weight: bold;")
        layout.addWidget(title_label)

        # Message
        msg_label = QLabel(message)
        msg_label.setWordWrap(True)
        msg_label.setStyleSheet(f"color: {COLOR_TEXT_PRIMARY}; font-size: 14px; line-height: 1.4;")
        layout.addWidget(msg_label)

        # Detail text if any
        if detail:
            detail_label = QLabel(detail)
            detail_label.setWordWrap(True)
            detail_label.setStyleSheet(f"color: {COLOR_TEXT_MUTED}; font-size: 13px;")
            layout.addWidget(detail_label)

        # Buttons row
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)
        btn_layout.addStretch()

        cancel_btn = QPushButton(cancel_text)
        cancel_btn.setFixedSize(90, 34)
        cancel_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        cancel_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {COLOR_BG_SECONDARY};
                color: {COLOR_TEXT_PRIMARY};
                border: 1px solid {COLOR_BORDER};
                border-radius: 6px;
                font-weight: 500;
            }}
            QPushButton:hover {{
                background-color: #30363D;
            }}
        """)
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)

        confirm_btn = QPushButton(confirm_text)
        confirm_btn.setFixedSize(100, 34)
        confirm_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        if is_destructive:
            confirm_btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: {COLOR_DANGER};
                    color: #FFFFFF;
                    border: 1px solid rgba(240, 246, 252, 0.1);
                    border-radius: 6px;
                    font-weight: 600;
                }}
                QPushButton:hover {{
                    background-color: #B62324;
                }}
            """)
        else:
            confirm_btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: #238636;
                    color: #FFFFFF;
                    border: 1px solid rgba(240, 246, 252, 0.1);
                    border-radius: 6px;
                    font-weight: 600;
                }}
                QPushButton:hover {{
                    background-color: #2EA043;
                }}
            """)
        confirm_btn.clicked.connect(self.accept)
        btn_layout.addWidget(confirm_btn)

        layout.addLayout(btn_layout)

    @classmethod
    def ask(
        cls,
        parent,
        title: str,
        message: str,
        detail: str = "",
        confirm_text: str = "Confirm",
        is_destructive: bool = False,
    ) -> bool:
        """Helper static method to launch dialog and return True if confirmed."""
        dialog = cls(
            title=title,
            message=message,
            detail=detail,
            confirm_text=confirm_text,
            is_destructive=is_destructive,
            parent=parent,
        )
        return dialog.exec() == QDialog.DialogCode.Accepted
