"""Unit and integration tests for UI components, pages, and MainWindow."""

import pytest
from pathlib import Path
from PySide6.QtWidgets import QApplication
from app.core.config import AppConfig
from app.core.application import MarkdownStudioApp
from app.models.document import Document
from app.models.file_item import FileItem
from app.models.workspace import Workspace
from app.ui.components.category_card import CategoryCard
from app.ui.components.file_list_item import FileListItem
from app.ui.components.breadcrumb import BreadcrumbWidget
from app.ui.components.toolbar import EditorToolbar
from app.ui.components.markdown_editor import MarkdownEditor
from app.ui.components.markdown_preview import MarkdownPreview
from app.ui.pages.welcome_page import WelcomePage
from app.ui.pages.home_page import HomePage
from app.ui.pages.category_page import CategoryPage
from app.ui.pages.editor_page import EditorPage
from app.ui.pages.settings_page import SettingsPage


@pytest.fixture(scope="session")
def qapp():
    """Ensure single QApplication instance for Qt tests."""
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    return app


def test_ui_components_init(qapp, tmp_path):
    # CategoryCard
    card = CategoryCard(folder_path=tmp_path / "Notes", file_count=5)
    assert card is not None

    # FileListItem
    f_path = tmp_path / "test.md"
    f_path.write_text("# Test", encoding="utf-8")
    item = FileItem(path=f_path, is_directory=False)
    row = FileListItem(item)
    assert row is not None

    # BreadcrumbWidget
    crumb = BreadcrumbWidget()
    crumb.set_breadcrumb([("My Workspace", tmp_path), ("Notes", None)])
    assert crumb is not None

    # Toolbar
    toolbar = EditorToolbar()
    assert toolbar is not None

    # MarkdownEditor
    editor = MarkdownEditor()
    editor.set_content("# Heading 1\nSome text")
    assert "Heading 1" in editor.get_content()

    # MarkdownPreview
    preview = MarkdownPreview()
    preview.set_html("<h1>Heading</h1>")
    assert preview is not None


def test_ui_pages_and_navigation(qapp, tmp_path):
    ws_dir = tmp_path / "TestWS"
    ws_dir.mkdir()
    (ws_dir / "Project Notes").mkdir()
    doc_path = ws_dir / "Project Notes" / "TalkSync.md"
    doc_path.write_text("# TalkSync\nReal-time chat.", encoding="utf-8")

    ws = Workspace(name="TestWS", path=ws_dir)
    doc = Document(path=doc_path, content=doc_path.read_text(encoding="utf-8"))

    # Welcome Page
    welcome = WelcomePage()
    welcome.update_recent_workspaces([{"name": "TestWS", "path": str(ws_dir)}])
    assert welcome is not None

    # Home Page
    home = HomePage()
    home.set_workspace(ws, [{"path": str(doc_path), "name": "TalkSync.md"}])
    assert home is not None

    # Category Page
    cat = CategoryPage()
    items = [FileItem(path=doc_path, is_directory=False)]
    cat.load_folder(ws_dir / "Project Notes", [("TestWS", ws_dir), ("Project Notes", None)], items)
    assert cat is not None


def test_app_and_main_window_lifecycle(qapp, tmp_path):
    app = MarkdownStudioApp(argv=[])
    success = app.initialize()
    assert success is True
    assert app.main_window is not None

    # Test opening workspace
    ws_dir = tmp_path / "AppWorkspace"
    ws_dir.mkdir()
    (ws_dir / "Docs").mkdir()
    md_file = ws_dir / "Docs" / "Intro.md"
    md_file.write_text("# Introduction to Markdown Studio", encoding="utf-8")

    app.main_window.open_workspace_by_path(ws_dir)
    assert app.main_window.current_workspace is not None
    assert app.main_window.current_workspace.path == ws_dir

    # Test opening markdown file -> defaults to Preview Mode
    app.main_window.open_markdown_file(md_file)
    assert app.main_window.editor_page.document is not None
    assert app.main_window.editor_page.stack.currentIndex() == 0  # 0 is Preview Mode!

    # Test entering edit mode
    app.main_window.editor_page.enter_edit_mode()
    assert app.main_window.editor_page._is_editing is True
    assert app.main_window.editor_page.stack.currentIndex() == 1  # 1 is Code editor tab!

    # Test saving
    app.main_window.editor_page.editor_widget.set_content("# Intro Modified")
    saved = app.main_window.editor_page.save_document()
    assert saved is True
    assert md_file.read_text(encoding="utf-8") == "# Intro Modified"
    assert app.main_window.editor_page.stack.currentIndex() == 0  # Returned to preview!
