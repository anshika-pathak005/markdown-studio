"""Rename dialog for files and folders."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
)
from app.core.constants import (
    COLOR_BG_CARD,
    COLOR_BG_MAIN,
    COLOR_BG_SECONDARY,
    COLOR_BORDER,
    COLOR_TEXT_MUTED,
    COLOR_TEXT_PRIMARY,
    COLOR_ACCENT_GREEN,
    COLOR_ACCENT_BLUE,
)
from app.utils.validators import validate_filename, validate_foldername


class RenameDialog(QDialog):
    """Dialog for renaming files or folders with instant validation."""

    def __init__(self, current_name: str, is_file: bool = True, parent=None):
        super().__init__(parent)
        self._current_name = current_name
        self._is_file = is_file

        title = "Rename File" if is_file else "Rename Folder"
        self.setWindowTitle(title)
        self.setFixedWidth(440)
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

        title_label = QLabel(title)
        title_label.setStyleSheet(f"color: {COLOR_TEXT_PRIMARY}; font-size: 16px; font-weight: bold;")
        layout.addWidget(title_label)

        # Input label
        field_label = QLabel("NEW NAME")
        field_label.setStyleSheet(f"color: {COLOR_TEXT_MUTED}; font-size: 11px; font-weight: 600; letter-spacing: 0.5px;")
        layout.addWidget(field_label)

        self.name_input = QLineEdit(current_name)
        self.name_input.setFixedHeight(36)
        self.name_input.setStyleSheet(f"""
            QLineEdit {{
                background-color: {COLOR_BG_MAIN};
                color: {COLOR_TEXT_PRIMARY};
                border: 1px solid {COLOR_BORDER};
                border-radius: 6px;
                padding: 0 10px;
                font-size: 14px;
            }}
            QLineEdit:focus {{
                border: 1px solid {COLOR_ACCENT_BLUE};
            }}
        """)
        # Select base name without extension for easy editing
        if is_file and "." in current_name:
            base_len = current_name.rfind(".")
            self.name_input.setSelection(0, base_len)
        else:
            self.name_input.selectAll()
        layout.addWidget(self.name_input)

        # Error label
        self.error_label = QLabel("")
        self.error_label.setStyleSheet("color: #F85149; font-size: 12px;")
        self.error_label.setVisible(False)
        layout.addWidget(self.error_label)

        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)
        btn_layout.addStretch()

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setFixedSize(80, 34)
        cancel_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        cancel_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {COLOR_BG_SECONDARY};
                color: {COLOR_TEXT_PRIMARY};
                border: 1px solid {COLOR_BORDER};
                border-radius: 6px;
            }}
            QPushButton:hover {{
                background-color: #30363D;
            }}
        """)
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)

        self.confirm_btn = QPushButton("Rename")
        self.confirm_btn.setFixedSize(85, 34)
        self.confirm_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.confirm_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {COLOR_ACCENT_GREEN};
                color: #FFFFFF;
                border: 1px solid rgba(240, 246, 252, 0.1);
                border-radius: 6px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background-color: #2EA043;
            }}
        """)
        self.confirm_btn.clicked.connect(self._validate_and_accept)
        btn_layout.addWidget(self.confirm_btn)

        layout.addLayout(btn_layout)

    def _validate_and_accept(self):
        new_val = self.name_input.text().strip()
        if not new_val:
            self.error_label.setText("Name cannot be empty.")
            self.error_label.setVisible(True)
            return

        if self._is_file:
            valid, msg = validate_filename(new_val)
        else:
            valid, msg = validate_foldername(new_val)

        if not valid:
            self.error_label.setText(msg)
            self.error_label.setVisible(True)
            return

        self.accept()

    @property
    def new_name(self) -> str:
        name = self.name_input.text().strip()
        if self._is_file and not name.lower().endswith((".md", ".markdown")):
            name += ".md"
        return name
