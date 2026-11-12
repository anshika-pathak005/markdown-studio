"""Category and folder browsing page matching Reference 3."""

from pathlib import Path
from typing import List, Optional
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QCursor
from PySide6.QtWidgets import (
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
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
    COLOR_ACCENT_GREEN,
    COLOR_ACCENT_BLUE,
    SORT_OPTIONS,
    DEFAULT_SORT,
)
from app.models.file_item import FileItem
from app.ui.components.breadcrumb import BreadcrumbWidget
from app.ui.components.file_list_item import FileListItem


class CategoryPage(QWidget):
    """Browser page for a category or nested folder showing subfolders and Markdown files."""

    file_clicked = Signal(Path)
    folder_clicked = Signal(Path)
    breadcrumb_navigate = Signal(int)
    back_requested = Signal()
    new_file_requested = Signal(Path)  # Current folder path
    new_folder_requested = Signal(Path)  # Current folder path
    action_requested = Signal(Path, str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._current_folder: Optional[Path] = None
        self._all_items: List[FileItem] = []
        self._sort_by: str = DEFAULT_SORT

        self.setStyleSheet(f"background-color: {COLOR_BG_MAIN};")
        self._build_ui()

    def _build_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(40, 24, 40, 24)
        main_layout.setSpacing(16)

        # 1. Breadcrumb bar
        self.breadcrumb = BreadcrumbWidget()
        self.breadcrumb.back_requested.connect(self.back_requested.emit)
        self.breadcrumb.navigate_requested.connect(self.breadcrumb_navigate.emit)
        main_layout.addWidget(self.breadcrumb)

        # 2. Header Bar: Folder Title + Counts + Action Buttons
        header_layout = QHBoxLayout()
        header_layout.setSpacing(12)

        title_info_layout = QVBoxLayout()
        title_info_layout.setSpacing(4)

        self.title_lbl = QLabel("")
        self.title_lbl.setStyleSheet(f"color: {COLOR_TEXT_PRIMARY}; font-size: 26px; font-weight: bold;")
        title_info_layout.addWidget(self.title_lbl)

        self.subtitle_lbl = QLabel("")
        self.subtitle_lbl.setStyleSheet(f"color: {COLOR_TEXT_MUTED}; font-size: 13px;")
        title_info_layout.addWidget(self.subtitle_lbl)

        header_layout.addLayout(title_info_layout, stretch=1)

        # New Folder button
        new_folder_btn = QPushButton("📁⁺  New Folder")
        new_folder_btn.setFixedHeight(36)
        new_folder_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        new_folder_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {COLOR_BG_CARD};
                color: {COLOR_TEXT_PRIMARY};
                border: 1px solid {COLOR_BORDER};
                border-radius: 6px;
                padding: 0 14px;
                font-weight: 500;
            }}
            QPushButton:hover {{
                background-color: {COLOR_BG_SECONDARY};
                border-color: {COLOR_TEXT_MUTED};
            }}
        """)
        new_folder_btn.clicked.connect(lambda: self.new_folder_requested.emit(self._current_folder))
        header_layout.addWidget(new_folder_btn)

        # New File button (green)
        new_file_btn = QPushButton("+  New File")
        new_file_btn.setFixedHeight(36)
        new_file_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        new_file_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {COLOR_ACCENT_GREEN};
                color: #FFFFFF;
                border: 1px solid rgba(240, 246, 252, 0.1);
                border-radius: 6px;
                padding: 0 16px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background-color: #2EA043;
            }}
        """)
        new_file_btn.clicked.connect(lambda: self.new_file_requested.emit(self._current_folder))
        header_layout.addWidget(new_file_btn)

        main_layout.addLayout(header_layout)

        # 3. Search and Sort Filter Bar
        filter_layout = QHBoxLayout()
        filter_layout.setSpacing(12)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search in current folder...")
        self.search_input.setFixedHeight(38)
        self.search_input.setStyleSheet(f"""
            QLineEdit {{
                background-color: {COLOR_BG_CARD};
                color: {COLOR_TEXT_PRIMARY};
                border: 1px solid {COLOR_BORDER};
                border-radius: 6px;
                padding: 0 12px;
                font-size: 14px;
            }}
            QLineEdit:focus {{
                border-color: {COLOR_ACCENT_BLUE};
            }}
        """)
        self.search_input.textChanged.connect(self._filter_items)
        filter_layout.addWidget(self.search_input, stretch=1)

        self.sort_combo = QComboBox()
        self.sort_combo.setFixedHeight(38)
        self.sort_combo.setStyleSheet(f"""
            QComboBox {{
                background-color: {COLOR_BG_CARD};
                color: {COLOR_TEXT_PRIMARY};
                border: 1px solid {COLOR_BORDER};
                border-radius: 6px;
                padding: 0 10px;
                font-size: 13px;
                min-width: 160px;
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
        for key, label in SORT_OPTIONS.items():
            self.sort_combo.addItem(label, userData=key)
        self.sort_combo.currentIndexChanged.connect(self._on_sort_changed)
        filter_layout.addWidget(self.sort_combo)

        main_layout.addLayout(filter_layout)

        # 4. Table Header: "NAME" and "LAST MODIFIED"
        col_header = QWidget()
        col_layout = QHBoxLayout(col_header)
        col_layout.setContentsMargins(14, 8, 14, 8)

        lbl_name = QLabel("NAME")
        lbl_name.setStyleSheet(f"color: {COLOR_TEXT_MUTED}; font-size: 11px; font-weight: 600; letter-spacing: 0.5px;")
        col_layout.addWidget(lbl_name)

        col_layout.addStretch()

        lbl_mod = QLabel("LAST MODIFIED")
        lbl_mod.setStyleSheet(f"color: {COLOR_TEXT_MUTED}; font-size: 11px; font-weight: 600; letter-spacing: 0.5px; margin-right: 48px;")
        col_layout.addWidget(lbl_mod)

        main_layout.addWidget(col_header)

        # 5. File and Folder List (Scrollable)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet(f"background-color: {COLOR_BG_MAIN}; border: none;")

        self.list_container = QWidget()
        self.list_layout = QVBoxLayout(self.list_container)
        self.list_layout.setContentsMargins(0, 0, 0, 0)
        self.list_layout.setSpacing(1)
        self.list_layout.addStretch()

        scroll.setWidget(self.list_container)
        main_layout.addWidget(scroll, stretch=1)

    def load_folder(self, folder_path: Path, breadcrumb_parts: list, items: List[FileItem]):
        """Load and display the folder contents."""
        self._current_folder = folder_path
        self._all_items = items

        self.title_lbl.setText(folder_path.name)
        self.search_input.setPlaceholderText(f"Search in {folder_path.name}...")
        self.search_input.clear()

        # Update Breadcrumb
        self.breadcrumb.set_breadcrumb(breadcrumb_parts)

        # Count stats
        folders_count = sum(1 for it in items if it.is_directory)
        files_count = sum(1 for it in items if not it.is_directory)
        self.subtitle_lbl.setText(f"{files_count} files · {folders_count} folders")

        self._render_items(self._get_sorted_items(self._all_items))

    def _get_sorted_items(self, items: List[FileItem]) -> List[FileItem]:
        """Sort items according to current sort choice, keeping folders on top."""
        dirs = [i for i in items if i.is_directory]
        files = [i for i in items if not i.is_directory]

        if self._sort_by == "recently_modified":
            dirs.sort(key=lambda x: x.path.stat().st_mtime if x.path.exists() else 0, reverse=True)
            files.sort(key=lambda x: x.path.stat().st_mtime if x.path.exists() else 0, reverse=True)
        elif self._sort_by == "recently_created":
            dirs.sort(key=lambda x: x.path.stat().st_ctime if x.path.exists() else 0, reverse=True)
            files.sort(key=lambda x: x.path.stat().st_ctime if x.path.exists() else 0, reverse=True)
        elif self._sort_by == "oldest_first":
            dirs.sort(key=lambda x: x.path.stat().st_mtime if x.path.exists() else 0)
            files.sort(key=lambda x: x.path.stat().st_mtime if x.path.exists() else 0)
        elif self._sort_by == "newest_first":
            dirs.sort(key=lambda x: x.path.stat().st_mtime if x.path.exists() else 0, reverse=True)
            files.sort(key=lambda x: x.path.stat().st_mtime if x.path.exists() else 0, reverse=True)
        elif self._sort_by == "alpha_az":
            dirs.sort(key=lambda x: x.name.lower())
            files.sort(key=lambda x: x.name.lower())
        elif self._sort_by == "alpha_za":
            dirs.sort(key=lambda x: x.name.lower(), reverse=True)
            files.sort(key=lambda x: x.name.lower(), reverse=True)

        return dirs + files

    def _render_items(self, items: List[FileItem]):
        """Render FileListItem widgets."""
        while self.list_layout.count() > 1:
            it = self.list_layout.takeAt(0)
            if it.widget():
                it.widget().deleteLater()

        if not items:
            empty = QWidget()
            e_layout = QVBoxLayout(empty)
            e_layout.setContentsMargins(0, 40, 0, 40)
            e_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

            lbl = QLabel("No files yet")
            lbl.setStyleSheet(f"color: {COLOR_TEXT_MUTED}; font-size: 16px; font-weight: 500;")
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            e_layout.addWidget(lbl)

            self.list_layout.insertWidget(0, empty)
            return

        for idx, item in enumerate(items):
            widget = FileListItem(item)
            widget.file_clicked.connect(self.file_clicked.emit)
            widget.folder_clicked.connect(self.folder_clicked.emit)
            widget.action_requested.connect(self.action_requested.emit)
            self.list_layout.insertWidget(idx, widget)

    def _filter_items(self, text: str):
        query = text.strip().lower()
        if not query:
            self._render_items(self._get_sorted_items(self._all_items))
            return
        filtered = [i for i in self._all_items if query in i.name.lower()]
        self._render_items(self._get_sorted_items(filtered))

    def _on_sort_changed(self, index: int):
        self._sort_by = self.sort_combo.currentData() or DEFAULT_SORT
        self._filter_items(self.search_input.text())
