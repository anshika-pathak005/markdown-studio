"""Markdown Studio - Your Markdown Workspace.

Entry point for launching the desktop application.
"""

import sys
from app.core.application import MarkdownStudioApp
from app.utils.logger import get_logger

logger = get_logger("markdown_studio.main")


def main() -> int:
    logger.info("Starting Markdown Studio...")
    app = MarkdownStudioApp(sys.argv)
    if not app.initialize():
        logger.critical("Application initialization failed.")
        return 1
    return app.run()


if __name__ == "__main__":
    sys.exit(main())
