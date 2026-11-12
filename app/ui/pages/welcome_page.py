"""First launch empty state / Welcome page for Markdown Studio."""

from pathlib import Path
from typing import List, Dict, Any
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QCursor, QFont
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)
from app.core.constants import (
    APP_NAME,
    APP_TAGLINE,
    COLOR_BG_CARD,
    COLOR_BG_MAIN,
    COLOR_BG_SECONDARY,
    COLOR_BORDER,
    COLOR_TEXT_MUTED,
    COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY,
    COLOR_ACCENT_GREEN,
    COLOR_ACCENT_BLUE,
    COLOR_DANGER,
)


class WelcomePage(QWidget):
    """First-launch empty state and workspace selection landing page."""

    create_workspace_requested = Signal()
    open_folder_requested = Signal()
    open_recent_requested = Signal(Path)
    remove_recent_requested = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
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

        container = QWidget()
        container.setStyleSheet(f"background-color: {COLOR_BG_MAIN};")
        c_layout = QVBoxLayout(container)
        c_layout.setContentsMargins(40, 60, 40, 40)
        c_layout.setAlignment(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)

        # Center card container
        card = QWidget()
        card.setFixedWidth(520)
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(0, 0, 0, 0)
        card_layout.setSpacing(16)
        card_layout.setAlignment(Qt.AlignmentFlag.AlignHCenter)

        # Folder Icon Box
        icon_box = QFrame()
        icon_box.setFixedSize(76, 76)
        icon_box.setStyleSheet(f"""
            QFrame {{
                background-color: {COLOR_BG_CARD};
                border: 1px solid {COLOR_BORDER};
                border-radius: 16px;
            }}
        """)
        ib_layout = QVBoxLayout(icon_box)
        ib_layout.setContentsMargins(0, 0, 0, 0)
        icon_lbl = QLabel("📁")
        icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_font = QFont()
        icon_font.setPointSize(32)
        icon_lbl.setFont(icon_font)
        icon_lbl.setStyleSheet("border: none; background: transparent;")
        ib_layout.addWidget(icon_lbl)
        card_layout.addWidget(icon_box, alignment=Qt.AlignmentFlag.AlignHCenter)

        # App Title
        title_lbl = QLabel(f"Welcome to {APP_NAME}")
        title_lbl.setStyleSheet(f"color: {COLOR_TEXT_PRIMARY}; font-size: 26px; font-weight: bold;")
        title_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card_layout.addWidget(title_lbl)

        # Tagline / Description
        desc_lbl = QLabel("Your Markdown workspace starts here. Create a new workspace or open an existing folder to get started.")
        desc_lbl.setWordWrap(True)
        desc_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        desc_lbl.setStyleSheet(f"color: {COLOR_TEXT_SECONDARY}; font-size: 14px; line-height: 1.5; margin-bottom: 8px;")
        card_layout.addWidget(desc_lbl)

        # Primary Action: Create New Workspace
        create_btn = QPushButton("+  Create New Workspace")
        create_btn.setFixedHeight(48)
        create_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        create_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {COLOR_ACCENT_GREEN};
                color: #FFFFFF;
                border: 1px solid rgba(240, 246, 252, 0.1);
                border-radius: 8px;
                font-size: 15px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background-color: #2EA043;
            }}
        """)
        create_btn.clicked.connect(self.create_workspace_requested.emit)
        card_layout.addWidget(create_btn)

        # Secondary Action: Open Existing Folder
        open_btn = QPushButton("📁  Open Existing Folder")
        open_btn.setFixedHeight(48)
        open_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        open_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {COLOR_BG_CARD};
                color: {COLOR_TEXT_PRIMARY};
                border: 1px solid {COLOR_BORDER};
                border-radius: 8px;
                font-size: 15px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background-color: {COLOR_BG_SECONDARY};
                border-color: {COLOR_TEXT_MUTED};
            }}
        """)
        open_btn.clicked.connect(self.open_folder_requested.emit)
        card_layout.addWidget(open_btn)

        # Recent Workspaces Section
        self.recent_container = QWidget()
        self.recent_layout = QVBoxLayout(self.recent_container)
        self.recent_layout.setContentsMargins(0, 24, 0, 0)
        self.recent_layout.setSpacing(8)

        recent_header = QLabel("RECENT WORKSPACES")
        recent_header.setStyleSheet(f"color: {COLOR_TEXT_MUTED}; font-size: 11px; font-weight: 600; letter-spacing: 0.8px;")
        self.recent_layout.addWidget(recent_header)

        self.recent_list_layout = QVBoxLayout()
        self.recent_list_layout.setSpacing(6)
        self.recent_layout.addLayout(self.recent_list_layout)

        card_layout.addWidget(self.recent_container)
        self.recent_container.setVisible(False)

        c_layout.addWidget(card)
        scroll.setWidget(container)
        main_layout.addWidget(scroll)

        # Bottom status message
        bottom_status = QLabel("No workspace selected · No files yet")
        bottom_status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        bottom_status.setStyleSheet(f"color: {COLOR_TEXT_MUTED}; font-size: 12px; padding: 16px;")
        main_layout.addWidget(bottom_status)

    def update_recent_workspaces(self, workspaces: List[Dict[str, Any]]):
        """Populate the list of recently opened workspaces."""
        # Clear existing items
        while self.recent_list_layout.count():
            item = self.recent_list_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if not workspaces:
            self.recent_container.setVisible(False)
            return

        self.recent_container.setVisible(True)

        for ws in workspaces:
            path_str = ws.get("path", "")
            path_obj = Path(path_str)
            name = ws.get("name") or path_obj.name
            exists = path_obj.exists()

            row = QFrame()
            row.setFixedHeight(50)
            row.setStyleSheet(f"""
                QFrame {{
                    background-color: {COLOR_BG_CARD};
                    border: 1px solid {COLOR_BORDER};
                    border-radius: 6px;
                }}
                QFrame:hover {{
                    border-color: {COLOR_ACCENT_BLUE if exists else COLOR_DANGER};
                }}
            """)
            row.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))

            r_layout = QHBoxLayout(row)
            r_layout.setContentsMargins(12, 0, 12, 0)
            r_layout.setSpacing(10)

            icon = QLabel("📁" if exists else "⚠️")
            icon.setStyleSheet("border: none; font-size: 16px;")
            r_layout.addWidget(icon)

            info_layout = QVBoxLayout()
            info_layout.setContentsMargins(0, 6, 0, 6)
            info_layout.setSpacing(2)

            name_lbl = QLabel(name)
            name_lbl.setStyleSheet(f"color: {COLOR_TEXT_PRIMARY}; font-weight: 600; font-size: 13px; border: none;")
            info_layout.addWidget(name_lbl)

            path_lbl = QLabel(path_str)
            path_lbl.setStyleSheet(f"color: {COLOR_TEXT_MUTED}; font-size: 11px; border: none;")
            info_layout.addWidget(path_lbl)

            r_layout.addLayout(info_layout, stretch=1)

            if not exists:
                missing_badge = QLabel("Missing")
                missing_badge.setStyleSheet(f"color: {COLOR_DANGER}; font-size: 11px; border: none; font-weight: 500;")
                r_layout.addWidget(missing_badge)

            remove_btn = QPushButton("✕")
            remove_btn.setFixedSize(24, 24)
            remove_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
            remove_btn.setToolTip("Remove from recent list")
            remove_btn.setStyleSheet(f"""
                QPushButton {{
                    color: {COLOR_TEXT_MUTED};
                    background: transparent;
                    border: none;
                    font-size: 12px;
                }}
                QPushButton:hover {{
                    color: {COLOR_TEXT_PRIMARY};
                }}
            """)
            remove_btn.clicked.connect(lambda _, p=path_str: self.remove_recent_requested.emit(p))
            r_layout.addWidget(remove_btn)

            # Row click triggers open
            if exists:
                row.mousePressEvent = lambda event, p=path_obj: self.open_recent_requested.emit(p)

            self.recent_list_layout.addWidget(row)
