"""Main application window for Markdown Studio."""

from pathlib import Path
from typing import Optional, List, Tuple
from PySide6.QtCore import Qt
from PySide6.QtGui import QAction, QCloseEvent, QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QFileDialog,
    QMainWindow,
    QStackedWidget,
    QStatusBar,
    QWidget,
)
from app.core.config import AppConfig
from app.core.constants import (
    APP_NAME,
    APP_TAGLINE,
    COLOR_BG_MAIN,
    COLOR_BORDER,
    COLOR_TEXT_MUTED,
    COLOR_TEXT_PRIMARY,
    DEFAULT_WINDOW_HEIGHT,
    DEFAULT_WINDOW_WIDTH,
    MIN_WINDOW_HEIGHT,
    MIN_WINDOW_WIDTH,
)
from app.models.document import Document
from app.models.file_item import FileItem
from app.models.workspace import Workspace
from app.services.export_service import ExportService
from app.services.file_service import FileService
from app.services.folder_service import FolderService
from app.services.markdown_service import MarkdownService
from app.services.search_service import SearchService
from app.services.settings_service import SettingsService
from app.services.workspace_service import WorkspaceService
from app.ui.dialogs.confirm_dialog import ConfirmDialog
from app.ui.dialogs.create_file_dialog import CreateFileDialog
from app.ui.dialogs.create_folder_dialog import CreateFolderDialog
from app.ui.dialogs.create_workspace_dialog import CreateWorkspaceDialog
from app.ui.dialogs.rename_dialog import RenameDialog
from app.ui.dialogs.search_dialog import SearchDialog
from app.ui.pages.category_page import CategoryPage
from app.ui.pages.editor_page import EditorPage
from app.ui.pages.home_page import HomePage
from app.ui.pages.settings_page import SettingsPage
from app.ui.pages.welcome_page import WelcomePage
from app.utils.logger import get_logger

logger = get_logger(__name__)


class MainWindow(QMainWindow):
    """Primary application window hosting the stacked navigation pages and central services."""

    def __init__(
        self,
        config: AppConfig,
        workspace_service: WorkspaceService,
        file_service: FileService,
        folder_service: FolderService,
        markdown_service: MarkdownService,
        search_service: SearchService,
        export_service: ExportService,
        settings_service: SettingsService,
        parent=None,
    ):
        super().__init__(parent)
        self.config = config
        self.workspace_service = workspace_service
        self.file_service = file_service
        self.folder_service = folder_service
        self.md_service = markdown_service
        self.search_service = search_service
        self.export_service = export_service
        self.settings_service = settings_service

        self.current_workspace: Optional[Workspace] = None
        self._current_folder: Optional[Path] = None
        self._breadcrumb_history: List[Tuple[str, Optional[Path]]] = []

        self.setWindowTitle(APP_NAME)
        self.setMinimumSize(MIN_WINDOW_WIDTH, MIN_WINDOW_HEIGHT)
        self.resize(DEFAULT_WINDOW_WIDTH, DEFAULT_WINDOW_HEIGHT)
        self.setStyleSheet(f"background-color: {COLOR_BG_MAIN}; color: {COLOR_TEXT_PRIMARY};")

        self._build_ui()
        self._setup_shortcuts()
        self._restore_window_state()

    def _build_ui(self):
        # Central Stacked Widget
        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        # 0. Welcome Page
        self.welcome_page = WelcomePage()
        self.welcome_page.create_workspace_requested.connect(self.show_create_workspace_dialog)
        self.welcome_page.open_folder_requested.connect(self.prompt_open_existing_folder)
        self.welcome_page.open_recent_requested.connect(self.open_workspace_by_path)
        self.welcome_page.remove_recent_requested.connect(self._remove_recent_workspace)
        self.stack.addWidget(self.welcome_page)

        # 1. Home Dashboard Page
        self.home_page = HomePage()
        self.home_page.category_clicked.connect(self.open_category)
        self.home_page.new_category_requested.connect(self.prompt_create_folder)
        self.home_page.new_file_requested.connect(self.prompt_create_file)
        self.home_page.search_requested.connect(self.show_search_dialog)
        self.home_page.file_clicked.connect(self.open_markdown_file)
        self.home_page.settings_requested.connect(self.show_settings_page)
        self.stack.addWidget(self.home_page)

        # 2. Category / Folder Browser Page
        self.category_page = CategoryPage()
        self.category_page.file_clicked.connect(self.open_markdown_file)
        self.category_page.folder_clicked.connect(self.open_category)
        self.category_page.back_requested.connect(self._handle_back_navigation)
        self.category_page.breadcrumb_navigate.connect(self._handle_breadcrumb_navigation)
        self.category_page.new_file_requested.connect(self.prompt_create_file)
        self.category_page.new_folder_requested.connect(self.prompt_create_folder)
        self.category_page.action_requested.connect(self._handle_file_action)
        self.stack.addWidget(self.category_page)

        # 3. Document Editor Page
        self.editor_page = EditorPage(
            markdown_service=self.md_service,
            file_service=self.file_service,
        )
        self.editor_page.back_requested.connect(self._handle_back_navigation)
        self.editor_page.breadcrumb_navigate.connect(self._handle_breadcrumb_navigation)
        self.editor_page.open_file_requested.connect(self.open_markdown_file)
        self.editor_page.search_requested.connect(self.show_search_dialog)
        self.editor_page.file_saved.connect(self._on_file_saved)
        self.stack.addWidget(self.editor_page)

        # 4. Settings Page
        self.settings_page = SettingsPage(settings_service=self.settings_service)
        self.settings_page.back_requested.connect(self._handle_back_navigation)
        self.settings_page.settings_saved.connect(self._on_settings_saved)
        self.stack.addWidget(self.settings_page)

    def _setup_shortcuts(self):
        # Ctrl + N: New File
        QShortcut(QKeySequence("Ctrl+N"), self, self.prompt_create_file)
        # Ctrl + Shift + N: New Folder
        QShortcut(QKeySequence("Ctrl+Shift+N"), self, self.prompt_create_folder)
        # Ctrl + O: Open File
        QShortcut(QKeySequence("Ctrl+O"), self, self._prompt_open_file)
        # Ctrl + Shift + O: Open Workspace
        QShortcut(QKeySequence("Ctrl+Shift+O"), self, self.prompt_open_existing_folder)
        # Ctrl + S: Save
        QShortcut(QKeySequence("Ctrl+S"), self, self._handle_save_shortcut)
        # Ctrl + F: Search
        QShortcut(QKeySequence("Ctrl+F"), self, self.show_search_dialog)
        # Ctrl + ,: Settings
        QShortcut(QKeySequence("Ctrl+,"), self, self.show_settings_page)

    # ------------------------------------------------------------------
    # Navigation Methods
    # ------------------------------------------------------------------

    def show_welcome_page(self):
        """Display the welcome / empty state landing page."""
        self.current_workspace = None
        self._current_folder = None
        self.setWindowTitle(APP_NAME)
        recent = self.config.get_recent_workspaces()
        self.welcome_page.update_recent_workspaces(recent)
        self.stack.setCurrentIndex(0)

    def show_home_page(self, workspace: Workspace):
        """Display the main workspace dashboard."""
        self.current_workspace = workspace
        self._current_folder = workspace.path
        self._breadcrumb_history = [(workspace.display_name, workspace.path)]
        self.setWindowTitle(f"{workspace.display_name} - {APP_NAME}")

        recent_files = self.config.get_recent_files()
        self.home_page.set_workspace(workspace, recent_files)
        self.stack.setCurrentIndex(1)

    def open_category(self, folder_path: Path):
        """Display a category or subfolder view."""
        if not folder_path.exists():
            ConfirmDialog.ask(self, "Folder Missing", f"The folder {folder_path.name} could not be found.", confirm_text="OK")
            return

        self._current_folder = folder_path
        self._update_breadcrumb_for_folder(folder_path)

        items = self.folder_service.list_contents(folder_path, sort_by=self.settings_service.get_default_sort())
        self.category_page.load_folder(folder_path, self._breadcrumb_history, items)
        self.stack.setCurrentIndex(2)

    def open_markdown_file(self, file_path: Path, enter_editing: bool = False):
        """Open a Markdown file. By default opens in Preview Mode."""
        if not file_path.exists():
            ConfirmDialog.ask(self, "File Missing", f"The file {file_path.name} could not be found.", confirm_text="OK")
            return

        if self.stack.currentWidget() == self.editor_page:
            if not self.editor_page.check_unsaved_changes():
                return

        success, msg, doc = self.file_service.open_file(file_path)
        if not success or not doc:
            ConfirmDialog.ask(self, "Open Error", f"Could not open file: {msg}", confirm_text="OK")
            return

        self.setWindowTitle(f"{file_path.name} - {APP_NAME}")
        self._update_breadcrumb_for_file(file_path)
        self.editor_page.load_document(doc, self._breadcrumb_history, enter_editing=enter_editing)
        self.stack.setCurrentIndex(3)

    def show_settings_page(self):
        """Show the preferences page."""
        self.settings_page.load_settings()
        self.stack.setCurrentIndex(4)

    def _update_breadcrumb_for_folder(self, folder: Path):
        parts: List[Tuple[str, Optional[Path]]] = []
        if self.current_workspace:
            parts.append((self.current_workspace.display_name, self.current_workspace.path))
            try:
                rel = folder.relative_to(self.current_workspace.path)
                curr = self.current_workspace.path
                for seg in rel.parts:
                    curr = curr / seg
                    parts.append((seg, curr))
            except Exception:
                parts.append((folder.name, folder))
        else:
            parts.append((folder.name, folder))
        self._breadcrumb_history = parts

    def _update_breadcrumb_for_file(self, file_path: Path):
        self._update_breadcrumb_for_folder(file_path.parent)
        self._breadcrumb_history.append((file_path.name, None))

    def _handle_back_navigation(self):
        current_idx = self.stack.currentIndex()
        if current_idx == 4:  # Settings
            if self.current_workspace:
                self.show_home_page(self.current_workspace)
            else:
                self.show_welcome_page()
        elif current_idx == 3:  # Editor
            if not self.editor_page.check_unsaved_changes():
                return
            if self.document_parent_folder and self.document_parent_folder != self.current_workspace.path:
                self.open_category(self.document_parent_folder)
            elif self.current_workspace:
                self.show_home_page(self.current_workspace)
            else:
                self.show_welcome_page()
        elif current_idx == 2:  # Category
            if self._current_folder and self.current_workspace and self._current_folder.parent != self.current_workspace.path and self._current_folder != self.current_workspace.path:
                self.open_category(self._current_folder.parent)
            elif self.current_workspace:
                self.show_home_page(self.current_workspace)
            else:
                self.show_welcome_page()

    @property
    def document_parent_folder(self) -> Optional[Path]:
        if self.editor_page and self.editor_page.document:
            return self.editor_page.document.path.parent
        return None

    def _handle_breadcrumb_navigation(self, index: int):
        if index < len(self._breadcrumb_history):
            label, path = self._breadcrumb_history[index]
            if path and path.is_dir():
                if self.current_workspace and path.resolve() == self.current_workspace.path.resolve():
                    self.show_home_page(self.current_workspace)
                else:
                    self.open_category(path)

    # ------------------------------------------------------------------
    # Actions & Dialogs
    # ------------------------------------------------------------------

    def show_create_workspace_dialog(self):
        dialog = CreateWorkspaceDialog(parent=self)
        if dialog.exec() == CreateWorkspaceDialog.DialogCode.Accepted:
            name = dialog.workspace_name
            target = dialog.workspace_location
            success, msg = self.workspace_service.create_workspace(name, target)
            if success and self.workspace_service.current_workspace:
                self.show_home_page(self.workspace_service.current_workspace)
            else:
                ConfirmDialog.ask(self, "Creation Failed", msg or "Could not create workspace.")

    def prompt_open_existing_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Workspace Folder")
        if folder:
            self.open_workspace_by_path(Path(folder))

    def open_workspace_by_path(self, path: Path):
        success, msg = self.workspace_service.open_workspace(path)
        if success and self.workspace_service.current_workspace:
            self.show_home_page(self.workspace_service.current_workspace)
        else:
            ConfirmDialog.ask(self, "Workspace Error", msg or "Could not open workspace.", confirm_text="OK")
            self.show_welcome_page()

    def _remove_recent_workspace(self, path_str: str):
        self.workspace_service.remove_from_recent(path_str)
        self.welcome_page.update_recent_workspaces(self.config.get_recent_workspaces())

    def prompt_create_file(self, target_folder: Optional[Path] = None):
        if not self.current_workspace:
            return
        folder = target_folder or self._current_folder or self.current_workspace.path
        dialog = CreateFileDialog(
            current_folder=folder,
            workspace_root=self.current_workspace.path,
            parent=self,
        )
        if dialog.exec() == CreateFileDialog.DialogCode.Accepted:
            name = dialog.file_name
            dest = dialog.save_location
            template = dialog.template
            tpl_content = self._get_template_content(template)

            success, msg, file_path = self.file_service.create_file(name, dest, tpl_content)
            if success and file_path:
                # Newly created files immediately enter editing mode
                self.open_markdown_file(file_path, enter_editing=True)
            else:
                ConfirmDialog.ask(self, "Error", msg or "Failed to create file.")

    def prompt_create_folder(self, target_parent: Optional[Path] = None):
        if not self.current_workspace:
            return
        parent_dir = target_parent or self._current_folder or self.current_workspace.path
        dialog = CreateFolderDialog(parent_path=parent_dir, parent=self)
        if dialog.exec() == CreateFolderDialog.DialogCode.Accepted:
            name = dialog.folder_name
            success, msg, new_path = self.folder_service.create_folder(name, parent_dir)
            if success and new_path:
                if self.stack.currentWidget() == self.category_page:
                    self.open_category(parent_dir)
                else:
                    self.show_home_page(self.current_workspace)
            else:
                ConfirmDialog.ask(self, "Error", msg or "Failed to create folder.")

    def show_search_dialog(self):
        if not self.current_workspace:
            return
        dialog = SearchDialog(
            workspace_path=self.current_workspace.path,
            search_service=self.search_service,
            parent=self,
        )
        dialog.file_selected.connect(self.open_markdown_file)
        dialog.exec()

    def _prompt_open_file(self):
        if not self.current_workspace:
            return
        start_dir = str(self._current_folder or self.current_workspace.path)
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Open Markdown Document",
            start_dir,
            "Markdown Files (*.md *.markdown);;All Files (*.*)",
        )
        if file_path:
            self.open_markdown_file(Path(file_path))

    def _handle_save_shortcut(self):
        if self.stack.currentWidget() == self.editor_page:
            self.editor_page.save_document()

    def _handle_file_action(self, path: Path, action: str):
        if action == "open":
            if path.is_dir():
                self.open_category(path)
            else:
                self.open_markdown_file(path)
        elif action == "rename":
            self._prompt_rename(path)
        elif action == "duplicate":
            success, msg, new_path = self.file_service.duplicate_file(path)
            if success:
                self._refresh_current_view()
        elif action == "copy_path":
            self.file_service.copy_path_to_clipboard(path)
        elif action == "reveal":
            self.file_service.reveal_in_explorer(path)
        elif action == "delete":
            self._prompt_delete(path)

    def _prompt_rename(self, path: Path):
        dialog = RenameDialog(current_name=path.name, is_file=path.is_file(), parent=self)
        if dialog.exec() == RenameDialog.DialogCode.Accepted:
            new_name = dialog.new_name
            if path.is_file():
                success, msg, new_path = self.file_service.rename_file(path, new_name)
            else:
                success, msg, new_path = self.folder_service.rename_folder(path, new_name)

            if success:
                self._refresh_current_view()
            else:
                ConfirmDialog.ask(self, "Rename Failed", msg)

    def _prompt_delete(self, path: Path):
        item_type = "file" if path.is_file() else "folder"
        if ConfirmDialog.ask(
            self,
            f"Delete {item_type.capitalize()}",
            f"Are you sure you want to delete \"{path.name}\"?",
            detail="The item will be moved to the Recycle Bin.",
            confirm_text="Delete",
            is_destructive=True,
        ):
            if path.is_file():
                success, msg = self.file_service.delete_file(path)
            else:
                success, msg = self.folder_service.delete_folder(path)

            if success:
                self._refresh_current_view()
            else:
                ConfirmDialog.ask(self, "Delete Failed", msg)

    def _refresh_current_view(self):
        if self.stack.currentWidget() == self.category_page and self._current_folder:
            self.open_category(self._current_folder)
        elif self.stack.currentWidget() == self.home_page and self.current_workspace:
            self.show_home_page(self.current_workspace)

    def _on_file_saved(self, path: Path):
        recent_files = self.config.get_recent_files()
        if self.current_workspace:
            self.home_page.set_workspace(self.current_workspace, recent_files)

    def _on_settings_saved(self):
        # Apply font settings if open in editor
        family = self.settings_service.get_font_family()
        size = self.settings_service.get_font_size()
        self.editor_page.editor_widget.set_font_family_and_size(family, size)
        self.editor_page.editor_widget.set_line_numbers_visible(self.settings_service.get_line_numbers())
        self._handle_back_navigation()

    def _get_template_content(self, template_name: str) -> str:
        name_map = {
            "Blank Document": "blank.md",
            "Project Documentation": "project_documentation.md",
            "Meeting Notes": "meeting_notes.md",
            "Learning Notes": "learning_notes.md",
            "API Documentation": "api_documentation.md",
            "Technical Documentation": "technical_documentation.md",
            "Daily Notes": "daily_notes.md",
        }
        filename = name_map.get(template_name, "blank.md")
        tpl_path = Path(__file__).parent.parent / "resources" / "templates" / filename
        if tpl_path.exists():
            return tpl_path.read_text(encoding="utf-8")
        return ""

    # ------------------------------------------------------------------
    # Window State Restoration & Close Event
    # ------------------------------------------------------------------

    def _restore_window_state(self):
        state = self.config.get_window_state()
        w = state.get("width", DEFAULT_WINDOW_WIDTH)
        h = state.get("height", DEFAULT_WINDOW_HEIGHT)
        self.resize(w, h)
        x = state.get("x", -1)
        y = state.get("y", -1)
        if x > 0 and y > 0:
            self.move(x, y)
        if state.get("maximized", False):
            self.showMaximized()

    def closeEvent(self, event: QCloseEvent):
        # Check unsaved changes on active editor
        if self.stack.currentWidget() == self.editor_page:
            if not self.editor_page.check_unsaved_changes():
                event.ignore()
                return

        # Persist window state
        is_max = self.isMaximized()
        geom = self.normalGeometry() if is_max else self.geometry()
        self.config.set_window_state(
            x=geom.x(),
            y=geom.y(),
            width=geom.width(),
            height=geom.height(),
            maximized=is_max,
        )
        self.config.save()
        event.accept()
