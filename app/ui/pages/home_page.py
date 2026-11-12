"""Home page / Workspace Dashboard for Markdown Studio matching Reference 2."""

from pathlib import Path
from typing import List, Dict, Any, Optional
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QCursor, QFont
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)
from app.core.constants import (
    COLOR_BG_CARD,
    COLOR_BG_MAIN,
    COLOR_BG_SECONDARY,
    COLOR_BORDER,
    COLOR_TEXT_MUTED,
    COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY,
    COLOR_ACCENT_BLUE,
    COLOR_ACCENT_GREEN,
)
from app.models.workspace import Workspace
from app.ui.components.category_card import CategoryCard
from app.utils.file_helpers import get_relative_path


class HomePage(QWidget):
    """Workspace Dashboard displaying category cards, quick actions, and recent files."""

    category_clicked = Signal(Path)
    new_category_requested = Signal()
    new_file_requested = Signal()
    open_folder_requested = Signal()
    search_requested = Signal()
    file_clicked = Signal(Path)
    settings_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._workspace: Optional[Workspace] = None
        self.setStyleSheet(f"background-color: {COLOR_BG_MAIN};")
        self._build_ui()

    def _build_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet(f"background-color: {COLOR_BG_MAIN}; border: none;")

        self.container = QWidget()
        self.container.setStyleSheet(f"background-color: {COLOR_BG_MAIN};")
        self.c_layout = QVBoxLayout(self.container)
        self.c_layout.setContentsMargins(40, 32, 40, 40)
        self.c_layout.setSpacing(24)

        # 1. Header Bar: "My Workspace" + Action Buttons (Search, New Folder, New File)
        header_widget = self._build_header()
        self.c_layout.addWidget(header_widget)

        # 2. "YOUR CATEGORIES" section
        self.cat_header_lbl = QLabel("YOUR CATEGORIES")
        self.cat_header_lbl.setStyleSheet(f"color: {COLOR_TEXT_MUTED}; font-size: 12px; font-weight: 600; letter-spacing: 0.8px;")
        self.c_layout.addWidget(self.cat_header_lbl)

        # Grid for category cards
        self.grid_layout = QGridLayout()
        self.grid_layout.setSpacing(16)
        self.c_layout.addLayout(self.grid_layout)

        # 3. Subtle separator
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet(f"background-color: {COLOR_BORDER}; max-height: 1px;")
        self.c_layout.addWidget(sep)

        # 4. "Recent Files" section
        recent_header_layout = QHBoxLayout()
        recent_title = QLabel("Recent Files")
        recent_title.setStyleSheet(f"color: {COLOR_TEXT_PRIMARY}; font-size: 16px; font-weight: bold;")
        recent_header_layout.addWidget(recent_title)
        recent_header_layout.addStretch()

        self.c_layout.addLayout(recent_header_layout)

        self.recent_files_layout = QVBoxLayout()
        self.recent_files_layout.setSpacing(4)
        self.c_layout.addLayout(self.recent_files_layout)

        self.c_layout.addStretch()

        scroll.setWidget(self.container)
        main_layout.addWidget(scroll)

    def _build_header(self) -> QWidget:
        header = QWidget()
        layout = QHBoxLayout(header)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        self.title_lbl = QLabel("My Workspace")
        self.title_lbl.setStyleSheet(f"color: {COLOR_TEXT_PRIMARY}; font-size: 24px; font-weight: bold;")
        layout.addWidget(self.title_lbl)

        layout.addStretch()

        # Action buttons: Search, New Folder, New File, Settings
        search_btn = self._create_icon_btn("🔍", "Search Workspace (Ctrl+F)", self.search_requested)
        layout.addWidget(search_btn)

        new_folder_btn = self._create_icon_btn("📁⁺", "New Folder (Ctrl+Shift+N)", self.new_category_requested)
        layout.addWidget(new_folder_btn)

        new_file_btn = self._create_icon_btn("📄⁺", "New File (Ctrl+N)", self.new_file_requested)
        layout.addWidget(new_file_btn)

        settings_btn = self._create_icon_btn("⚙️", "Settings", self.settings_requested)
        layout.addWidget(settings_btn)

        return header

    def _create_icon_btn(self, icon: str, tooltip: str, signal: Signal) -> QPushButton:
        btn = QPushButton(icon)
        btn.setToolTip(tooltip)
        btn.setFixedSize(36, 36)
        btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {COLOR_BG_CARD};
                color: {COLOR_TEXT_PRIMARY};
                border: 1px solid {COLOR_BORDER};
                border-radius: 6px;
                font-size: 15px;
            }}
            QPushButton:hover {{
                background-color: {COLOR_BG_SECONDARY};
                border-color: {COLOR_TEXT_MUTED};
            }}
        """)
        btn.clicked.connect(signal.emit)
        return btn

    def set_workspace(self, workspace: Workspace, recent_files: List[Dict[str, Any]]):
        """Set the workspace and populate categories and recent files."""
        self._workspace = workspace
        self.title_lbl.setText(workspace.display_name or "My Workspace")

        # 1. Populate Category Cards
        while self.grid_layout.count():
            item = self.grid_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        categories = workspace.get_categories()
        row = 0
        col = 0

        for cat_path in categories:
            # Count markdown files inside this category
            file_count = len([f for f in cat_path.rglob("*") if f.is_file() and f.suffix.lower() in [".md", ".markdown"]])
            card = CategoryCard(folder_path=cat_path, file_count=file_count)
            card.clicked.connect(self.category_clicked.emit)
            self.grid_layout.addWidget(card, row, col)
            col += 1
            if col > 1:
                col = 0
                row += 1

        # 2. Populate Recent Files
        while self.recent_files_layout.count():
            item = self.recent_files_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if not recent_files:
            empty_lbl = QLabel("No recent files yet.")
            empty_lbl.setStyleSheet(f"color: {COLOR_TEXT_MUTED}; font-size: 13px; padding: 12px 0;")
            self.recent_files_layout.addWidget(empty_lbl)
        else:
            for rf in recent_files[:8]:
                p_str = rf.get("path", "")
                p_obj = Path(p_str)
                if not p_obj.exists():
                    continue

                row = QFrame()
                row.setFixedHeight(44)
                row.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
                row.setStyleSheet(f"""
                    QFrame {{
                        background-color: transparent;
                        border-radius: 6px;
                    }}
                    QFrame:hover {{
                        background-color: {COLOR_BG_CARD};
                    }}
                """)

                r_layout = QHBoxLayout(row)
                r_layout.setContentsMargins(12, 0, 12, 0)
                r_layout.setSpacing(12)

                icon = QLabel("📄")
                icon.setStyleSheet("border: none; font-size: 16px;")
                r_layout.addWidget(icon)

                name_lbl = QLabel(p_obj.name)
                name_lbl.setStyleSheet(f"color: {COLOR_TEXT_PRIMARY}; font-size: 14px; border: none;")
                r_layout.addWidget(name_lbl)

                parent_lbl = QLabel(p_obj.parent.name)
                parent_lbl.setStyleSheet(f"color: {COLOR_TEXT_MUTED}; font-size: 12px; border: none;")
                r_layout.addWidget(parent_lbl)

                r_layout.addStretch()

                arrow = QLabel("›")
                arrow.setStyleSheet(f"color: {COLOR_TEXT_MUTED}; font-size: 18px; border: none;")
                r_layout.addWidget(arrow)

                row.mousePressEvent = lambda event, p=p_obj: self.file_clicked.emit(p)
                self.recent_files_layout.addWidget(row)
