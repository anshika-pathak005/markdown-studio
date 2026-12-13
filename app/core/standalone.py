"""Restricted bridge for a single explicitly selected Markdown document."""
import os
import stat
import hashlib
import threading
import queue
import secrets
from pathlib import Path
from app.core.bridge import ApiBridge
from app.models.document import Document
from app.models.workspace import Workspace
from app.utils.file_helpers import atomic_write


def validate_file(value):
    p = Path(value)
    if not p.is_absolute() or p.suffix.lower() not in ('.md', '.markdown'):
        raise ValueError('Select an absolute Markdown file path')
    if str(p).startswith(('\\\\', '//')) or p.is_symlink():
        raise ValueError('Network and symbolic link paths are not supported')
    p = p.resolve(strict=True)
    if not p.is_file() or p.suffix.lower() not in ('.md', '.markdown') or p.stat().st_size > 20*1024*1024:
        raise ValueError('Invalid Markdown file or file exceeds 20 MB')
    return p

class StandaloneBridge:
    def __init__(self, path):
        self._path = validate_file(path)
        self._bridge = ApiBridge()
        self._bridge._workspace_service.current_workspace = Workspace(self._path.parent.name, self._path.parent)
        self._lock = threading.RLock()
        self._dirty = False
        self._instance = None
        self._pending = None
        raw = self._path.read_bytes()
        self._digest = hashlib.sha256(raw).digest()
        self._bom = raw.startswith(b'\xef\xbb\xbf')
        self._content = raw.decode('utf-8-sig')
    def poll_open_request(self):
        if not self._instance or self._pending:
            return None
        try:
            path = self._instance.requests.get_nowait()
        except queue.Empty:
            return None
        try:
            window = self._bridge._window
            window.restore()
            window.show()
            try:
                import ctypes
                hwnd = int(window.native.Handle.ToInt64())
                ctypes.windll.user32.SetForegroundWindow(ctypes.c_void_p(hwnd))
            except Exception:
                pass
        except Exception:
            pass
        try:
            path = validate_file(path)
            if path == self._path:
                return None
            raw = path.read_bytes()
            raw.decode('utf-8-sig')
            token = secrets.token_hex(16)
            self._pending = (token, path)
            return {'token': token, 'name': path.name}
        except Exception as exc:
            return {'error': str(exc)}

    def finish_open_request(self, token, action, content=None):
        with self._lock:
            if not self._pending or self._pending[0] != token:
                return {'success': False, 'error': 'Open request expired'}
            path = self._pending[1]
            try:
                if action == 'cancel':
                    return {'success': True}
                if action not in ('save', 'discard'):
                    raise ValueError('Invalid action')
                path = validate_file(path)
                raw = path.read_bytes()
                new_content = raw.decode('utf-8-sig')
                new_workspace = Workspace(path.parent.name, path.parent)
                document = self._bridge._serialize_document(Document(path, new_content))
                if action == 'save':
                    result = self.save_file(str(self._path), content)
                    if not result['success']:
                        return result
                self._bridge._workspace_service.current_workspace = new_workspace
                self._path = path
                self._content = new_content
                self._digest = hashlib.sha256(raw).digest()
                self._bom = raw.startswith(b'\xef\xbb\xbf')
                self._dirty = False
                return {'success': True, 'document': document}
            except Exception as exc:
                return {'success': False, 'error': str(exc)}
            finally:
                self._pending = None

    def _check(self, path):
        if validate_file(path) != self._path:
            raise PermissionError('Only the selected Markdown file is accessible')
    def get_initial_state(self):
        return {'standalone': True, 'document': self._bridge._serialize_document(Document(self._path, self._content)), 'settings': self._bridge.get_settings()}
    def save_file(self, path, content):
        try:
            with self._lock:
                self._check(path)
                if not isinstance(content, str) or len(content.encode('utf-8')) > 20*1024*1024: raise ValueError('Invalid content size')
                if hashlib.sha256(self._path.read_bytes()).digest() != self._digest: raise ValueError('File changed externally. Reopen before saving.')
                if not self._path.stat().st_mode & stat.S_IWRITE or not os.access(self._path, os.W_OK): raise PermissionError('File is read-only')
                if not atomic_write(self._path, content, 'utf-8-sig' if self._bom else 'utf-8'): raise OSError('Save failed')
                self._digest = hashlib.sha256(self._path.read_bytes()).digest()
                self._content = content
                self._dirty = False
                d = self._bridge._serialize_document(Document(self._path, content))
                return {'success': True, 'modified_at': d['modified_at'], 'word_count': d['word_count']}
        except Exception as exc: return {'success': False, 'error': str(exc)}
    def resolve_link(self, source, target):
        try:
            self._check(source)
            if target.startswith('#'): return {'kind':'file','path':str(self._path),'anchor':target[1:]}
            if target.lower().startswith(('http://','https://')): return self._bridge.resolve_link(source,target)
            from urllib.parse import unquote
            relative = unquote(target.partition('#')[0])
            if Path(relative).is_absolute() or Path(relative).drive or relative.startswith(('/', '\\')):
                raise PermissionError('Only relative image paths are allowed')
            dest = self._bridge._link_path(source,target.partition('#')[0])
            if dest.suffix.lower() not in ('.png','.jpg','.jpeg','.gif','.webp','.bmp','.ico','.svg','.avif'): raise PermissionError('Standalone mode only opens the selected Markdown file')
            return self._bridge.resolve_link(source,target)
        except Exception as exc: return {'kind':'error','error':str(exc)}
    def save_media(self, source, data):
        try:
            self._check(source)
            return self._bridge.save_media(source,data)
        except Exception as exc: return {'success':False,'error':str(exc)}
    def set_dirty(self, dirty): self._dirty = dirty is True
    def copy_text_to_clipboard(self, text): return self._bridge.copy_text_to_clipboard(text)
    def minimize_window(self): return self._bridge.minimize_window()
    def toggle_maximize_window(self): return self._bridge.toggle_maximize_window()
    def start_drag(self): return self._bridge.start_drag()
    def close_window(self): return self._bridge.close_window()
