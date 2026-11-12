"""Document Editor and Viewer page supporting Preview, Read-only Code, and Edit modes."""

from pathlib import Path
from typing import List, Optional, Tuple
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QCursor, QFont
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QMenu,
    QPushButton,
    QSplitter,
    QStackedWidget,
    QTabWidget,
    QTreeWidget,
    QTreeWidgetItem,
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
    COLOR_EDITING,
    COLOR_DANGER,
)
from app.models.document import Document
from app.services.file_service import FileService
from app.services.markdown_service import MarkdownService
from app.ui.components.breadcrumb import BreadcrumbWidget
from app.ui.components.markdown_editor import MarkdownEditor
from app.ui.components.markdown_preview import MarkdownPreview
from app.ui.components.toolbar import EditorToolbar
from app.ui.dialogs.confirm_dialog import ConfirmDialog
from app.utils.logger import get_logger

logger = get_logger(__name__)


class EditorPage(QWidget):
    """Primary document page supporting Default Preview Mode, Read-only Code Mode, and Editing Mode."""

    back_requested = Signal()
    breadcrumb_navigate = Signal(int)
    file_saved = Signal(Path)
    file_renamed = Signal(Path, Path)
    open_file_requested = Signal(Path)
    search_requested = Signal()

    def __init__(
        self,
        markdown_service: MarkdownService,
        file_service: FileService,
        parent=None,
    ):
        super().__init__(parent)
        self.md_service = markdown_service
        self.file_service = file_service

        self.document: Optional[Document] = None
        self._is_editing: bool = False
        self._original_content: str = ""
        self._show_sidebar: bool = True

        self.setStyleSheet(f"background-color: {COLOR_BG_MAIN};")
        self._build_ui()

    def _build_ui(self):
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # QSplitter for collapsible Explorer sidebar + Document area
        self.splitter = QSplitter(Qt.Orientation.Horizontal)
        self.splitter.setHandleWidth(1)
        self.splitter.setStyleSheet(f"""
            QSplitter::handle {{
                background-color: {COLOR_BORDER};
            }}
        """)

        # 1. Left Explorer Sidebar
        self.sidebar = self._build_sidebar()
        self.splitter.addWidget(self.sidebar)

        # 2. Right Content Area
        self.content_area = self._build_content_area()
        self.splitter.addWidget(self.content_area)

        # Initial splitter sizes
        self.splitter.setSizes([220, 980])
        main_layout.addWidget(self.splitter)

    def _build_sidebar(self) -> QWidget:
        sidebar = QFrame()
        sidebar.setMinimumWidth(160)
        sidebar.setMaximumWidth(350)
        sidebar.setStyleSheet(f"""
            QFrame {{
                background-color: #010409;
                border-right: 1px solid {COLOR_BORDER};
            }}
        """)
        s_layout = QVBoxLayout(sidebar)
        s_layout.setContentsMargins(12, 16, 12, 12)
        s_layout.setSpacing(10)

        # Header: "EXPLORER"
        h_layout = QHBoxLayout()
        exp_lbl = QLabel("EXPLORER")
        exp_lbl.setStyleSheet(f"color: {COLOR_TEXT_MUTED}; font-size: 11px; font-weight: 700; letter-spacing: 0.8px; border: none;")
        h_layout.addWidget(exp_lbl)
        h_layout.addStretch()

        s_layout.addLayout(h_layout)

        # Folder Tree
        self.tree = QTreeWidget()
        self.tree.setHeaderHidden(True)
        self.tree.setIndentation(14)
        self.tree.setStyleSheet(f"""
            QTreeWidget {{
                background-color: transparent;
                color: {COLOR_TEXT_PRIMARY};
                border: none;
                font-size: 13px;
            }}
            QTreeWidget::item {{
                padding: 4px 6px;
                border-radius: 4px;
            }}
            QTreeWidget::item:hover {{
                background-color: {COLOR_BG_CARD};
            }}
            QTreeWidget::item:selected {{
                background-color: #1F242C;
                color: {COLOR_ACCENT_BLUE};
            }}
        """)
        self.tree.itemClicked.connect(self._on_tree_item_clicked)
        s_layout.addWidget(self.tree, stretch=1)

        return sidebar

    def _build_content_area(self) -> QWidget:
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(32, 20, 32, 16)
        layout.setSpacing(12)

        # 1. Top Navigation Bar: Filename + Status Badge + Actions Menu
        top_bar = QHBoxLayout()
        top_bar.setSpacing(10)

        self.filename_lbl = QLabel("")
        self.filename_lbl.setStyleSheet(f"color: {COLOR_TEXT_PRIMARY}; font-size: 18px; font-weight: bold;")
        top_bar.addWidget(self.filename_lbl)

        # Status badge (Saved / Editing / Unsaved)
        self.badge_lbl = QLabel("Saved")
        self.badge_lbl.setFixedHeight(22)
        self.badge_lbl.setStyleSheet(f"""
            QLabel {{
                background-color: rgba(35, 134, 54, 0.2);
                color: {COLOR_ACCENT_GREEN};
                border: 1px solid rgba(35, 134, 54, 0.4);
                border-radius: 11px;
                padding: 0 10px;
                font-size: 12px;
                font-weight: 600;
            }}
        """)
        top_bar.addWidget(self.badge_lbl)

        top_bar.addStretch()

        # Toggle Explorer Sidebar Button
        self.sidebar_toggle_btn = QPushButton("📁")
        self.sidebar_toggle_btn.setFixedSize(30, 30)
        self.sidebar_toggle_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.sidebar_toggle_btn.setToolTip("Toggle Explorer Sidebar")
        self.sidebar_toggle_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {COLOR_TEXT_SECONDARY};
                border: 1px solid {COLOR_BORDER};
                border-radius: 6px;
                font-size: 14px;
            }}
            QPushButton:hover {{
                background-color: {COLOR_BG_CARD};
                color: {COLOR_TEXT_PRIMARY};
            }}
        """)
        self.sidebar_toggle_btn.clicked.connect(self._toggle_sidebar)
        top_bar.addWidget(self.sidebar_toggle_btn)

        # More Actions Button ("...")
        self.more_btn = QPushButton("•••")
        self.more_btn.setFixedSize(32, 30)
        self.more_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.more_btn.setStyleSheet(self.sidebar_toggle_btn.styleSheet())
        self.more_btn.clicked.connect(self._show_more_menu)
        top_bar.addWidget(self.more_btn)

        layout.addLayout(top_bar)

        # 2. Breadcrumb & Edit Button Bar
        sub_bar = QHBoxLayout()
        sub_bar.setSpacing(10)

        self.breadcrumb = BreadcrumbWidget()
        self.breadcrumb.back_requested.connect(self.back_requested.emit)
        self.breadcrumb.navigate_requested.connect(self.breadcrumb_navigate.emit)
        sub_bar.addWidget(self.breadcrumb, stretch=1)

        # Last modified label
        self.last_mod_lbl = QLabel("")
        self.last_mod_lbl.setStyleSheet(f"color: {COLOR_TEXT_MUTED}; font-size: 11px; font-weight: 600;")
        sub_bar.addWidget(self.last_mod_lbl)

        # Green "Edit" Button
        self.edit_btn = QPushButton("✎  Edit")
        self.edit_btn.setFixedSize(80, 32)
        self.edit_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.edit_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {COLOR_ACCENT_GREEN};
                color: #FFFFFF;
                border: 1px solid rgba(240, 246, 252, 0.1);
                border-radius: 6px;
                font-weight: 600;
                font-size: 13px;
            }}
            QPushButton:hover {{
                background-color: #2EA043;
            }}
        """)
        self.edit_btn.clicked.connect(self.enter_edit_mode)
        sub_bar.addWidget(self.edit_btn)

        layout.addLayout(sub_bar)

        # 3. Mode Tabs (Preview | Code)
        self.tabs_bar = QHBoxLayout()
        self.tabs_bar.setSpacing(6)

        self.preview_tab_btn = QPushButton("Preview")
        self.preview_tab_btn.setFixedSize(80, 30)
        self.preview_tab_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.preview_tab_btn.clicked.connect(lambda: self._switch_tab(0))
        self.tabs_bar.addWidget(self.preview_tab_btn)

        self.code_tab_btn = QPushButton("Code")
        self.code_tab_btn.setFixedSize(70, 30)
        self.code_tab_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.code_tab_btn.clicked.connect(lambda: self._switch_tab(1))
        self.tabs_bar.addWidget(self.code_tab_btn)

        self.tabs_bar.addStretch()
        layout.addLayout(self.tabs_bar)

        # 4. Central Document Viewer/Editor Stack
        self.stack = QStackedWidget()

        # Tab 0: Markdown Preview
        self.preview_widget = MarkdownPreview()
        self.stack.addWidget(self.preview_widget)

        # Tab 1: Markdown Source Editor
        self.editor_widget = MarkdownEditor()
        self.editor_widget.content_changed.connect(self._on_content_changed)
        self.stack.addWidget(self.editor_widget)

        # 5. Formatting Toolbar (visible only in editing mode)
        self.toolbar = EditorToolbar()
        self._connect_toolbar()
        self.toolbar.setVisible(False)
        layout.addWidget(self.toolbar)

        layout.addWidget(self.stack, stretch=1)

        # 6. Edit Actions Bar (Cancel, Save Changes - visible only in edit mode)
        self.edit_actions_bar = QWidget()
        e_layout = QHBoxLayout(self.edit_actions_bar)
        e_layout.setContentsMargins(0, 4, 0, 0)
        e_layout.setSpacing(10)
        e_layout.addStretch()

        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.setFixedSize(80, 34)
        self.cancel_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.cancel_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {COLOR_BG_CARD};
                color: {COLOR_TEXT_PRIMARY};
                border: 1px solid {COLOR_BORDER};
                border-radius: 6px;
                font-weight: 500;
            }}
            QPushButton:hover {{
                background-color: {COLOR_BG_SECONDARY};
            }}
        """)
        self.cancel_btn.clicked.connect(self.cancel_edit)
        e_layout.addWidget(self.cancel_btn)

        self.save_btn = QPushButton("Save Changes")
        self.save_btn.setFixedSize(120, 34)
        self.save_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.save_btn.setStyleSheet(f"""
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
        self.save_btn.clicked.connect(self.save_document)
        e_layout.addWidget(self.save_btn)

        self.edit_actions_bar.setVisible(False)
        layout.addWidget(self.edit_actions_bar)

        # 7. Status Bar (Format / Word Count)
        status_bar = QHBoxLayout()
        status_bar.setContentsMargins(4, 4, 4, 0)

        self.fmt_lbl = QLabel("Markdown")
        self.fmt_lbl.setStyleSheet(f"color: {COLOR_TEXT_MUTED}; font-size: 12px;")
        status_bar.addWidget(self.fmt_lbl)

        status_bar.addStretch()

        self.word_count_lbl = QLabel("Words: 0")
        self.word_count_lbl.setStyleSheet(f"color: {COLOR_TEXT_MUTED}; font-size: 12px;")
        status_bar.addWidget(self.word_count_lbl)

        layout.addLayout(status_bar)

        return container

    def _connect_toolbar(self):
        self.toolbar.undo_requested.connect(self.editor_widget.undo)
        self.toolbar.redo_requested.connect(self.editor_widget.redo)
        self.toolbar.bold_requested.connect(self.editor_widget.insert_bold)
        self.toolbar.italic_requested.connect(self.editor_widget.insert_italic)
        self.toolbar.strikethrough_requested.connect(self.editor_widget.insert_strikethrough)
        self.toolbar.inline_code_requested.connect(self.editor_widget.insert_inline_code)
        self.toolbar.code_block_requested.connect(self.editor_widget.insert_code_block)
        self.toolbar.heading_requested.connect(self.editor_widget.insert_heading)
        self.toolbar.list_unordered_requested.connect(self.editor_widget.insert_unordered_list)
        self.toolbar.list_ordered_requested.connect(self.editor_widget.insert_ordered_list)
        self.toolbar.task_list_requested.connect(self.editor_widget.insert_task_list)
        self.toolbar.blockquote_requested.connect(self.editor_widget.insert_blockquote)
        self.toolbar.hr_requested.connect(self.editor_widget.insert_horizontal_rule)
        self.toolbar.link_requested.connect(self.editor_widget.insert_link)
        self.toolbar.image_requested.connect(self.editor_widget.insert_image)
        self.toolbar.table_requested.connect(self.editor_widget.insert_table)
        self.toolbar.find_requested.connect(self.search_requested.emit)

    def _update_tab_buttons(self, active_index: int):
        active_style = f"""
            QPushButton {{
                background-color: {COLOR_BG_CARD};
                color: {COLOR_TEXT_PRIMARY};
                border: 1px solid {COLOR_BORDER};
                border-radius: 6px;
                font-weight: 600;
                font-size: 13px;
            }}
        """
        inactive_style = f"""
            QPushButton {{
                background-color: transparent;
                color: {COLOR_TEXT_MUTED};
                border: 1px solid transparent;
                border-radius: 6px;
                font-size: 13px;
            }}
            QPushButton:hover {{
                color: {COLOR_TEXT_PRIMARY};
                background-color: {COLOR_BG_SECONDARY};
            }}
        """
        if active_index == 0:
            self.preview_tab_btn.setStyleSheet(active_style)
            self.code_tab_btn.setStyleSheet(inactive_style)
        else:
            self.preview_tab_btn.setStyleSheet(inactive_style)
            self.code_tab_btn.setStyleSheet(active_style)

    def _switch_tab(self, index: int):
        self.stack.setCurrentIndex(index)
        self._update_tab_buttons(index)
        if index == 0:
            # Re-render preview with current text
            self._render_current_preview()

    def _render_current_preview(self):
        text = self.editor_widget.get_content()
        base_dir = self.document.path.parent if self.document else None
        html = self.md_service.render_to_html(text, base_path=base_dir)
        self.preview_widget.set_html(html)

    def _update_stats(self):
        text = self.editor_widget.get_content()
        words = self.md_service.count_words(text)
        self.word_count_lbl.setText(f"Words: {words}")

    def load_document(self, document: Document, breadcrumb_parts: list, enter_editing: bool = False):
        """Open a document. By default, it opens in Preview Mode."""
        self.document = document
        self._original_content = document.content
        self._is_editing = False

        self.filename_lbl.setText(document.path.name)
        self.breadcrumb.set_breadcrumb(breadcrumb_parts)

        # Last modified string
        if document.modified_at:
            mod_str = document.modified_at.strftime("LAST MODIFIED: %b %d, %Y").upper()
        else:
            mod_str = "LAST MODIFIED: JUST NOW"
        self.last_mod_lbl.setText(mod_str)

        # Set content into editor
        self.editor_widget.set_content(document.content)
        self.editor_widget.setReadOnly(True)

        self._update_stats()
        self._populate_sidebar_tree(document.path)

        if enter_editing or document.is_new:
            self.enter_edit_mode()
        else:
            self._exit_edit_mode_ui()
            self._switch_tab(0)  # Default Preview Mode

    def enter_edit_mode(self):
        """Switch to active editing mode."""
        self._is_editing = True
        self.editor_widget.setReadOnly(False)
        self._switch_tab(1)  # Switch to Code tab

        # Update Badge to orange "Editing"
        self.badge_lbl.setText("Editing")
        self.badge_lbl.setStyleSheet(f"""
            QLabel {{
                background-color: rgba(227, 164, 76, 0.2);
                color: {COLOR_EDITING};
                border: 1px solid rgba(227, 164, 76, 0.4);
                border-radius: 11px;
                padding: 0 10px;
                font-size: 12px;
                font-weight: 600;
            }}
        """)

        self.edit_btn.setVisible(False)
        self.toolbar.setVisible(True)
        self.edit_actions_bar.setVisible(True)
        self.editor_widget.setFocus()

    def _exit_edit_mode_ui(self):
        """Return UI to view mode."""
        self._is_editing = False
        self.editor_widget.setReadOnly(True)

        # Update Badge to green "Saved"
        self.badge_lbl.setText("Saved")
        self.badge_lbl.setStyleSheet(f"""
            QLabel {{
                background-color: rgba(35, 134, 54, 0.2);
                color: {COLOR_ACCENT_GREEN};
                border: 1px solid rgba(35, 134, 54, 0.4);
                border-radius: 11px;
                padding: 0 10px;
                font-size: 12px;
                font-weight: 600;
            }}
        """)

        self.edit_btn.setVisible(True)
        self.toolbar.setVisible(False)
        self.edit_actions_bar.setVisible(False)

    def cancel_edit(self):
        """Cancel editing, prompting if there are unsaved modifications."""
        current_text = self.editor_widget.get_content()
        if current_text != self._original_content:
            if not ConfirmDialog.ask(
                self,
                "Discard Changes",
                "You have unsaved changes. Are you sure you want to discard them?",
                confirm_text="Discard Changes",
                is_destructive=True,
            ):
                return

        self.editor_widget.set_content(self._original_content)
        self._exit_edit_mode_ui()
        self._switch_tab(0)

    def save_document(self) -> bool:
        """Save changes to the markdown file on disk."""
        if not self.document:
            return False

        content = self.editor_widget.get_content()
        self.document.content = content
        success, msg = self.file_service.save_file(self.document)
        if success:
            self._original_content = content
            self.document.is_modified = False
            self.document.is_new = False
            self._exit_edit_mode_ui()
            self._switch_tab(0)  # Return to preview mode

            if self.document.modified_at:
                self.last_mod_lbl.setText(self.document.modified_at.strftime("LAST MODIFIED: %b %d, %Y").upper())

            self.file_saved.emit(self.document.path)
            return True
        else:
            ConfirmDialog.ask(self, "Save Error", f"Could not save file: {msg}", confirm_text="OK")
            return False

    def check_unsaved_changes(self) -> bool:
        """Check if user has unsaved changes. Returns True if OK to navigate away."""
        if not self._is_editing:
            return True

        current_text = self.editor_widget.get_content()
        if current_text != self._original_content:
            res = ConfirmDialog.ask(
                self,
                "Unsaved Changes",
                f"Save changes to \"{self.document.path.name if self.document else 'document'}\" before closing?",
                confirm_text="Save",
                cancel_text="Discard",
            )
            if res:
                return self.save_document()
            else:
                return True
        return True

    def _on_content_changed(self):
        self._update_stats()
        if self._is_editing:
            current = self.editor_widget.get_content()
            if current != self._original_content:
                self.badge_lbl.setText("Modified")
                self.badge_lbl.setStyleSheet(f"""
                    QLabel {{
                        background-color: rgba(210, 153, 34, 0.2);
                        color: #D29922;
                        border: 1px solid rgba(210, 153, 34, 0.4);
                        border-radius: 11px;
                        padding: 0 10px;
                        font-size: 12px;
                        font-weight: 600;
                    }}
                """)

    def _toggle_sidebar(self):
        self._show_sidebar = not self._show_sidebar
        self.sidebar.setVisible(self._show_sidebar)

    def _show_more_menu(self):
        if not self.document:
            return

        menu = QMenu(self)
        menu.setStyleSheet(f"""
            QMenu {{
                background-color: {COLOR_BG_CARD};
                color: {COLOR_TEXT_PRIMARY};
                border: 1px solid {COLOR_BORDER};
                border-radius: 6px;
                padding: 4px;
            }}
            QMenu::item {{
                padding: 6px 16px;
                border-radius: 4px;
            }}
            QMenu::item:selected {{
                background-color: {COLOR_BG_SECONDARY};
            }}
            QMenu::separator {{
                height: 1px;
                background-color: {COLOR_BORDER};
                margin: 4px 0;
            }}
        """)

        reveal_act = menu.addAction("Reveal in Explorer")
        copy_path_act = menu.addAction("Copy Full Path")
        menu.addSeparator()
        dup_act = menu.addAction("Duplicate File")

        action = menu.exec(self.more_btn.mapToGlobal(self.more_btn.rect().bottomLeft()))
        if action == reveal_act:
            self.file_service.reveal_in_explorer(self.document.path)
        elif action == copy_path_act:
            self.file_service.copy_path_to_clipboard(self.document.path)
        elif action == dup_act:
            success, msg, new_path = self.file_service.duplicate_file(self.document.path)
            if success and new_path:
                self.open_file_requested.emit(new_path)

    def _populate_sidebar_tree(self, current_file: Path):
        """Populate sidebar tree with parent folder contents."""
        self.tree.clear()
        parent_dir = current_file.parent
        root_item = QTreeWidgetItem(self.tree, [f"📁 {parent_dir.name}"])
        root_item.setExpanded(True)

        try:
            for item in sorted(parent_dir.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower())):
                if item.is_dir() and not item.name.startswith("."):
                    folder_item = QTreeWidgetItem(root_item, [f"📁 {item.name}"])
                    folder_item.setData(0, Qt.ItemDataRole.UserRole, item)
                elif item.is_file() and item.suffix.lower() in [".md", ".markdown"]:
                    icon_prefix = "📄 "
                    file_item = QTreeWidgetItem(root_item, [f"{icon_prefix}{item.name}"])
                    file_item.setData(0, Qt.ItemDataRole.UserRole, item)
                    if item.resolve() == current_file.resolve():
                        self.tree.setCurrentItem(file_item)
        except Exception as e:
            logger.error(f"Error reading parent dir for sidebar tree: {e}")

    def _on_tree_item_clicked(self, item: QTreeWidgetItem, col: int):
        path = item.data(0, Qt.ItemDataRole.UserRole)
        if path and isinstance(path, Path) and path.is_file():
            if self.document and path.resolve() != self.document.path.resolve():
                if self.check_unsaved_changes():
                    self.open_file_requested.emit(path)
