"""
Markdown Studio - Standalone Desktop Application Entry Point
Using PyWebView with Edge Chromium (WebView2) and modern React frontend.
"""

import sys
import os
import time
import ctypes
from pathlib import Path
# Only an explicitly marked Explorer launch may hide its own console.
if sys.platform == 'win32' and len(sys.argv) == 3 and sys.argv[1] == '--explorer-launch':
    sys.argv.pop(1)
    try:
        from app.services.windows_integration import hide_console_enabled
        if hide_console_enabled():
            kernel = ctypes.windll.kernel32
            kernel.GetConsoleWindow.restype = ctypes.c_void_p
            hwnd = kernel.GetConsoleWindow()
            processes = (ctypes.c_ulong * 16)()
            count = kernel.GetConsoleProcessList(processes, len(processes))
            # Never hide a shared terminal (e.g. PowerShell or VS Code).
            if hwnd and count == 1 and processes[0] == os.getpid():
                ctypes.windll.user32.ShowWindow(ctypes.c_void_p(hwnd), 0)
    except Exception:
        pass

import webview
from app.core.bridge import ApiBridge


def snap_to_maximized(window):
    """Ensure the frameless window covers the full desktop work area with 0 offset."""
    try:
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

        # Native HWND
        hwnd = 0
        for _ in range(12):
            if hasattr(window, "native") and window.native:
                try:
                    hwnd = int(window.native.Handle.ToInt64())
                    if hwnd:
                        break
                except Exception:
                    pass
            time.sleep(0.05)

        if not hwnd:
            hwnd = ctypes.windll.user32.GetForegroundWindow()

        if hwnd:
            # SWP_NOZORDER (0x0004) | SWP_SHOWWINDOW (0x0040) | SWP_FRAMECHANGED (0x0020)
            ctypes.windll.user32.SetWindowPos(
                hwnd, 0, rect.left, rect.top, work_w, work_h, 0x0004 | 0x0040 | 0x0020
            )
    except Exception:
        try:
            window.maximize()
        except Exception:
            pass


def main():
    # Resolve the frontend dist directory
    dist_dir = Path(__file__).parent / "dist_frontend"
    index_html = dist_dir / "index.html"

    if not index_html.exists():
        print(f"Error: Frontend build not found at {index_html}")
        print("Please build the frontend first: cd frontend && npm run build")
        sys.exit(1)

    # Initialize backend API bridge
    if len(sys.argv) > 1:
        try:
            if len(sys.argv) != 2:
                raise ValueError("Select one Markdown file")
            from app.core.standalone import StandaloneBridge
            from app.core.standalone import validate_file
            from app.core.standalone_instance import StandaloneInstance
            path = validate_file(sys.argv[1])
            instance = StandaloneInstance() if sys.platform == 'win32' else None
            if instance and not instance.primary:
                instance.forward(path)
                return
            api = StandaloneBridge(path)
            api._instance = instance
        except Exception as exc:
            ctypes.windll.user32.MessageBoxW(None, str(exc), "Markdown Studio", 0x10)
            return
    else:
        api = ApiBridge()

    # Query monitor work area coordinates so it defaults to top-left (0, 0)
    init_x = 0
    init_y = 0
    try:
        class RECT(ctypes.Structure):
            _fields_ = [
                ('left', ctypes.c_long),
                ('top', ctypes.c_long),
                ('right', ctypes.c_long),
                ('bottom', ctypes.c_long),
            ]
        rect = RECT()
        ctypes.windll.user32.SystemParametersInfoW(0x0030, 0, ctypes.byref(rect), 0)
        init_x = rect.left
        init_y = rect.top
    except Exception:
        pass

    # Create native desktop window
    window = webview.create_window(
        title="Markdown Studio",
        url=str(index_html.resolve().as_uri()),
        js_api=api,
        x=init_x,
        y=init_y,
        width=1200,
        height=800,
        min_size=(900, 600),
        background_color="#080808",
        frameless=True,
        easy_drag=False,
        text_select=True,
    )

    # Connect window handle to bridge for dialogs
    if len(sys.argv) > 1:
        api._bridge.set_window(window)
        def confirm_close():
            if api._dirty:
                return ctypes.windll.user32.MessageBoxW(None, "Discard unsaved changes?", "Markdown Studio", 0x34) == 6
            return True
        window.events.closing += confirm_close
    else:
        api.set_window(window)

    # Snap to full maximized bounds on shown
    window.events.shown += lambda: snap_to_maximized(window)

    # Launch PyWebView desktop application and snap to maximized work area
    webview.start(func=lambda: snap_to_maximized(window), debug=False)


if __name__ == "__main__":
    main()
