"""Python-JavaScript bridge for Markdown Studio.

Exposes clean, serializable API methods to the React frontend while preserving
all underlying Python services, models, filesystem logic, and configurations.
"""

from __future__ import annotations

import datetime
import shutil
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import webview

from app.core.config import config
from app.core.constants import (
    APP_NAME,
    DEFAULT_CATEGORIES,
    SORT_OPTIONS,
    TEMPLATES,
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
from app.utils.file_helpers import (
    count_chars,
    count_words,
    estimate_reading_time,
    get_file_size_str,
    get_relative_path,
)
from app.utils.logger import get_logger

logger = get_logger("markdown_studio.bridge")


class ApiBridge:
    """JS-accessible API bridge passed to pywebview.

    Every public method on this class is directly callable from JavaScript via
    ``window.pywebview.api.<method_name>(*args)`` and returns a Promise.

    NOTE: All internal references and services MUST have a leading underscore (`_`)
    so pywebview's function discovery mechanism does not inspect or reflect into
    native OS windows, .NET Controls, COM interfaces, or service object trees.
    """

    def __init__(self, window: Optional[webview.Window] = None) -> None:
        self._window: Optional[webview.Window] = window
        self._config = config
        self._workspace_service = WorkspaceService(self._config)
        self._file_service = FileService(self._config)
        self._folder_service = FolderService()
        self._markdown_service = MarkdownService()
        self._search_service = SearchService()
        self._export_service = ExportService(self._markdown_service)
        self._settings_service = SettingsService(self._config)

    def set_window(self, window: webview.Window) -> None:
        """Bind the active webview window reference for native dialogs."""
        self._window = window

    # ------------------------------------------------------------------
    # Initial State & Configuration
    # ------------------------------------------------------------------

    def windows_integration(self, action="status"):
        from app.services.windows_integration import integration
        if action in ("register", "remove"):
            import sys
            if sys.platform == "win32":
                import ctypes
                if ctypes.windll.user32.MessageBoxW(None, f"{action.title()} Markdown Studio Explorer integration for this Windows account?", "Markdown Studio", 0x34) != 6:
                    return integration("status")
        return integration(action)

    def get_initial_state(self) -> Dict[str, Any]:
        """Fetch bootstrap state for the frontend.
        
        Never automatically selects or opens a folder. The user always starts on the Homepage.
        Excludes any deleted or non-existent projects from the project list.
        """
        recent_ws = self.get_recent_workspaces()
        settings = self.get_settings()
        default_base = str(self._config.get("default_workspace_base", ""))

        return {
            "app_name": APP_NAME,
            "default_workspace_base": default_base,
            "workspace": None,  # NEVER automatically open previous folder
            "recent_workspaces": recent_ws,
            "recent_files": [],  # Removed unwanted recent files
            "settings": settings,
            "templates": TEMPLATES,
            "sort_options": SORT_OPTIONS,
        }

    # ------------------------------------------------------------------
    # Project / Workspace Operations
    # ------------------------------------------------------------------

    def create_workspace(self, name: str, location: str) -> Dict[str, Any]:
        """Create a new folder at location and register it as an active project."""
        try:
            name = name.strip()
            if not name:
                return {"success": False, "error": "Folder name cannot be empty."}

            location = location.strip()
            if not location:
                return {"success": False, "error": "Please select a parent location."}

            base_path = Path(location)
            if not base_path.exists():
                return {"success": False, "error": f"Parent location does not exist: {location}"}

            # Create destination folder
            if base_path.name.lower() != name.lower():
                target_path = base_path / name
            else:
                target_path = base_path

            success, msg = self._workspace_service.create_workspace(
                name=name,
                path=target_path,
                create_default_categories=False,  # Never create predefined categories
            )
            if not success or not self._workspace_service.current_workspace:
                return {"success": False, "error": msg or "Failed to create folder."}

            ws_data = self._serialize_workspace(self._workspace_service.current_workspace)
            return {"success": True, "workspace": ws_data}
        except Exception as e:
            logger.error(f"create_workspace error: {e}", exc_info=True)
            return {"success": False, "error": str(e)}

    def open_workspace(self, path_str: str) -> Dict[str, Any]:
        """Open an existing folder as the active project and register it."""
        try:
            target_path = Path(path_str)
            if not target_path.exists():
                return {"success": False, "error": f"Folder '{path_str}' does not exist."}
            if not target_path.is_dir():
                return {"success": False, "error": f"Path is not a directory: {path_str}"}

            success, msg = self._workspace_service.open_workspace(target_path)
            if not success or not self._workspace_service.current_workspace:
                return {"success": False, "error": msg or "Failed to open folder."}

            ws_data = self._serialize_workspace(self._workspace_service.current_workspace)
            return {"success": True, "workspace": ws_data}
        except Exception as e:
            logger.error(f"open_workspace error: {e}", exc_info=True)
            return {"success": False, "error": str(e)}

    def get_recent_workspaces(self) -> List[Dict[str, Any]]:
        """Return formatted projects list, filtering out any deleted/non-existent folders."""
        raw_list = self._config.get_recent_workspaces()
        results = []
        for item in raw_list:
            p_str = item.get("path", "")
            if not p_str:
                continue
            p_obj = Path(p_str)
            # Only include projects whose folder actually exists on disk
            if p_obj.exists() and p_obj.is_dir():
                results.append({
                    "path": str(p_obj.resolve()),
                    "name": item.get("name") or p_obj.name,
                    "last_opened": item.get("last_opened", ""),
                    "exists": True,
                    "pinned": bool(item.get("pinned", False)),
                })
        return results

    def pin_recent_workspace(self, path_str: str, pinned: bool) -> bool:
        for item in self._config.get_recent_workspaces():
            if item.get("path") == path_str:
                item["pinned"] = bool(pinned)
                self._config.save()
                return True
        return False

    def remove_recent_workspace(self, path_str: str) -> bool:
        """Remove a project from registered projects list."""
        self._workspace_service.remove_from_recent(path_str)
        return True

    def browse_folder(self, initial_directory: Optional[str] = None) -> Optional[str]:
        """Open native Windows directory selection dialog."""
        if not self._window:
            logger.warning("browse_folder called but self._window is not set")
            return None
        try:
            start_dir = initial_directory
            if not start_dir or not Path(start_dir).exists():
                configured_base = self._config.get("default_workspace_base", "")
                if configured_base and Path(configured_base).exists():
                    start_dir = configured_base
                else:
                    start_dir = str(Path.home())

            dialog_type = getattr(webview.FileDialog, "FOLDER", webview.FOLDER_DIALOG)
            res = self._window.create_file_dialog(
                dialog_type,
                directory=start_dir,
            )
            if res and len(res) > 0:
                return str(Path(res[0]).resolve())
            return None
        except Exception as e:
            logger.error(f"browse_folder error: {e}", exc_info=True)
            return None

    def import_folder_as_category(self, source_path_str: str) -> Dict[str, Any]:
        """Import an existing directory into the current project as a category."""
        if not self._workspace_service.current_workspace:
            return {"success": False, "error": "No active project."}

        try:
            src = Path(source_path_str)
            if not src.exists() or not src.is_dir():
                return {"success": False, "error": "Source path is not a valid directory."}

            ws_root = self._workspace_service.current_workspace.path
            dest = ws_root / src.name

            if dest.resolve() == src.resolve():
                ws_data = self._serialize_workspace(self._workspace_service.current_workspace)
                return {"success": True, "workspace": ws_data}

            if dest.exists():
                return {"success": False, "error": f"A category named '{src.name}' already exists in this project."}

            # Copy tree into workspace
            shutil.copytree(src, dest)
            ws_data = self._serialize_workspace(self._workspace_service.current_workspace)
            return {"success": True, "workspace": ws_data}
        except Exception as e:
            logger.error(f"import_folder_as_category error: {e}", exc_info=True)
            return {"success": False, "error": str(e)}

    # ------------------------------------------------------------------
    # Category / Folder Browser Operations
    # ------------------------------------------------------------------

    def get_folder_contents(self, folder_path_str: str, sort_by: str = "recently_modified") -> Dict[str, Any]:
        """List files and subfolders in a directory."""
        try:
            folder_path = Path(folder_path_str)
            if not folder_path.exists():
                return {"success": False, "error": f"Folder does not exist: {folder_path_str}"}

            items = self._folder_service.list_contents(folder_path, sort_by=sort_by)
            serialized_items = [self._serialize_file_item(item) for item in items]

            # Breadcrumbs computation relative to current workspace
            breadcrumbs = self._compute_breadcrumbs(folder_path)

            file_count = sum(1 for it in items if not it.is_directory)
            folder_count = sum(1 for it in items if it.is_directory)

            return {
                "success": True,
                "folder_name": folder_path.name,
                "folder_path": str(folder_path.resolve()),
                "breadcrumbs": breadcrumbs,
                "items": serialized_items,
                "file_count": file_count,
                "folder_count": folder_count,
            }
        except Exception as e:
            logger.error(f"get_folder_contents error: {e}", exc_info=True)
            return {"success": False, "error": str(e)}

    def create_folder(self, name: str, parent_path_str: str) -> Dict[str, Any]:
        """Create a new folder on disk."""
        try:
            parent_path = Path(parent_path_str)
            success, msg, new_path = self._folder_service.create_folder(name, parent_path)
            if not success or not new_path:
                return {"success": False, "error": msg or "Failed to create folder."}
            return {"success": True, "path": str(new_path.resolve())}
        except Exception as e:
            logger.error(f"create_folder error: {e}", exc_info=True)
            return {"success": False, "error": str(e)}

    # ------------------------------------------------------------------
    # File Operations
    # ------------------------------------------------------------------

    def create_file(self, name: str, location_str: str, template_name: str = "Blank Document") -> Dict[str, Any]:
        """Create a new markdown file with optional template."""
        try:
            location = Path(location_str)
            template_content = self._get_template_content(template_name)
            success, msg, file_path = self._file_service.create_file(name, location, template_content)
            if not success or not file_path:
                return {"success": False, "error": msg or "Failed to create file."}

            # Open file immediately
            _, _, doc = self._file_service.open_file(file_path)
            doc_data = self._serialize_document(doc) if doc else None
            if doc_data:
                doc_data["is_new"] = True

            # Sidebar parent folder tree items
            parent_items = self._folder_service.list_contents(file_path.parent)
            serialized_sidebar = [self._serialize_file_item(it) for it in parent_items]

            return {
                "success": True,
                "path": str(file_path.resolve()),
                "document": doc_data,
                "breadcrumbs": self._compute_breadcrumbs(file_path),
                "sidebar_items": serialized_sidebar,
            }
        except Exception as e:
            logger.error(f"create_file error: {e}", exc_info=True)
            return {"success": False, "error": str(e)}

    def _link_path(self, source, target):
        from urllib.parse import unquote
        ws = self._workspace_service.current_workspace
        if not ws:
            raise ValueError("No active workspace")
        root = ws.path.resolve()
        origin = Path(source).resolve()
        if not origin.is_relative_to(root):
            raise PermissionError("Link outside workspace")
        dest = (origin.parent / unquote(target)).resolve()
        if not dest.is_relative_to(root):
            raise PermissionError("Link outside workspace")
        return dest

    def resolve_link(self, source, target):
        import base64
        import mimetypes
        import webbrowser
        from urllib.parse import urlsplit, unquote
        try:
            if target.lower().startswith(("https://", "http://")):
                webbrowser.open(target)
                return {"kind": "external"}
            raw, _, anchor = target.partition("#")
            dest = self._link_path(source, raw) if raw else self._link_path(source, Path(source).name)
            suffix = dest.suffix.lower()
            if suffix in (".md", ".markdown"):
                return {"kind": "file" if dest.is_file() else "missing", "path": str(dest), "name": dest.name, "anchor": unquote(anchor)}
            if suffix in (".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".ico", ".svg", ".avif") and dest.is_file():
                if dest.stat().st_size > 30 * 1024 * 1024:
                    raise ValueError("Image exceeds 30 MB")
                mime = mimetypes.guess_type(str(dest))[0] or "image/png"
                return {"kind": "image", "name": dest.name, "url": "data:" + mime + ";base64," + base64.b64encode(dest.read_bytes()).decode("ascii")}
            raise ValueError("Unsupported or missing linked file")
        except Exception as e:
            return {"kind": "error", "error": str(e)}

    def save_media(self, source, data):
        """Save image bytes in the active workspace; never fetch arbitrary URLs."""
        import base64
        import re
        import uuid
        import os
        try:
            match = re.fullmatch(r"data:image/(png|jpeg|gif|webp|bmp|svg\+xml|avif);base64,([A-Za-z0-9+/=]+)", data)
            if not match or len(data) > 42 * 1024 * 1024:
                raise ValueError("Unsupported image or image too large")
            kind, payload = match.groups()
            raw = base64.b64decode(payload, validate=True)
            if not raw or len(raw) > 30 * 1024 * 1024:
                raise ValueError("Invalid image size")
            if kind == "svg+xml":
                import xml.etree.ElementTree as ET
                if b"<!DOCTYPE" in raw.upper() or b"<!ENTITY" in raw.upper():
                    raise ValueError("Unsafe SVG declaration")
                svg = ET.fromstring(raw)
                if svg.tag != "{http://www.w3.org/2000/svg}svg":
                    raise ValueError("Invalid SVG")
                for el in svg.iter():
                    if el.tag.split("}")[-1].lower() in {"script", "foreignobject", "iframe", "object", "embed", "style", "animate", "set", "animatetransform", "animatemotion"}:
                        raise ValueError("Active SVG content cannot be saved")
                    for key, value in el.attrib.items():
                        name = key.split("}")[-1].lower()
                        if name.startswith("on") or name == "style" or (name == "href" and not value.startswith("#")) or re.search(r"url\(\s*[^#]", value, re.I):
                            raise ValueError("Unsafe SVG attribute")
            root = self._workspace_service.current_workspace.path.resolve()
            origin = self._link_path(source, Path(source).name)
            ext = {"jpeg":"jpg", "svg+xml":"svg"}.get(kind, kind)
            dest = (root / "assets" / "images" / (uuid.uuid4().hex + "." + ext)).resolve()
            if not dest.is_relative_to(root):
                raise PermissionError("Image outside workspace")
            dest.parent.mkdir(parents=True, exist_ok=True)
            with dest.open("xb") as f:
                f.write(raw)
            return {"success": True, "path": os.path.relpath(dest, origin.parent).replace(os.sep, "/")}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def create_linked_file(self, source, target, parents):
        try:
            dest = self._link_path(source, target)
            if dest.suffix.lower() not in (".md", ".markdown"):
                raise ValueError("Only Markdown files can be created")
            if parents:
                dest.parent.mkdir(parents=True, exist_ok=True)
            with dest.open("x", encoding="utf-8"):
                pass
            result = self.open_file(str(dest))
            if result.get("document"):
                result["document"]["is_new"] = True
            return result
        except Exception as e:
            return {"success": False, "error": str(e)}

    def open_file(self, file_path_str: str) -> Dict[str, Any]:
        """Open and read a markdown file."""
        try:
            file_path = Path(file_path_str)
            if not file_path.exists():
                return {"success": False, "error": f"File does not exist: {file_path_str}"}

            success, msg, doc = self._file_service.open_file(file_path)
            if not success or not doc:
                return {"success": False, "error": msg or "Could not open file."}

            doc_data = self._serialize_document(doc)
            breadcrumbs = self._compute_breadcrumbs(file_path)

            # Sidebar parent folder tree items
            parent_items = self._folder_service.list_contents(file_path.parent)
            serialized_sidebar = [self._serialize_file_item(it) for it in parent_items]

            return {
                "success": True,
                "document": doc_data,
                "breadcrumbs": breadcrumbs,
                "sidebar_items": serialized_sidebar,
                "parent_name": file_path.parent.name,
            }
        except Exception as e:
            logger.error(f"open_file error: {e}", exc_info=True)
            return {"success": False, "error": str(e)}

    def save_file(self, file_path_str: str, content: str) -> Dict[str, Any]:
        """Save document content atomically to disk."""
        try:
            file_path = Path(file_path_str)
            doc = Document(path=file_path, content=content)
            success, msg = self._file_service.save_file(doc)
            if not success:
                return {"success": False, "error": msg or "Could not save file."}

            stat = file_path.stat()
            mod_dt = datetime.datetime.fromtimestamp(stat.st_mtime)
            mod_str = mod_dt.strftime("LAST MODIFIED: %b %d, %Y").upper()

            return {
                "success": True,
                "modified_at": mod_str,
                "word_count": self._markdown_service.count_words(content),
            }
        except Exception as e:
            logger.error(f"save_file error: {e}", exc_info=True)
            return {"success": False, "error": str(e)}

    def rename_item(self, path_str: str, new_name: str, is_file: bool) -> Dict[str, Any]:
        """Rename a file or folder on disk."""
        try:
            path = Path(path_str)
            if is_file:
                success, msg, new_path = self._file_service.rename_file(path, new_name)
            else:
                success, msg, new_path = self._folder_service.rename_folder(path, new_name)

            if not success or not new_path:
                return {"success": False, "error": msg or "Rename failed."}

            return {"success": True, "new_path": str(new_path.resolve())}
        except Exception as e:
            logger.error(f"rename_item error: {e}", exc_info=True)
            return {"success": False, "error": str(e)}

    def delete_item(self, path_str: str, is_file: bool) -> Dict[str, Any]:
        """Delete file or directory to Recycle Bin."""
        try:
            path = Path(path_str)
            if is_file:
                success, msg = self._file_service.delete_file(path, use_trash=True)
            else:
                success, msg = self._folder_service.delete_folder(path, use_trash=True)

            if not success:
                return {"success": False, "error": msg or "Delete failed."}

            return {"success": True}
        except Exception as e:
            logger.error(f"delete_item error: {e}", exc_info=True)
            return {"success": False, "error": str(e)}

    def duplicate_file(self, file_path_str: str) -> Dict[str, Any]:
        """Duplicate a markdown file."""
        try:
            path = Path(file_path_str)
            success, msg, new_path = self._file_service.duplicate_file(path)
            if not success or not new_path:
                return {"success": False, "error": msg or "Duplicate failed."}
            return {"success": True, "new_path": str(new_path.resolve())}
        except Exception as e:
            logger.error(f"duplicate_file error: {e}", exc_info=True)
            return {"success": False, "error": str(e)}

    def copy_text_to_clipboard(self, text: str) -> bool:
        """Write Unicode text to the Windows clipboard without elevation."""
        import ctypes
        import time
        from ctypes import wintypes
        if not isinstance(text, str) or "\x00" in text:
            return False
        try:
            user = ctypes.WinDLL("user32", use_last_error=True)
            kernel = ctypes.WinDLL("kernel32", use_last_error=True)
            kernel.GlobalAlloc.argtypes = [wintypes.UINT, ctypes.c_size_t]
            kernel.GlobalAlloc.restype = wintypes.HGLOBAL
            kernel.GlobalLock.argtypes = [wintypes.HGLOBAL]
            kernel.GlobalLock.restype = ctypes.c_void_p
            kernel.GlobalUnlock.argtypes = [wintypes.HGLOBAL]
            kernel.GlobalFree.argtypes = [wintypes.HGLOBAL]
            kernel.GlobalFree.restype = wintypes.HGLOBAL
            user.OpenClipboard.argtypes = [wintypes.HWND]
            user.SetClipboardData.argtypes = [wintypes.UINT, wintypes.HANDLE]
            user.SetClipboardData.restype = wintypes.HANDLE
            # A real owner window is needed when emptying the clipboard.
            user.CreateWindowExW.argtypes = [wintypes.DWORD, wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.DWORD, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, wintypes.HWND, wintypes.HMENU, wintypes.HINSTANCE, ctypes.c_void_p]
            user.CreateWindowExW.restype = wintypes.HWND
            user.DestroyWindow.argtypes = [wintypes.HWND]
            hwnd = user.CreateWindowExW(0, "STATIC", "", 0, 0, 0, 0, 0, None, None, None, None)
            if not hwnd:
                return False
            handle = None
            opened = False
            try:
                data = text.encode("utf-16-le") + b"\x00\x00"
                handle = kernel.GlobalAlloc(2, len(data))
                if not handle:
                    return False
                ptr = kernel.GlobalLock(handle)
                if not ptr:
                    return False
                try:
                    ctypes.memmove(ptr, data, len(data))
                finally:
                    kernel.GlobalUnlock(handle)
                for _ in range(10):
                    if user.OpenClipboard(hwnd):
                        opened = True
                        break
                    time.sleep(0.03)
                if not opened or not user.EmptyClipboard():
                    return False
                if not user.SetClipboardData(13, handle):
                    return False
                handle = None  # Windows now owns the memory.
                return True
            finally:
                if opened:
                    user.CloseClipboard()
                if handle:
                    kernel.GlobalFree(handle)
                user.DestroyWindow(hwnd)
        except Exception:
            logger.exception("Clipboard write failed")
            return False

    def copy_path_to_clipboard(self, path_str: str) -> bool:
        return self.copy_text_to_clipboard(path_str)

    def reveal_in_explorer(self, path_str: str) -> bool:
        """Reveal file or folder in Windows Explorer."""
        try:
            self._file_service.reveal_in_explorer(Path(path_str))
            return True
        except Exception as e:
            logger.error(f"reveal_in_explorer error: {e}", exc_info=True)
            return False

    # ------------------------------------------------------------------
    # Search & Export Operations
    # ------------------------------------------------------------------

    def search_workspace(self, query: str) -> List[Dict[str, Any]]:
        """Search project documents by name and content."""
        if not self._workspace_service.current_workspace or not query.strip():
            return []

        ws_path = self._workspace_service.current_workspace.path
        raw_results = self._search_service.search_workspace(ws_path, query)

        serialized = []
        for r in raw_results:
            serialized.append({
                "path": str(r.path.resolve()),
                "name": r.path.name,
                "match_type": r.match_type,
                "line_number": r.line_number,
                "line_text": r.line_text,
                "relative_location": str(r.path.parent.relative_to(ws_path)),
            })
        return serialized

    def export_document(self, file_path_str: str, format_type: str) -> Dict[str, Any]:
        """Export document to HTML, PDF, or Markdown."""
        try:
            file_path = Path(file_path_str)
            if not file_path.exists():
                return {"success": False, "error": "File does not exist."}

            doc = Document(path=file_path, content=file_path.read_text(encoding="utf-8"))

            if not self._window:
                return {"success": False, "error": "Window not available for export dialog."}

            ext = f".{format_type.lower()}"
            dialog_type = getattr(webview.FileDialog, "SAVE", webview.SAVE_DIALOG)
            dest = self._window.create_file_dialog(
                dialog_type,
                directory=str(file_path.parent),
                save_filename=f"{file_path.stem}{ext}",
            )
            if not dest:
                return {"success": False, "error": "Export cancelled."}

            out_path = Path(dest if isinstance(dest, str) else dest[0])

            if format_type.lower() == "html":
                success, msg = self._export_service.export_to_html(doc, out_path)
            elif format_type.lower() == "pdf":
                success, msg = self._export_service.export_to_pdf(doc, out_path)
            else:
                success, msg = self._export_service.export_markdown(doc, out_path)

            return {"success": success, "error": msg if not success else None, "out_path": str(out_path)}
        except Exception as e:
            logger.error(f"export_document error: {e}", exc_info=True)
            return {"success": False, "error": str(e)}

    # ------------------------------------------------------------------
    # Settings Operations
    # ------------------------------------------------------------------

    def get_settings(self) -> Dict[str, Any]:
        """Fetch all settings."""
        return {
            "font_family": self._settings_service.get_font_family(),
            "font_size": self._settings_service.get_font_size(),
            "tab_size": self._settings_service.get_tab_size(),
            "word_wrap": self._settings_service.get_word_wrap(),
            "line_numbers": self._settings_service.get_line_numbers(),
            "autosave_interval": self._settings_service.get_autosave_interval(),
            "default_open_mode": self._settings_service.get_default_open_mode(),
            "default_sort": self._settings_service.get_default_sort(),
            "restore_last_session": self._settings_service.get_restore_last_session(),
            "confirm_before_delete": self._settings_service.get_confirm_before_delete(),
            "unsaved_warnings": self._settings_service.get_unsaved_warnings(),
            "default_workspace_base": self._config.get("default_workspace_base", ""),
        }

    def save_settings(self, settings: Dict[str, Any]) -> bool:
        """Persist updated settings."""
        try:
            if "font_family" in settings:
                self._settings_service.set_font_family(settings["font_family"])
            if "font_size" in settings:
                self._settings_service.set_font_size(settings["font_size"])
            if "tab_size" in settings:
                self._settings_service.set_tab_size(settings["tab_size"])
            if "word_wrap" in settings:
                self._settings_service.set_word_wrap(settings["word_wrap"])
            if "line_numbers" in settings:
                self._settings_service.set_line_numbers(settings["line_numbers"])
            if "default_open_mode" in settings:
                self._settings_service.set_default_open_mode(settings["default_open_mode"])
            if "default_sort" in settings:
                self._settings_service.set_default_sort(settings["default_sort"])
            if "restore_last_session" in settings:
                self._settings_service.set_restore_last_session(settings["restore_last_session"])
            if "confirm_before_delete" in settings:
                self._settings_service.set_confirm_before_delete(settings["confirm_before_delete"])
            if "unsaved_warnings" in settings:
                self._settings_service.set_unsaved_warnings(settings["unsaved_warnings"])
            if "default_workspace_base" in settings:
                self._config.set("default_workspace_base", str(settings["default_workspace_base"]).strip())
                self._config.save()
            return True
        except Exception as e:
            logger.error(f"save_settings error: {e}", exc_info=True)
            return False

    # ------------------------------------------------------------------
    # Serializers & Helpers
    # ------------------------------------------------------------------

    def _serialize_workspace(self, ws: Workspace) -> Dict[str, Any]:
        """Serialize project with only actual subdirectories as categories and root markdown files."""
        categories = []
        for cat in ws.get_categories():
            f_count = len([f for f in cat.rglob("*") if f.is_file() and f.suffix.lower() in [".md", ".markdown"]])
            subfolder_count = len([d for d in cat.iterdir() if d.is_dir()])
            try:
                mtime = cat.stat().st_mtime
                mod_str = datetime.datetime.fromtimestamp(mtime).strftime("%b %d, %Y")
            except Exception:
                mod_str = ""

            categories.append({
                "name": cat.name,
                "path": str(cat.resolve()),
                "file_count": f_count,
                "folder_count": subfolder_count,
                "modified_str": mod_str,
            })

        # Also get any root markdown files directly in the project root
        root_files = []
        try:
            from app.core.constants import MARKDOWN_EXTENSIONS
            for item in sorted(ws.path.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True):
                if item.name.startswith("."):
                    continue
                if item.is_file() and item.suffix.lower() in MARKDOWN_EXTENSIONS:
                    try:
                        mtime = item.stat().st_mtime
                        mod_str = datetime.datetime.fromtimestamp(mtime).strftime("%b %d, %Y")
                    except Exception:
                        mod_str = ""
                    root_files.append({
                        "name": item.name,
                        "path": str(item.resolve()),
                        "is_directory": False,
                        "is_markdown": True,
                        "modified_str": mod_str,
                        "parent_name": ws.display_name,
                    })
        except Exception as e:
            logger.error(f"_serialize_workspace root_files error: {e}")

        return {
            "name": ws.name,
            "path": str(ws.path.resolve()),
            "display_name": ws.display_name,
            "categories": categories,
            "root_files": root_files,
        }

    def _serialize_file_item(self, item: FileItem) -> Dict[str, Any]:
        mod_str = ""
        if item.modified_at:
            mod_str = item.modified_at.strftime("%b %d, %Y")
        return {
            "name": item.name,
            "path": str(item.path.resolve()),
            "is_directory": item.is_directory,
            "is_markdown": item.is_markdown,
            "modified_str": mod_str,
            "parent_name": item.parent_name,
        }

    def _serialize_document(self, doc: Document) -> Dict[str, Any]:
        mod_str = ""
        if doc.modified_at:
            mod_str = doc.modified_at.strftime("LAST MODIFIED: %b %d, %Y").upper()
        else:
            mod_str = "LAST MODIFIED: JUST NOW"

        content = doc.content or ""
        return {
            "name": doc.path.name,
            "path": str(doc.path.resolve()),
            "content": content,
            "title": doc.title,
            "modified_at": mod_str,
            "word_count": self._markdown_service.count_words(content),
            "char_count": count_chars(content),
            "reading_time": estimate_reading_time(content),
            "is_new": doc.is_new,
        }

    def _compute_breadcrumbs(self, current_path: Path) -> List[Dict[str, str]]:
        ws = self._workspace_service.current_workspace
        if not ws:
            return [{"name": current_path.name, "path": str(current_path.resolve())}]

        crumbs = [{"name": ws.display_name, "path": str(ws.path.resolve())}]
        try:
            rel = current_path.relative_to(ws.path)
            curr = ws.path
            for part in rel.parts:
                curr = curr / part
                crumbs.append({"name": part, "path": str(curr.resolve())})
        except Exception:
            crumbs.append({"name": current_path.name, "path": str(current_path.resolve())})

        return crumbs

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
    # Window Controls (Frameless Title Bar)
    # ------------------------------------------------------------------

    def minimize_window(self) -> bool:
        """Minimize the desktop application window."""
        if self._window:
            try:
                self._window.minimize()
                return True
            except Exception as e:
                logger.error(f"minimize_window error: {e}")
        return False

    def toggle_maximize_window(self) -> bool:
        """Toggle maximize/restore for the desktop application window without offset."""
        if not self._window:
            return False
        try:
            import ctypes

            class RECT(ctypes.Structure):
                _fields_ = [
                    ('left', ctypes.c_long),
                    ('top', ctypes.c_long),
                    ('right', ctypes.c_long),
                    ('bottom', ctypes.c_long),
                ]

            rect = RECT()
            ctypes.windll.user32.SystemParametersInfoW(0x0030, 0, ctypes.byref(rect), 0)
            work_w = rect.right - rect.left
            work_h = rect.bottom - rect.top

            hwnd = 0
            try:
                if hasattr(self._window, "native") and self._window.native:
                    hwnd = int(self._window.native.Handle.ToInt64())
            except Exception:
                pass
            if not hwnd:
                hwnd = ctypes.windll.user32.GetForegroundWindow()

            if not hwnd:
                self._window.maximize()
                return True

            curr_rect = RECT()
            ctypes.windll.user32.GetWindowRect(hwnd, ctypes.byref(curr_rect))
            curr_w = curr_rect.right - curr_rect.left
            curr_h = curr_rect.bottom - curr_rect.top

            # If already at work area bounds, restore to 1200x800 centered
            if abs(curr_w - work_w) <= 12 and abs(curr_h - work_h) <= 12 and abs(curr_rect.left - rect.left) <= 12:
                restore_w = min(1200, work_w - 60)
                restore_h = min(800, work_h - 60)
                restore_x = rect.left + (work_w - restore_w) // 2
                restore_y = rect.top + (work_h - restore_h) // 2
                ctypes.windll.user32.SetWindowPos(hwnd, 0, restore_x, restore_y, restore_w, restore_h, 0x0004 | 0x0040 | 0x0020)
            else:
                # Maximize to full working area (rect.left, rect.top, work_w, work_h)
                ctypes.windll.user32.SetWindowPos(hwnd, 0, rect.left, rect.top, work_w, work_h, 0x0004 | 0x0040 | 0x0020)
            return True
        except Exception as e:
            logger.error(f"toggle_maximize_window error: {e}")
            try:
                self._window.maximize()
                return True
            except Exception:
                return False

    def close_window(self) -> bool:
        """Close and exit the desktop application."""
        if self._window:
            try:
                self._window.destroy()
                return True
            except Exception as e:
                logger.error(f"close_window error: {e}")
        return False

    def start_drag(self) -> None:
        """Initiate native OS window dragging on mouse down."""
        if not self._window:
            return
        try:
            import ctypes
            hwnd = 0
            try:
                if hasattr(self._window, "native") and self._window.native:
                    hwnd = int(self._window.native.Handle.ToInt64())
            except Exception:
                pass
            if not hwnd:
                hwnd = ctypes.windll.user32.GetForegroundWindow()
            if hwnd:
                WM_NCLBUTTONDOWN = 0xA1
                HTCAPTION = 0x2
                ctypes.windll.user32.ReleaseCapture()
                ctypes.windll.user32.SendMessageW(hwnd, WM_NCLBUTTONDOWN, HTCAPTION, 0)
        except Exception as e:
            logger.debug(f"start_drag error: {e}")

