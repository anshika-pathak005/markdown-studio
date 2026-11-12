"""Settings service providing high-level preference access and mutation."""

from typing import Any, Dict
from app.core.config import AppConfig
from app.utils.logger import get_logger

logger = get_logger(__name__)


class SettingsService:
    """Service facade for managing application preferences and editor settings."""

    def __init__(self, config: AppConfig):
        self.config = config

    # --- Editor Settings ---

    def get_font_family(self) -> str:
        return self.config.get_editor_settings().get("font_family", "Consolas")

    def set_font_family(self, family: str):
        settings = self.config.get_editor_settings()
        settings["font_family"] = family
        self.config.set_editor_settings(settings)
        self.config.save()

    def get_font_size(self) -> int:
        return int(self.config.get_editor_settings().get("font_size", 14))

    def set_font_size(self, size: int):
        settings = self.config.get_editor_settings()
        settings["font_size"] = int(size)
        self.config.set_editor_settings(settings)
        self.config.save()

    def get_tab_size(self) -> int:
        return int(self.config.get_editor_settings().get("tab_size", 4))

    def set_tab_size(self, size: int):
        settings = self.config.get_editor_settings()
        settings["tab_size"] = int(size)
        self.config.set_editor_settings(settings)
        self.config.save()

    def get_word_wrap(self) -> bool:
        return bool(self.config.get_editor_settings().get("word_wrap", True))

    def set_word_wrap(self, wrap: bool):
        settings = self.config.get_editor_settings()
        settings["word_wrap"] = wrap
        self.config.set_editor_settings(settings)
        self.config.save()

    def get_line_numbers(self) -> bool:
        return bool(self.config.get_editor_settings().get("line_numbers", True))

    def set_line_numbers(self, show: bool):
        settings = self.config.get_editor_settings()
        settings["line_numbers"] = show
        self.config.set_editor_settings(settings)
        self.config.save()

    def get_autosave_interval(self) -> int:
        return int(self.config.get_editor_settings().get("autosave_interval", 0))

    def set_autosave_interval(self, seconds: int):
        settings = self.config.get_editor_settings()
        settings["autosave_interval"] = int(seconds)
        self.config.set_editor_settings(settings)
        self.config.save()

    # --- General Settings ---

    def get_restore_last_session(self) -> bool:
        return bool(self.config.get_general_settings().get("restore_last_session", True))

    def set_restore_last_session(self, val: bool):
        settings = self.config.get_general_settings()
        settings["restore_last_session"] = val
        self.config.set_general_settings(settings)
        self.config.save()

    def get_confirm_before_delete(self) -> bool:
        return bool(self.config.get_general_settings().get("confirm_before_delete", True))

    def set_confirm_before_delete(self, val: bool):
        settings = self.config.get_general_settings()
        settings["confirm_before_delete"] = val
        self.config.set_general_settings(settings)
        self.config.save()

    def get_unsaved_warnings(self) -> bool:
        return bool(self.config.get_general_settings().get("unsaved_warnings", True))

    def set_unsaved_warnings(self, val: bool):
        settings = self.config.get_general_settings()
        settings["unsaved_warnings"] = val
        self.config.set_general_settings(settings)
        self.config.save()

    def get_default_sort(self) -> str:
        return str(self.config.get("default_sort", "recently_modified"))

    def set_default_sort(self, sort_key: str):
        self.config.set("default_sort", sort_key)
        self.config.save()

    def get_default_open_mode(self) -> str:
        return str(self.config.get("default_open_mode", "preview"))

    def set_default_open_mode(self, mode: str):
        self.config.set("default_open_mode", mode)
        self.config.save()
