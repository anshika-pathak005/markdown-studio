"""Create New Folder dialog matching reference design."""

from pathlib import Path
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
from app.utils.validators import validate_foldername


class CreateFolderDialog(QDialog):
    """Dialog to create a new folder/category inside the workspace."""

    def __init__(self, parent_path: Path, parent=None):
        super().__init__(parent)
        self._parent_path = parent_path

        self.setWindowTitle("Create New Folder")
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
        title_label = QLabel("Create New Folder")
        title_label.setStyleSheet(f"color: {COLOR_TEXT_PRIMARY}; font-size: 17px; font-weight: bold;")
        layout.addWidget(title_label)

        # FOLDER NAME label + input
        name_label = QLabel("FOLDER NAME")
        name_label.setStyleSheet(f"color: {COLOR_TEXT_MUTED}; font-size: 11px; font-weight: 600; letter-spacing: 0.5px;")
        layout.addWidget(name_label)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("e.g. Development")
        self.name_input.setFixedHeight(38)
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
        layout.addWidget(self.name_input)

        # LOCATION label + read-only field
        loc_label = QLabel("LOCATION")
        loc_label.setStyleSheet(f"color: {COLOR_TEXT_MUTED}; font-size: 11px; font-weight: 600; letter-spacing: 0.5px;")
        layout.addWidget(loc_label)

        loc_display = QLabel(f"📁  {self._parent_path.name}")
        loc_display.setFixedHeight(38)
        loc_display.setStyleSheet(f"""
            QLabel {{
                background-color: {COLOR_BG_MAIN};
                color: {COLOR_TEXT_PRIMARY};
                border: 1px solid {COLOR_BORDER};
                border-radius: 6px;
                padding: 0 10px;
                font-size: 14px;
            }}
        """)
        layout.addWidget(loc_display)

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

        self.confirm_btn = QPushButton("Create Folder")
        self.confirm_btn.setFixedSize(110, 34)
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
        name = self.name_input.text().strip()
        if not name:
            self.error_label.setText("Folder name cannot be empty.")
            self.error_label.setVisible(True)
            return

        valid, msg = validate_foldername(name)
        if not valid:
            self.error_label.setText(msg)
            self.error_label.setVisible(True)
            return

        # Check duplicate
        target = self._parent_path / name
        if target.exists():
            self.error_label.setText("A folder with this name already exists.")
            self.error_label.setVisible(True)
            return

        self.accept()

    @property
    def folder_name(self) -> str:
        return self.name_input.text().strip()
