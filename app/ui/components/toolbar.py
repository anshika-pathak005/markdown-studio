"""Formatting toolbar for the Markdown editor."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QCursor, QFont
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QPushButton,
    QToolButton,
    QWidget,
)
from app.core.constants import (
    COLOR_BG_CARD,
    COLOR_BG_SECONDARY,
    COLOR_BORDER,
    COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY,
    COLOR_ACCENT_BLUE,
)


class EditorToolbar(QWidget):
    """Compact GitHub-dark styled markdown formatting toolbar."""

    bold_requested = Signal()
    italic_requested = Signal()
    strikethrough_requested = Signal()
    inline_code_requested = Signal()
    code_block_requested = Signal()
    heading_requested = Signal(int)  # 1, 2, 3
    link_requested = Signal()
    image_requested = Signal()
    list_unordered_requested = Signal()
    list_ordered_requested = Signal()
    task_list_requested = Signal()
    blockquote_requested = Signal()
    hr_requested = Signal()
    table_requested = Signal()
    undo_requested = Signal()
    redo_requested = Signal()
    find_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(38)
        self._build_ui()

    def _create_btn(self, text: str, tooltip: str, signal: Signal, arg=None, font_weight="normal") -> QPushButton:
        btn = QPushButton(text)
        btn.setToolTip(tooltip)
        btn.setFixedSize(30, 28)
        btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        
        btn_font = QFont("Segoe UI", 10)
        if font_weight == "bold":
            btn_font.setBold(True)
        elif font_weight == "italic":
            btn_font.setItalic(True)
        btn.setFont(btn_font)

        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {COLOR_TEXT_PRIMARY};
                border: 1px solid transparent;
                border-radius: 4px;
                padding: 0;
            }}
            QPushButton:hover {{
                background-color: {COLOR_BG_SECONDARY};
                border: 1px solid {COLOR_BORDER};
            }}
            QPushButton:pressed {{
                background-color: {COLOR_BORDER};
            }}
        """)

        if arg is not None:
            btn.clicked.connect(lambda: signal.emit(arg))
        else:
            btn.clicked.connect(signal.emit)
        return btn

    def _create_separator(self) -> QFrame:
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.VLine)
        sep.setFrameShadow(QFrame.Shadow.Sunken)
        sep.setStyleSheet(f"background-color: {COLOR_BORDER}; max-width: 1px; margin: 4px 4px;")
        return sep

    def _build_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(2)

        # History
        layout.addWidget(self._create_btn("↶", "Undo (Ctrl+Z)", self.undo_requested))
        layout.addWidget(self._create_btn("↷", "Redo (Ctrl+Y)", self.redo_requested))
        layout.addWidget(self._create_separator())

        # Headings
        layout.addWidget(self._create_btn("H1", "Heading 1", self.heading_requested, 1, "bold"))
        layout.addWidget(self._create_btn("H2", "Heading 2", self.heading_requested, 2, "bold"))
        layout.addWidget(self._create_btn("H3", "Heading 3", self.heading_requested, 3, "bold"))
        layout.addWidget(self._create_separator())

        # Basic styling
        layout.addWidget(self._create_btn("B", "Bold (Ctrl+B)", self.bold_requested, None, "bold"))
        layout.addWidget(self._create_btn("I", "Italic (Ctrl+I)", self.italic_requested, None, "italic"))
        layout.addWidget(self._create_btn("S̶", "Strikethrough", self.strikethrough_requested))
        layout.addWidget(self._create_btn("`", "Inline Code", self.inline_code_requested))
        layout.addWidget(self._create_separator())

        # Lists & Tasks
        layout.addWidget(self._create_btn("•", "Unordered List", self.list_unordered_requested))
        layout.addWidget(self._create_btn("1.", "Ordered List", self.list_ordered_requested))
        layout.addWidget(self._create_btn("☑", "Task List", self.task_list_requested))
        layout.addWidget(self._create_separator())

        # Inserts
        layout.addWidget(self._create_btn("“", "Blockquote", self.blockquote_requested))
        layout.addWidget(self._create_btn("🔗", "Insert Link", self.link_requested))
        layout.addWidget(self._create_btn("🖼", "Insert Image", self.image_requested))
        layout.addWidget(self._create_btn("</>", "Code Block", self.code_block_requested))
        layout.addWidget(self._create_btn("▦", "Insert Table", self.table_requested))
        layout.addWidget(self._create_btn("―", "Horizontal Rule", self.hr_requested))
        layout.addWidget(self._create_separator())

        # Find / Search
        layout.addWidget(self._create_btn("🔍", "Find & Replace (Ctrl+F)", self.find_requested))

        layout.addStretch()

        self.setStyleSheet(f"""
            EditorToolbar {{
                background-color: {COLOR_BG_CARD};
                border-bottom: 1px solid {COLOR_BORDER};
            }}
        """)
