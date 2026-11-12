"""Markdown preview component with QWebEngineView rendering and QTextBrowser fallback."""

from pathlib import Path
from typing import Optional
from PySide6.QtCore import QUrl, Signal
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QVBoxLayout,
    QWidget,
)
from app.core.constants import COLOR_BG_MAIN
from app.utils.logger import get_logger

logger = get_logger(__name__)

try:
    from PySide6.QtWebEngineWidgets import QWebEngineView
    from PySide6.QtWebEngineCore import QWebEnginePage
    WEBENGINE_AVAILABLE = True
except ImportError:
    WEBENGINE_AVAILABLE = False
    from PySide6.QtWidgets import QTextBrowser


if WEBENGINE_AVAILABLE:
    class ExternalWebEnginePage(QWebEnginePage):
        """WebEnginePage that intercepts external link clicks and opens them in system browser."""

        def acceptNavigationRequest(self, url: QUrl, nav_type, is_main_frame: bool) -> bool:
            if nav_type == QWebEnginePage.NavigationType.NavigationTypeLinkClicked:
                QDesktopServices.openUrl(url)
                return False
            return super().acceptNavigationRequest(url, nav_type, is_main_frame)


class MarkdownPreview(QWidget):
    """Rendered HTML preview widget for Markdown documents."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(0, 0, 0, 0)
        self._layout.setSpacing(0)

        if WEBENGINE_AVAILABLE:
            self._web_view = QWebEngineView()
            self._page = ExternalWebEnginePage(self._web_view)
            self._web_view.setPage(self._page)
            # Set background color to match dark theme before content loads
            self._web_view.setStyleSheet(f"background-color: {COLOR_BG_MAIN};")
            self._layout.addWidget(self._web_view)
            self._fallback = None
        else:
            self._fallback = QTextBrowser()
            self._fallback.setOpenExternalLinks(True)
            self._fallback.setStyleSheet(f"background-color: {COLOR_BG_MAIN}; border: none;")
            self._layout.addWidget(self._fallback)
            self._web_view = None

    def set_html(self, html: str, base_url: Optional[QUrl] = None):
        """Load rendered HTML into preview."""
        if WEBENGINE_AVAILABLE and self._web_view:
            if base_url:
                self._web_view.setHtml(html, base_url)
            else:
                self._web_view.setHtml(html)
        elif self._fallback:
            self._fallback.setHtml(html)

    def clear(self):
        """Clear the preview."""
        self.set_html("")
