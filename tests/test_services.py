"""Unit tests for core services."""

from pathlib import Path
from app.core.config import AppConfig
from app.services.file_service import FileService
from app.services.folder_service import FolderService
from app.services.markdown_service import MarkdownService
from app.services.workspace_service import WorkspaceService
from app.services.search_service import SearchService


def test_workspace_service(tmp_path):
    config = AppConfig()
    ws_service = WorkspaceService(config)

    # 1. Create workspace
    ws_path = tmp_path / "My Test Workspace"
    success, msg = ws_service.create_workspace("My Test Workspace", ws_path, create_default_categories=True)
    assert success is True
    assert ws_path.exists()
    assert (ws_path / "Project Notes").exists()
    assert (ws_path / "Development").exists()
    assert ws_service.current_workspace is not None

    # 2. Open workspace
    success, msg = ws_service.open_workspace(ws_path)
    assert success is True
    assert ws_service.current_workspace.path == ws_path


def test_file_and_folder_service(tmp_path):
    config = AppConfig()
    folder_service = FolderService()
    file_service = FileService(config)

    # 1. Create Folder
    success, msg, new_folder = folder_service.create_folder("Docs", tmp_path)
    assert success is True
    assert new_folder.exists()

    # 2. Create File
    success, msg, new_file = file_service.create_file("guide.md", new_folder, "# Guide Content")
    assert success is True
    assert new_file.exists()
    assert "# Guide Content" in new_file.read_text(encoding="utf-8")

    # 3. Duplicate File
    success, msg, copy_file = file_service.duplicate_file(new_file)
    assert success is True
    assert copy_file.exists()

    # 4. Rename File
    success, msg, renamed_file = file_service.rename_file(new_file, "user_guide.md")
    assert success is True
    assert renamed_file.name == "user_guide.md"
    assert renamed_file.exists()
    assert not new_file.exists()

    # 5. List folder contents
    items = folder_service.list_contents(new_folder)
    assert len(items) == 2  # user_guide.md and copy


def test_markdown_service():
    md_service = MarkdownService()
    sample_md = """# Document Title

This is a paragraph with **bold** and *italic* and `inline code`.

- [ ] Task 1
- [x] Task 2

| Feature | Status |
| --- | --- |
| Preview | Done |

```python
print("Hello World")
```
"""
    # Title extraction
    title = md_service.extract_title(sample_md)
    assert title == "Document Title"

    # HTML render
    html = md_service.render_to_html(sample_md)
    assert "<!DOCTYPE html>" in html
    assert "Document Title</h1>" in html
    assert "checkbox" in html
    assert "table" in html
    assert "highlight" in html
    assert "print" in html
    assert "#0D1117" in html  # Dark background CSS


def test_search_service(tmp_path):
    search_service = SearchService()

    file1 = tmp_path / "NoteA.md"
    file1.write_text("# Career Guide\nUseful career tips and advice.", encoding="utf-8")

    file2 = tmp_path / "NoteB.md"
    file2.write_text("# Python Tricks\nLearn list comprehensions.", encoding="utf-8")

    # Search by filename
    results = search_service.search_workspace(tmp_path, "NoteA")
    assert len(results) >= 1
    assert any(r.path == file1 for r in results)

    # Search by content
    results = search_service.search_workspace(tmp_path, "career")
    assert len(results) >= 1
    assert any(r.path == file1 and r.match_type == "content" for r in results)
