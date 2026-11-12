"""Workspace search dialog providing fast full-text and filename search."""

from pathlib import Path
from typing import List, Optional
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QCursor
from PySide6.QtWidgets import (
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QPushButton,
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
    COLOR_ACCENT_BLUE,
    COLOR_ACCENT_GREEN,
)
from app.services.search_service import SearchResult, SearchService


class SearchDialog(QDialog):
    """Search dialog to find documents by filename or content across the workspace."""

    file_selected = Signal(Path)

    def __init__(self, workspace_path: Path, search_service: SearchService, parent=None):
        super().__init__(parent)
        self._workspace_path = workspace_path
        self._search_service = search_service

        self.setWindowTitle("Search Workspace")
        self.setFixedSize(560, 480)
        self.setModal(True)

        self.setStyleSheet(f"""
            QDialog {{
                background-color: {COLOR_BG_CARD};
                border: 1px solid {COLOR_BORDER};
                border-radius: 8px;
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 16)
        layout.setSpacing(12)

        # Title
        title_lbl = QLabel("Search Workspace")
        title_lbl.setStyleSheet(f"color: {COLOR_TEXT_PRIMARY}; font-size: 16px; font-weight: bold;")
        layout.addWidget(title_lbl)

        # Search Input
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Type filename or content to search...")
        self.search_input.setFixedHeight(38)
        self.search_input.setStyleSheet(f"""
            QLineEdit {{
                background-color: {COLOR_BG_MAIN};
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
        self.search_input.textChanged.connect(self._do_search)
        layout.addWidget(self.search_input)

        # Results List
        self.results_list = QListWidget()
        self.results_list.setStyleSheet(f"""
            QListWidget {{
                background-color: {COLOR_BG_MAIN};
                border: 1px solid {COLOR_BORDER};
                border-radius: 6px;
                padding: 4px;
            }}
            QListWidget::item {{
                padding: 8px 10px;
                border-bottom: 1px solid {COLOR_BORDER};
                border-radius: 4px;
            }}
            QListWidget::item:hover {{
                background-color: {COLOR_BG_CARD};
            }}
            QListWidget::item:selected {{
                background-color: {COLOR_BG_SECONDARY};
            }}
        """)
        self.results_list.itemClicked.connect(self._on_item_clicked)
        layout.addWidget(self.results_list, stretch=1)

        # Bottom info
        self.status_lbl = QLabel("0 results")
        self.status_lbl.setStyleSheet(f"color: {COLOR_TEXT_MUTED}; font-size: 12px;")
        layout.addWidget(self.status_lbl)

    def _do_search(self, query: str):
        self.results_list.clear()
        q = query.strip()
        if not q:
            self.status_lbl.setText("0 results")
            return

        results: List[SearchResult] = self._search_service.search_workspace(self._workspace_path, q)
        self.status_lbl.setText(f"{len(results)} results found")

        for res in results[:50]:
            item = QListWidgetItem()
            row = QWidget()
            r_layout = QVBoxLayout(row)
            r_layout.setContentsMargins(4, 2, 4, 2)
            r_layout.setSpacing(2)

            # Top: title + location
            h_box = QHBoxLayout()
            h_box.setSpacing(6)

            icon_char = "📄" if res.match_type == "filename" else "🔍"
            icon_lbl = QLabel(icon_char)
            icon_lbl.setStyleSheet("border: none; font-size: 13px;")
            h_box.addWidget(icon_lbl)

            name_lbl = QLabel(res.path.name)
            name_lbl.setStyleSheet(f"color: {COLOR_TEXT_PRIMARY}; font-weight: 600; font-size: 13px; border: none;")
            h_box.addWidget(name_lbl)

            h_box.addStretch()

            loc_lbl = QLabel(res.relative_location)
            loc_lbl.setStyleSheet(f"color: {COLOR_TEXT_MUTED}; font-size: 11px; border: none;")
            h_box.addWidget(loc_lbl)

            r_layout.addLayout(h_box)

            # Snippet if content match
            if res.match_type == "content" and res.line_text:
                snip_lbl = QLabel(f"L{res.line_number}: {res.line_text}")
                snip_lbl.setStyleSheet(f"color: {COLOR_TEXT_SECONDARY}; font-size: 12px; border: none;")
                r_layout.addWidget(snip_lbl)

            item.setSizeHint(row.sizeHint())
            item.setData(Qt.ItemDataRole.UserRole, res.path)
            self.results_list.addItem(item)
            self.results_list.setItemWidget(item, row)

    def _on_item_clicked(self, item: QListWidgetItem):
        path = item.data(Qt.ItemDataRole.UserRole)
        if path and isinstance(path, Path):
            self.file_selected.emit(path)
            self.accept()
