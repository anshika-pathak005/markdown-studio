"""End-to-end workflow verification for Markdown Studio."""

import pytest
from pathlib import Path
from PySide6.QtWidgets import QApplication
from app.core.application import MarkdownStudioApp
from app.models.document import Document
from app.services.export_service import ExportService


@pytest.fixture(scope="session")
def qapp():
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    return app


def test_full_application_lifecycle_and_workflows(qapp, tmp_path):
    # 1. Initialize application
    app = MarkdownStudioApp(argv=[])
    assert app.initialize() is True
    mw = app.main_window

    # Show welcome page explicitly to test empty state
    mw.show_welcome_page()
    assert mw.stack.currentWidget() == mw.welcome_page

    # 3. Create a new workspace
    ws_dir = tmp_path / "My Markdown Workspace"
    success, msg = app.workspace_service.create_workspace("My Markdown Workspace", ws_dir, create_default_categories=True)
    assert success is True
    assert ws_dir.exists()
    assert (ws_dir / "Project Notes").exists()
    assert (ws_dir / "Development").exists()
    assert (ws_dir / "Learning").exists()
    assert (ws_dir / "Personal").exists()

    # Open the workspace in Main Window
    mw.show_home_page(app.workspace_service.current_workspace)
    assert mw.stack.currentWidget() == mw.home_page
    assert mw.current_workspace.name == "My Markdown Workspace"

    # 4. Open Category page
    proj_notes = ws_dir / "Project Notes"
    mw.open_category(proj_notes)
    assert mw.stack.currentWidget() == mw.category_page
    assert mw._current_folder == proj_notes

    # 5. Create a new Markdown file from template in this category
    tpl_content = app.main_window._get_template_content("Project Documentation")
    assert len(tpl_content) > 0
    success, msg, new_file = app.file_service.create_file("TalkSync.md", proj_notes, tpl_content)
    assert success is True
    assert new_file.exists()

    # 6. Open newly created file in MainWindow with edit mode
    mw.open_markdown_file(new_file, enter_editing=True)
    assert mw.stack.currentWidget() == mw.editor_page
    assert mw.editor_page._is_editing is True
    assert mw.editor_page.stack.currentIndex() == 1  # Code editor active

    # 7. Modify and save document
    editor = mw.editor_page.editor_widget
    editor.set_content("# TalkSync\nA real-time messaging application.\n\n## Features\n- Fast\n- Secure")
    save_ok = mw.editor_page.save_document()
    assert save_ok is True
    assert mw.editor_page._is_editing is False
    assert mw.editor_page.stack.currentIndex() == 0  # Reverted to default Preview mode!

    # 8. Re-opening existing file must default to normal Preview Mode
    mw.show_home_page(mw.current_workspace)
    mw.open_markdown_file(new_file, enter_editing=False)
    assert mw.editor_page._is_editing is False
    assert mw.editor_page.stack.currentIndex() == 0  # Default Preview mode!
    assert mw.editor_page.editor_widget.isReadOnly() is True  # Read-only!

    # 9. Code tab is read-only when not editing
    mw.editor_page._switch_tab(1)
    assert mw.editor_page.editor_widget.isReadOnly() is True

    # 10. Clicking Edit activates editing mode
    mw.editor_page.enter_edit_mode()
    assert mw.editor_page._is_editing is True
    assert mw.editor_page.editor_widget.isReadOnly() is False
    assert mw.editor_page.toolbar.isHidden() is False

    # 11. Test formatting helpers
    cursor_pos = editor.textCursor().position()
    editor.insert_bold()
    assert "**" in editor.get_content()

    # 12. Create a nested subfolder
    subfolder_path = proj_notes / "CareerPilot"
    success, msg, created_sub = app.folder_service.create_folder("CareerPilot", proj_notes)
    assert success is True
    assert created_sub.exists()

    # 13. Workspace-wide Search
    results = app.search_service.search_workspace(ws_dir, "TalkSync")
    assert len(results) >= 1
    assert any(r.path == new_file for r in results)

    # 14. Document Export (HTML and PDF)
    doc = Document(path=new_file, content=new_file.read_text(encoding="utf-8"))
    html_out = tmp_path / "export.html"
    success, msg = app.export_service.export_to_html(doc, html_out)
    assert success is True
    assert html_out.exists()

    pdf_out = tmp_path / "export.pdf"
    success, msg = app.export_service.export_to_pdf(doc, pdf_out)
    assert success is True
    assert pdf_out.exists()

    # 15. Duplicate, Rename, and Delete
    success, msg, dup_file = app.file_service.duplicate_file(new_file)
    assert success is True
    assert dup_file.exists()

    success, msg, renamed_file = app.file_service.rename_file(dup_file, "TalkSync_Archive.md")
    assert success is True
    assert renamed_file.name == "TalkSync_Archive.md"
    assert renamed_file.exists()

    success, msg = app.file_service.delete_file(renamed_file, use_trash=False)
    assert success is True
    assert not renamed_file.exists()
