"""Create New File dialog matching reference design."""

from pathlib import Path
from typing import List
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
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
    TEMPLATES,
    TEMPLATE_BLANK,
)
from app.utils.validators import validate_filename


class CreateFileDialog(QDialog):
    """Dialog for creating a new Markdown document with template selection."""

    def __init__(
        self,
        current_folder: Path,
        workspace_root: Path,
        parent=None,
    ):
        super().__init__(parent)
        self._current_folder = current_folder
        self._workspace_root = workspace_root

        self.setWindowTitle("Create New File")
        self.setFixedWidth(480)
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
        title_label = QLabel("Create New File")
        title_label.setStyleSheet(f"color: {COLOR_TEXT_PRIMARY}; font-size: 17px; font-weight: bold;")
        layout.addWidget(title_label)

        # FILE NAME
        name_label = QLabel("FILE NAME")
        name_label.setStyleSheet(f"color: {COLOR_TEXT_MUTED}; font-size: 11px; font-weight: 600; letter-spacing: 0.5px;")
        layout.addWidget(name_label)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("e.g. Spring Security.md")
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

        # SAVE LOCATION
        loc_label = QLabel("SAVE LOCATION")
        loc_label.setStyleSheet(f"color: {COLOR_TEXT_MUTED}; font-size: 11px; font-weight: 600; letter-spacing: 0.5px;")
        layout.addWidget(loc_label)

        self.location_combo = QComboBox()
        self.location_combo.setFixedHeight(38)
        self.location_combo.setStyleSheet(f"""
            QComboBox {{
                background-color: {COLOR_BG_MAIN};
                color: {COLOR_TEXT_PRIMARY};
                border: 1px solid {COLOR_BORDER};
                border-radius: 6px;
                padding: 0 10px;
                font-size: 14px;
            }}
            QComboBox::drop-down {{
                border: none;
                width: 24px;
            }}
            QComboBox QAbstractItemView {{
                background-color: {COLOR_BG_CARD};
                color: {COLOR_TEXT_PRIMARY};
                selection-background-color: {COLOR_BG_SECONDARY};
                border: 1px solid {COLOR_BORDER};
            }}
        """)
        self._populate_locations()
        layout.addWidget(self.location_combo)

        # TEMPLATE
        tpl_label = QLabel("TEMPLATE")
        tpl_label.setStyleSheet(f"color: {COLOR_TEXT_MUTED}; font-size: 11px; font-weight: 600; letter-spacing: 0.5px;")
        layout.addWidget(tpl_label)

        self.template_combo = QComboBox()
        self.template_combo.setFixedHeight(38)
        self.template_combo.setStyleSheet(self.location_combo.styleSheet())
        for tpl in TEMPLATES:
            self.template_combo.addItem(tpl)
        self.template_combo.setCurrentText(TEMPLATE_BLANK)
        layout.addWidget(self.template_combo)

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

        self.confirm_btn = QPushButton("Create File")
        self.confirm_btn.setFixedSize(95, 34)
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

    def _populate_locations(self):
        """Add root workspace and subdirectories into combo box."""
        self.location_combo.clear()
        
        folders: List[Path] = [self._workspace_root]
        try:
            for item in sorted(self._workspace_root.rglob("*")):
                if item.is_dir() and not any(part.startswith(".") for part in item.parts):
                    folders.append(item)
        except Exception:
            pass

        selected_idx = 0
        for idx, folder in enumerate(folders):
            try:
                rel = folder.relative_to(self._workspace_root)
                label = f"📁  {rel}" if str(rel) != "." else f"📁  / ({self._workspace_root.name})"
            except Exception:
                label = f"📁  {folder.name}"

            self.location_combo.addItem(label, userData=folder)
            if folder.resolve() == self._current_folder.resolve():
                selected_idx = idx

        self.location_combo.setCurrentIndex(selected_idx)

    def _validate_and_accept(self):
        name = self.name_input.text().strip()
        if not name:
            self.error_label.setText("File name cannot be empty.")
            self.error_label.setVisible(True)
            return

        if not name.lower().endswith((".md", ".markdown")):
            name += ".md"

        valid, msg = validate_filename(name)
        if not valid:
            self.error_label.setText(msg)
            self.error_label.setVisible(True)
            return

        target_folder = self.save_location
        if (target_folder / name).exists():
            self.error_label.setText("A file with this name already exists in the selected folder.")
            self.error_label.setVisible(True)
            return

        self.accept()

    @property
    def file_name(self) -> str:
        name = self.name_input.text().strip()
        if not name.lower().endswith((".md", ".markdown")):
            name += ".md"
        return name

    @property
    def save_location(self) -> Path:
        data = self.location_combo.currentData()
        if isinstance(data, Path):
            return data
        return self._current_folder

    @property
    def template(self) -> str:
        return self.template_combo.currentText()
