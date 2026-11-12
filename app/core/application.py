"""Application bootstrap and lifecycle management for Markdown Studio."""

import sys
from pathlib import Path
from PySide6.QtWidgets import QApplication
from app.core.config import config
from app.core.constants import APP_NAME, APP_ORGANIZATION
from app.services.export_service import ExportService
from app.services.file_service import FileService
from app.services.folder_service import FolderService
from app.services.markdown_service import MarkdownService
from app.services.search_service import SearchService
from app.services.settings_service import SettingsService
from app.services.workspace_service import WorkspaceService
from app.ui.main_window import MainWindow
from app.ui.styles.theme import apply_theme
from app.utils.logger import get_logger

logger = get_logger(__name__)


class MarkdownStudioApp:
    """Main application lifecycle controller."""

    def __init__(self, argv=None):
        self.argv = argv or sys.argv
        self.qapp: QApplication = None
        self.main_window: MainWindow = None

        # Configuration and services
        self.config = config
        self.workspace_service = WorkspaceService(self.config)
        self.file_service = FileService(self.config)
        self.folder_service = FolderService()
        self.markdown_service = MarkdownService()
        self.search_service = SearchService()
        self.export_service = ExportService(self.markdown_service)
        self.settings_service = SettingsService(self.config)

    def initialize(self) -> bool:
        """Create QApplication, apply theme, construct main window, and restore state."""
        try:
            self.qapp = QApplication.instance()
            if self.qapp is None:
                self.qapp = QApplication(self.argv)
            self.qapp.setApplicationName(APP_NAME)
            self.qapp.setOrganizationName(APP_ORGANIZATION)

            # Apply dark palette and stylesheet
            apply_theme(self.qapp)

            # Construct Main Window
            self.main_window = MainWindow(
                config=self.config,
                workspace_service=self.workspace_service,
                file_service=self.file_service,
                folder_service=self.folder_service,
                markdown_service=self.markdown_service,
                search_service=self.search_service,
                export_service=self.export_service,
                settings_service=self.settings_service,
            )

            # Restore last workspace if option is enabled
            restored = False
            if self.settings_service.get_restore_last_session():
                last_ws = self.config.get_last_workspace()
                if last_ws and Path(last_ws).exists():
                    success, _ = self.workspace_service.open_workspace(Path(last_ws))
                    if success and self.workspace_service.current_workspace:
                        self.main_window.show_home_page(self.workspace_service.current_workspace)
                        restored = True

            if not restored:
                self.main_window.show_welcome_page()

            return True

        except Exception as e:
            logger.critical(f"Failed to initialize application: {e}", exc_info=True)
            return False

    def run(self) -> int:
        """Start the Qt event loop."""
        if not self.main_window:
            if not self.initialize():
                return 1

        self.main_window.show()
        return self.qapp.exec()
