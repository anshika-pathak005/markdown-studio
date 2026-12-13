"""Opt-in, per-user Explorer verb. No shell or elevation."""
import sys
from pathlib import Path

EXTENSIONS = ('.md', '.markdown')
LABEL = 'Open with Markdown Studio'

def hide_console_enabled():
    import winreg as r
    try:
        with r.OpenKey(r.HKEY_CURRENT_USER, r'Software\MarkdownStudio') as k:
            return bool(r.QueryValueEx(k, 'HideExplorerConsole')[0])
    except OSError:
        return True

def command():
    exe = Path(sys.executable).resolve(strict=True)
    if getattr(sys, 'frozen', False):
        return f'"{exe}" --explorer-launch "%1"'
    # Use the GUI interpreter from the same environment, never a PATH lookup.
    exe = Path(sys.executable).absolute().with_name('pythonw.exe')
    if not exe.is_file():
        raise ValueError('pythonw.exe missing from the active Python environment')
    script = Path(__file__).resolve().parents[2] / 'main_webview.py'
    if not script.is_file():
        raise ValueError('Launcher missing')
    return f'"{exe}" "{script}" --explorer-launch "%1"'

def integration(action='status'):
    if sys.platform != 'win32':
        return {'success': False, 'error': 'Windows only', 'registered': False}
    import winreg as r
    import ctypes
    paths = [rf'Software\Classes\SystemFileAssociations\{ext}\shell\MarkdownStudio' for ext in EXTENSIONS]
    def read(path, name=''):
        try:
            with r.OpenKey(r.HKEY_CURRENT_USER, path) as k:
                return r.QueryValueEx(k, name)[0]
        except FileNotFoundError:
            return None
    def exists(path):
        try:
            with r.OpenKey(r.HKEY_CURRENT_USER, path): return True
        except FileNotFoundError: return False
    try:
        cmd = command()
        if action in ('hide_console_on', 'hide_console_off'):
            with r.CreateKey(r.HKEY_CURRENT_USER, r'Software\MarkdownStudio') as k:
                r.SetValueEx(k, 'HideExplorerConsole', 0, r.REG_DWORD, int(action == 'hide_console_on'))
            action = 'status'
        if action not in ('status', 'register', 'remove'):
            raise ValueError('Invalid action')
        if action != 'status':
            for path in paths:
                if exists(path) and read(path, 'MarkdownStudioOwner') != 'MarkdownStudio.V4.2':
                    raise PermissionError('Existing unowned registry entry; no changes made')
            for path in paths:
                if action == 'register':
                    with r.CreateKey(r.HKEY_CURRENT_USER, path) as k:
                        r.SetValueEx(k, 'MarkdownStudioOwner', 0, r.REG_SZ, 'MarkdownStudio.V4.2')
                        r.SetValueEx(k, '', 0, r.REG_SZ, LABEL)
                        r.SetValueEx(k, 'MUIVerb', 0, r.REG_SZ, LABEL)
                        r.SetValueEx(k, 'Icon', 0, r.REG_SZ, str(Path(sys.executable)))
                    with r.CreateKey(r.HKEY_CURRENT_USER, path + r'\command') as k:
                        r.SetValueEx(k, '', 0, r.REG_SZ, cmd)
                elif exists(path):
                    if exists(path + r'\command'): r.DeleteKey(r.HKEY_CURRENT_USER, path + r'\command')
                    r.DeleteKey(r.HKEY_CURRENT_USER, path)
            ctypes.windll.shell32.SHChangeNotify(0x08000000, 0, None, None)
        return {'success': True, 'hideConsole': hide_console_enabled(), 'registered': all(read(p, 'MarkdownStudioOwner') == 'MarkdownStudio.V4.2' and read(p+r'\command') == cmd and read(p) == LABEL for p in paths), 'present': any(exists(p) for p in paths)}
    except Exception as exc:
        return {'success': False, 'error': str(exc), 'registered': False}
