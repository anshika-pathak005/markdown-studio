"""
Markdown Studio - Standalone Desktop Application Entry Point
Using PyWebView with Edge Chromium (WebView2) and modern React frontend.
"""

import sys
import os
import webview
from pathlib import Path
from app.core.bridge import ApiBridge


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

    # Create native desktop window
    window = webview.create_window(
        title="Markdown Studio",
        url=str(index_html.resolve().as_uri()),
        js_api=api,
        width=1200,
        height=800,
        min_size=(900, 600),
        background_color="#0D1117",
        maximized=True,
        frameless=True,
        easy_drag=False,
    )

    # Connect window handle to bridge for dialogs
    api.set_window(window)

    # Launch PyWebView desktop application
    webview.start(debug=False)


if __name__ == "__main__":
    main()
