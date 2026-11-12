"""Document export service (Markdown, HTML, PDF, Clipboard)."""

import shutil
from pathlib import Path
from typing import Optional, Tuple

try:
    from PySide6.QtGui import QTextDocument, QGuiApplication
    from PySide6.QtPrintSupport import QPrinter
    HAS_PYSIDE = True
except (ImportError, ModuleNotFoundError):
    QTextDocument = None  # type: ignore
    QGuiApplication = None  # type: ignore
    QPrinter = None  # type: ignore
    HAS_PYSIDE = False

from app.models.document import Document
from app.services.markdown_service import MarkdownService
from app.utils.logger import get_logger

logger = get_logger(__name__)


class ExportService:
    """Handles exporting documents to HTML, PDF, Markdown copies, and clipboard."""

    def __init__(self, markdown_service: MarkdownService):
        self.md_service = markdown_service

    def export_to_html(self, document: Document, output_path: Path) -> Tuple[bool, str]:
        """Export document as standalone HTML file."""
        try:
            html = self.md_service.render_to_html(document.content, base_path=document.path.parent)
            output_path.write_text(html, encoding="utf-8")
            return True, f"Successfully exported HTML to {output_path.name}"
        except Exception as e:
            logger.error(f"Failed to export HTML: {e}")
            return False, str(e)

    def export_to_pdf(self, document: Document, output_path: Path) -> Tuple[bool, str]:
        """Export document to PDF using PySide6 QtPrintSupport."""
        if not HAS_PYSIDE or QTextDocument is None or QPrinter is None:
            return False, "PDF export is unavailable because PySide6 is not installed."
        try:
            html = self.md_service.render_to_html(document.content, base_path=document.path.parent)
            
            doc = QTextDocument()
            doc.setHtml(html)

            printer = QPrinter(QPrinter.PrinterMode.HighResolution)
            printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
            printer.setOutputFileName(str(output_path))
            doc.print_(printer)

            return True, f"Successfully exported PDF to {output_path.name}"
        except Exception as e:
            logger.error(f"Failed to export PDF: {e}")
            return False, str(e)

    def export_markdown(self, document: Document, output_path: Path) -> Tuple[bool, str]:
        """Export a copy of the markdown document."""
        try:
            output_path.write_text(document.content, encoding="utf-8")
            return True, f"Successfully exported Markdown to {output_path.name}"
        except Exception as e:
            logger.error(f"Failed to export markdown: {e}")
            return False, str(e)

    def copy_to_clipboard(self, text: str):
        """Copy raw text to system clipboard."""
        clipboard = QGuiApplication.clipboard()
        if clipboard:
            clipboard.setText(text)
