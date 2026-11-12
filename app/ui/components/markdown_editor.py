"""Custom Markdown text editor with line numbers and syntax highlighting."""

import re
from PySide6.QtCore import QRect, QSize, Qt, Signal
from PySide6.QtGui import (
    QColor,
    QFont,
    QPainter,
    QSyntaxHighlighter,
    QTextCharFormat,
    QTextCursor,
    QKeySequence,
)
from PySide6.QtWidgets import (
    QPlainTextEdit,
    QWidget,
)
from app.core.constants import (
    COLOR_BG_CARD,
    COLOR_BG_MAIN,
    COLOR_BORDER,
    COLOR_TEXT_MUTED,
    COLOR_TEXT_PRIMARY,
    COLOR_ACCENT_BLUE,
    COLOR_ACCENT_GREEN,
)


class MarkdownHighlighter(QSyntaxHighlighter):
    """Syntax highlighter for Markdown syntax."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._rules = []
        self._init_rules()

    def _init_rules(self):
        # Headings H1-H6
        h_format = QTextCharFormat()
        h_format.setForeground(QColor("#58A6FF"))
        h_format.setFontWeight(QFont.Weight.Bold)
        self._rules.append((re.compile(r"^#{1,6}\s+.*$"), h_format))

        # Bold **text** or __text__
        bold_format = QTextCharFormat()
        bold_format.setFontWeight(QFont.Weight.Bold)
        bold_format.setForeground(QColor(COLOR_TEXT_PRIMARY))
        self._rules.append((re.compile(r"\*\*[^*]+\*\*|__[^_]+__"), bold_format))

        # Italic *text* or _text_
        italic_format = QTextCharFormat()
        italic_format.setFontItalic(True)
        italic_format.setForeground(QColor("#D2A8FF"))
        self._rules.append((re.compile(r"(?<!\*)\*[^*]+\*(?!\*)|(?<!_)_[^_]+_(?!_)"), italic_format))

        # Inline code `code`
        code_format = QTextCharFormat()
        code_format.setForeground(QColor("#79C0FF"))
        code_format.setBackground(QColor(COLOR_BG_CARD))
        self._rules.append((re.compile(r"`[^`]+`"), code_format))

        # Blockquote > quote
        quote_format = QTextCharFormat()
        quote_format.setForeground(QColor(COLOR_TEXT_MUTED))
        quote_format.setFontItalic(True)
        self._rules.append((re.compile(r"^>\s+.*$"), quote_format))

        # Lists (- , * , 1. , etc.)
        list_format = QTextCharFormat()
        list_format.setForeground(QColor("#FFA657"))
        self._rules.append((re.compile(r"^\s*([*+\-]|\d+\.)\s+"), list_format))

        # Task list checkboxes - [ ] or - [x]
        task_format = QTextCharFormat()
        task_format.setForeground(QColor(COLOR_ACCENT_GREEN))
        task_format.setFontWeight(QFont.Weight.Bold)
        self._rules.append((re.compile(r"^\s*-\s+\[[ xX]\]"), task_format))

        # Links [text](url)
        link_format = QTextCharFormat()
        link_format.setForeground(QColor(COLOR_ACCENT_BLUE))
        link_format.setFontUnderline(True)
        self._rules.append((re.compile(r"\[.*?\]\(.*?\)"), link_format))

        # Horizontal rules
        hr_format = QTextCharFormat()
        hr_format.setForeground(QColor(COLOR_TEXT_MUTED))
        self._rules.append((re.compile(r"^(\*{3,}|-{3,}|_{3,})$"), hr_format))

    def highlightBlock(self, text: str):
        for pattern, fmt in self._rules:
            for match in pattern.finditer(text):
                start, end = match.span()
                self.setFormat(start, end - start, fmt)


class LineNumberArea(QWidget):
    """Line number gutter widget on the left of the editor."""

    def __init__(self, editor: 'MarkdownEditor'):
        super().__init__(editor)
        self._editor = editor

    def sizeHint(self) -> QSize:
        return QSize(self._editor.line_number_area_width(), 0)

    def paintEvent(self, event):
        self._editor.line_number_area_paint_event(event)


class MarkdownEditor(QPlainTextEdit):
    """Source Markdown text editor with line numbers, syntax highlighting, and formatting utilities."""

    content_changed = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._line_number_area = LineNumberArea(self)
        self._highlighter = MarkdownHighlighter(self.document())
        self._show_line_numbers = True

        self._setup_appearance()
        self._setup_events()
        self.update_line_number_area_width(0)

    def _setup_appearance(self):
        font = QFont("Consolas", 14)
        font.setStyleHint(QFont.StyleHint.Monospace)
        self.setFont(font)

        self.setTabStopDistance(self.fontMetrics().horizontalAdvance(' ') * 4)
        self.setLineWrapMode(QPlainTextEdit.LineWrapMode.WidgetWidth)

        self.setStyleSheet(f"""
            QPlainTextEdit {{
                background-color: {COLOR_BG_MAIN};
                color: {COLOR_TEXT_PRIMARY};
                border: none;
                selection-background-color: #264F78;
                selection-color: {COLOR_TEXT_PRIMARY};
                padding: 12px;
            }}
        """)

    def _setup_events(self):
        self.blockCountChanged.connect(self.update_line_number_area_width)
        self.updateRequest.connect(self.update_line_number_area)
        self.textChanged.connect(self.content_changed.emit)

    def line_number_area_width(self) -> int:
        if not self._show_line_numbers:
            return 0
        digits = max(1, len(str(max(1, self.blockCount()))))
        space = 24 + self.fontMetrics().horizontalAdvance('9') * digits
        return space

    def update_line_number_area_width(self, _):
        self.setViewportMargins(self.line_number_area_width(), 0, 0, 0)

    def update_line_number_area(self, rect: QRect, dy: int):
        if dy:
            self._line_number_area.scroll(0, dy)
        else:
            self._line_number_area.update(0, rect.y(), self._line_number_area.width(), rect.height())

        if rect.contains(self.viewport().rect()):
            self.update_line_number_area_width(0)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        cr = self.contentsRect()
        self._line_number_area.setGeometry(QRect(cr.left(), cr.top(), self.line_number_area_width(), cr.height()))

    def line_number_area_paint_event(self, event):
        if not self._show_line_numbers:
            return

        painter = QPainter(self._line_number_area)
        painter.fillRect(event.rect(), QColor(COLOR_BG_MAIN))

        # Subtle separator line
        painter.setPen(QColor(COLOR_BORDER))
        painter.drawLine(self._line_number_area.width() - 1, event.rect().top(),
                         self._line_number_area.width() - 1, event.rect().bottom())

        block = self.firstVisibleBlock()
        block_number = block.blockNumber()
        top = int(self.blockBoundingGeometry(block).translated(self.contentOffset()).top())
        bottom = top + int(self.blockBoundingRect(block).height())

        while block.isValid() and top <= event.rect().bottom():
            if block.isVisible() and bottom >= event.rect().top():
                number = str(block_number + 1)
                painter.setPen(QColor(COLOR_TEXT_MUTED))
                painter.setFont(self.font())
                painter.drawText(0, top, self._line_number_area.width() - 12,
                                 self.fontMetrics().height(), Qt.AlignmentFlag.AlignRight, number)

            block = block.next()
            top = bottom
            bottom = top + int(self.blockBoundingRect(block).height())
            block_number += 1

    def set_line_numbers_visible(self, visible: bool):
        self._show_line_numbers = visible
        self.update_line_number_area_width(0)
        self._line_number_area.setVisible(visible)

    def set_font_family_and_size(self, family: str, size: int):
        font = QFont(family, size)
        font.setStyleHint(QFont.StyleHint.Monospace)
        self.setFont(font)
        self.setTabStopDistance(self.fontMetrics().horizontalAdvance(' ') * 4)
        self.update_line_number_area_width(0)

    def set_content(self, text: str):
        self.setPlainText(text or "")

    def get_content(self) -> str:
        return self.toPlainText()

    # --- Formatting Methods ---

    def wrap_selection(self, prefix: str, suffix: str, default_text: str = ""):
        cursor = self.textCursor()
        if cursor.hasSelection():
            selected = cursor.selectedText()
            cursor.insertText(f"{prefix}{selected}{suffix}")
        else:
            cursor.insertText(f"{prefix}{default_text}{suffix}")
            # Move cursor back inside the wrapper
            if default_text:
                cursor.movePosition(QTextCursor.MoveOperation.Left, QTextCursor.MoveMode.MoveAnchor, len(suffix))
                cursor.movePosition(QTextCursor.MoveOperation.Left, QTextCursor.MoveMode.KeepAnchor, len(default_text))
                self.setTextCursor(cursor)

    def insert_bold(self):
        self.wrap_selection("**", "**", "bold text")

    def insert_italic(self):
        self.wrap_selection("*", "*", "italic text")

    def insert_strikethrough(self):
        self.wrap_selection("~~", "~~", "strikethrough text")

    def insert_inline_code(self):
        self.wrap_selection("`", "`", "code")

    def insert_code_block(self):
        cursor = self.textCursor()
        if cursor.hasSelection():
            code = cursor.selectedText()
            cursor.insertText(f"```\n{code}\n```\n")
        else:
            cursor.insertText("```python\n# Your code here\n```\n")

    def insert_heading(self, level: int):
        cursor = self.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.StartOfLine)
        hashes = "#" * max(1, min(6, level))
        cursor.insertText(f"{hashes} ")

    def insert_unordered_list(self):
        cursor = self.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.StartOfLine)
        cursor.insertText("- ")

    def insert_ordered_list(self):
        cursor = self.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.StartOfLine)
        cursor.insertText("1. ")

    def insert_task_list(self):
        cursor = self.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.StartOfLine)
        cursor.insertText("- [ ] ")

    def insert_blockquote(self):
        cursor = self.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.StartOfLine)
        cursor.insertText("> ")

    def insert_horizontal_rule(self):
        cursor = self.textCursor()
        cursor.insertText("\n---\n")

    def insert_link(self):
        self.wrap_selection("[", "](https://example.com)", "link text")

    def insert_image(self):
        self.wrap_selection("![", "](image.png)", "alt text")

    def insert_table(self, rows: int = 3, cols: int = 3):
        header = "| " + " | ".join([f"Header {i+1}" for i in range(cols)]) + " |\n"
        sep = "| " + " | ".join(["---" for _ in range(cols)]) + " |\n"
        body = ""
        for r in range(rows - 1):
            body += "| " + " | ".join([f"Cell {r+1},{c+1}" for c in range(cols)]) + " |\n"
        cursor = self.textCursor()
        cursor.insertText(f"\n{header}{sep}{body}\n")

    # --- Find and Replace ---

    def find_text(self, text: str, forward: bool = True) -> bool:
        if not text:
            return False
        flags = QTextCursor.FindFlag(0)
        if not forward:
            flags = QTextCursor.FindFlag.FindBackward
        found = self.find(text, flags)
        return found

    def replace_text(self, find_str: str, replace_str: str) -> bool:
        cursor = self.textCursor()
        if cursor.hasSelection() and cursor.selectedText() == find_str:
            cursor.insertText(replace_str)
            self.find_text(find_str, forward=True)
            return True
        elif self.find_text(find_str, forward=True):
            self.textCursor().insertText(replace_str)
            return True
        return False

    def replace_all(self, find_str: str, replace_str: str) -> int:
        if not find_str:
            return 0
        content = self.toPlainText()
        count = content.count(find_str)
        if count > 0:
            new_content = content.replace(find_str, replace_str)
            self.setPlainText(new_content)
        return count
