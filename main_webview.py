"""
Markdown Studio - Standalone Desktop Application Entry Point
Using PyWebView with Edge Chromium (WebView2) and modern React frontend.
"""

import sys
import os
import time
import ctypes
from pathlib import Path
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
    api.set_window(window)

    # Snap to full maximized bounds on shown
    window.events.shown += lambda: snap_to_maximized(window)

    # Launch PyWebView desktop application and snap to maximized work area
    webview.start(func=lambda: snap_to_maximized(window), debug=False)


if __name__ == "__main__":
    main()
