"""Markdown parsing and HTML rendering service with GitHub Dark theme styling."""

import re
from pathlib import Path
from typing import Optional
import markdown
from pygments.formatters import HtmlFormatter
from app.core.constants import (
    COLOR_BG_MAIN,
    COLOR_BG_CARD,
    COLOR_BG_SECONDARY,
    COLOR_BORDER,
    COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY,
    COLOR_TEXT_MUTED,
    COLOR_ACCENT_BLUE,
    COLOR_ACCENT_GREEN,
)
from app.utils.logger import get_logger

logger = get_logger(__name__)


class MarkdownService:
    """Handles Markdown parsing, table of contents extraction, and HTML preview generation."""

    def __init__(self):
        self._formatter = HtmlFormatter(style="monokai", nowrap=False)

    def _get_markdown_instance(self) -> markdown.Markdown:
        """Create a fresh markdown instance to avoid state retention across renders."""
        extensions = [
            "markdown.extensions.tables",
            "markdown.extensions.fenced_code",
            "markdown.extensions.codehilite",
            "markdown.extensions.nl2br",
            "markdown.extensions.sane_lists",
            "markdown.extensions.toc",
            "markdown.extensions.def_list",
            "markdown.extensions.attr_list",
            "markdown.extensions.footnotes",
        ]
        extension_configs = {
            "markdown.extensions.codehilite": {
                "guess_lang": False,
                "css_class": "highlight",
                "use_pygments": True,
            }
        }
        return markdown.Markdown(extensions=extensions, extension_configs=extension_configs)

    def extract_title(self, markdown_text: str, default: str = "Untitled") -> str:
        """Extract first # heading or return default."""
        if not markdown_text:
            return default
        for line in markdown_text.splitlines():
            line_strip = line.strip()
            if line_strip.startswith("# "):
                title = line_strip[2:].strip()
                if title:
                    return title
        return default

    def count_words(self, markdown_text: str) -> int:
        """Count words stripping common markdown syntax."""
        if not markdown_text:
            return 0
        clean_text = re.sub(r"[#*`_~\[\]\(\)>+\-]", " ", markdown_text)
        words = clean_text.split()
        return len(words)

    def count_characters(self, markdown_text: str) -> int:
        """Count total characters."""
        return len(markdown_text) if markdown_text else 0

    def count_lines(self, markdown_text: str) -> int:
        """Count total lines."""
        return len(markdown_text.splitlines()) if markdown_text else 0

    def estimate_reading_time(self, markdown_text: str) -> str:
        """Estimate reading time (200 words/min)."""
        words = self.count_words(markdown_text)
        mins = max(1, round(words / 200))
        return f"{mins} min read" if mins > 1 else "1 min read"

    def _process_task_lists(self, html: str) -> str:
        """Convert task lists [ ] and [x] into styled checkboxes."""
        unchecked = (
            '<span class="task-list-item-checkbox unchecked">'
            '<input type="checkbox" disabled style="margin-right: 8px; accent-color: #238636; vertical-align: middle;">'
            '</span>'
        )
        checked = (
            '<span class="task-list-item-checkbox checked">'
            '<input type="checkbox" checked disabled style="margin-right: 8px; accent-color: #238636; vertical-align: middle;">'
            '</span>'
        )
        
        # Replace [ ] and [x] in list items
        html = re.sub(r'<li>\s*\[ \]\s*', f'<li class="task-list-item">{unchecked}', html)
        html = re.sub(r'<li>\s*\[[xX]\]\s*', f'<li class="task-list-item">{checked}', html)
        return html

    def get_github_dark_css(self) -> str:
        """Return GitHub Dark theme CSS stylesheet."""
        pygments_css = self._formatter.get_style_defs(".highlight")

        css = f"""
        * {{
            box-sizing: border-box;
        }}
        html, body {{
            background-color: {COLOR_BG_MAIN};
            color: {COLOR_TEXT_PRIMARY};
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", Helvetica, Arial, sans-serif;
            font-size: 15px;
            line-height: 1.6;
            margin: 0;
            padding: 0;
            word-wrap: break-word;
        }}
        .markdown-body {{
            max-width: 900px;
            margin: 0 auto;
            padding: 32px 40px;
        }}
        h1, h2, h3, h4, h5, h6 {{
            margin-top: 24px;
            margin-bottom: 16px;
            font-weight: 600;
            line-height: 1.25;
            color: {COLOR_TEXT_PRIMARY};
        }}
        h1 {{
            font-size: 2em;
            padding-bottom: 0.3em;
            border-bottom: 1px solid {COLOR_BORDER};
        }}
        h2 {{
            font-size: 1.5em;
            padding-bottom: 0.3em;
            border-bottom: 1px solid {COLOR_BORDER};
        }}
        h3 {{ font-size: 1.25em; }}
        h4 {{ font-size: 1em; }}
        h5 {{ font-size: 0.875em; }}
        h6 {{ font-size: 0.85em; color: {COLOR_TEXT_MUTED}; }}

        p, blockquote, ul, ol, dl, table, pre, details {{
            margin-top: 0;
            margin-bottom: 16px;
        }}

        hr {{
            height: 0.25em;
            padding: 0;
            margin: 24px 0;
            background-color: {COLOR_BORDER};
            border: 0;
        }}

        blockquote {{
            padding: 0 1em;
            color: {COLOR_TEXT_SECONDARY};
            border-left: 0.25em solid {COLOR_BORDER};
            margin-left: 0;
            margin-right: 0;
        }}

        ul, ol {{
            padding-left: 2em;
        }}
        li {{
            margin-top: 0.25em;
        }}
        li.task-list-item {{
            list-style-type: none;
            margin-left: -1.5em;
        }}

        a {{
            color: {COLOR_ACCENT_BLUE};
            text-decoration: none;
        }}
        a:hover {{
            text-decoration: underline;
        }}

        strong {{
            font-weight: 600;
            color: {COLOR_TEXT_PRIMARY};
        }}
        em {{
            font-style: italic;
        }}

        code {{
            padding: 0.2em 0.4em;
            margin: 0;
            font-size: 85%;
            white-space: break-spaces;
            background-color: {COLOR_BG_CARD};
            border: 1px solid {COLOR_BORDER};
            border-radius: 6px;
            font-family: ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, "Liberation Mono", monospace;
            color: #79C0FF;
        }}

        pre {{
            padding: 16px;
            overflow: auto;
            font-size: 85%;
            line-height: 1.45;
            background-color: {COLOR_BG_CARD};
            border: 1px solid {COLOR_BORDER};
            border-radius: 6px;
            font-family: ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, "Liberation Mono", monospace;
        }}
        pre code {{
            display: inline;
            max-width: auto;
            padding: 0;
            margin: 0;
            overflow: visible;
            line-height: inherit;
            word-wrap: normal;
            background-color: transparent;
            border: 0;
            color: {COLOR_TEXT_PRIMARY};
        }}

        table {{
            border-spacing: 0;
            border-collapse: collapse;
            display: block;
            width: max-content;
            max-width: 100%;
            overflow: auto;
            margin-top: 0;
            margin-bottom: 16px;
        }}
        table th, table td {{
            padding: 6px 13px;
            border: 1px solid {COLOR_BORDER};
        }}
        table th {{
            font-weight: 600;
            background-color: {COLOR_BG_CARD};
            color: {COLOR_TEXT_PRIMARY};
        }}
        table tr {{
            background-color: {COLOR_BG_MAIN};
            border-top: 1px solid {COLOR_BORDER};
        }}
        table tr:nth-child(2n) {{
            background-color: {COLOR_BG_CARD};
        }}

        img {{
            max-width: 100%;
            box-sizing: content-box;
            background-color: transparent;
            border-radius: 6px;
            border: 1px solid {COLOR_BORDER};
        }}

        /* Pygments Syntax Highlighting */
        {pygments_css}
        .highlight {{
            background: {COLOR_BG_CARD} !important;
            border: 1px solid {COLOR_BORDER};
            border-radius: 6px;
            padding: 16px;
            overflow: auto;
            margin-bottom: 16px;
        }}
        .highlight pre {{
            background: transparent !important;
            border: 0 !important;
            padding: 0 !important;
            margin: 0 !important;
        }}
        """
        return css

    def render_to_html(self, markdown_text: str, base_path: Optional[Path] = None) -> str:
        """Render markdown to a full standalone HTML string."""
        try:
            md = self._get_markdown_instance()
            body_html = md.convert(markdown_text or "")
            body_html = self._process_task_lists(body_html)
        except Exception as e:
            logger.error(f"Error rendering markdown: {e}")
            body_html = f"<p style='color: #da3633;'>Error rendering markdown: {e}</p><pre>{markdown_text}</pre>"

        base_tag = ""
        if base_path and base_path.exists():
            base_url = base_path.resolve().as_uri()
            if not base_url.endswith("/"):
                base_url += "/"
            base_tag = f'<base href="{base_url}">'

        css = self.get_github_dark_css()

        full_html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    {base_tag}
    <style>
    {css}
    </style>
</head>
<body>
    <div class="markdown-body">
        {body_html}
    </div>
</body>
</html>
"""
        return full_html
