"""Create New Workspace dialog."""

from pathlib import Path
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog,
    QFileDialog,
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
from app.core.paths import get_default_workspace_base
from app.utils.validators import validate_foldername


class CreateWorkspaceDialog(QDialog):
    """Dialog for creating a new named workspace at a specified storage location."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Create New Workspace")
        self.setFixedWidth(520)
        self.setModal(True)

        self._default_base = get_default_workspace_base()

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
        title_label = QLabel("Create New Workspace")
        title_label.setStyleSheet(f"color: {COLOR_TEXT_PRIMARY}; font-size: 18px; font-weight: bold;")
        layout.addWidget(title_label)

        desc_label = QLabel("Set up a new workspace folder for your notes and documentation.")
        desc_label.setStyleSheet(f"color: {COLOR_TEXT_MUTED}; font-size: 13px;")
        layout.addWidget(desc_label)

        # WORKSPACE NAME
        name_label = QLabel("WORKSPACE NAME")
        name_label.setStyleSheet(f"color: {COLOR_TEXT_MUTED}; font-size: 11px; font-weight: 600; letter-spacing: 0.5px;")
        layout.addWidget(name_label)

        self.name_input = QLineEdit("My Workspace")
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

        # STORAGE LOCATION
        loc_label = QLabel("STORAGE LOCATION")
        loc_label.setStyleSheet(f"color: {COLOR_TEXT_MUTED}; font-size: 11px; font-weight: 600; letter-spacing: 0.5px;")
        layout.addWidget(loc_label)

        loc_layout = QHBoxLayout()
        loc_layout.setSpacing(8)

        self.location_input = QLineEdit(str(self._default_base))
        self.location_input.setFixedHeight(38)
        self.location_input.setStyleSheet(self.name_input.styleSheet())
        loc_layout.addWidget(self.location_input)

        browse_btn = QPushButton("Browse...")
        browse_btn.setFixedSize(90, 38)
        browse_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        browse_btn.setStyleSheet(f"""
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
        browse_btn.clicked.connect(self._browse_location)
        loc_layout.addWidget(browse_btn)

        layout.addLayout(loc_layout)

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
        cancel_btn.setFixedSize(80, 36)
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

        self.confirm_btn = QPushButton("Create Workspace")
        self.confirm_btn.setFixedSize(140, 36)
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

    def _browse_location(self):
        dir_path = QFileDialog.getExistingDirectory(
            self,
            "Select Storage Location",
            self.location_input.text() or str(self._default_base),
        )
        if dir_path:
            self.location_input.setText(dir_path)

    def _validate_and_accept(self):
        name = self.workspace_name
        if not name:
            self.error_label.setText("Workspace name cannot be empty.")
            self.error_label.setVisible(True)
            return

        valid, msg = validate_foldername(name)
        if not valid:
            self.error_label.setText(msg)
            self.error_label.setVisible(True)
            return

        loc_str = self.location_input.text().strip()
        if not loc_str:
            self.error_label.setText("Storage location cannot be empty.")
            self.error_label.setVisible(True)
            return

        base_dir = Path(loc_str)
        try:
            base_dir.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            self.error_label.setText(f"Invalid storage location: {e}")
            self.error_label.setVisible(True)
            return

        target_path = base_dir / name
        if target_path.exists() and any(target_path.iterdir()):
            self.error_label.setText("A non-empty folder with this name already exists in the selected location.")
            self.error_label.setVisible(True)
            return

        self.accept()

    @property
    def workspace_name(self) -> str:
        return self.name_input.text().strip()

    @property
    def workspace_location(self) -> Path:
        return Path(self.location_input.text().strip()) / self.workspace_name
