"""Settings page matching GitHub Dark theme."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QCursor
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFrame,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)
from app.core.constants import (
    COLOR_BG_CARD,
    COLOR_BG_MAIN,
    COLOR_BG_SECONDARY,
    COLOR_BORDER,
    COLOR_TEXT_MUTED,
    COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY,
    COLOR_ACCENT_GREEN,
    COLOR_ACCENT_BLUE,
    SORT_OPTIONS,
)
from app.services.settings_service import SettingsService


class SettingsPage(QWidget):
    """Application preferences and settings management page."""

    back_requested = Signal()
    settings_saved = Signal()

    def __init__(self, settings_service: SettingsService, parent=None):
        super().__init__(parent)
        self.settings_service = settings_service

        self.setStyleSheet(f"background-color: {COLOR_BG_MAIN};")
        self._build_ui()
        self.load_settings()

    def _build_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(40, 24, 40, 24)
        main_layout.setSpacing(20)

        # Header with Back button and Title
        header_layout = QHBoxLayout()
        header_layout.setSpacing(12)

        back_btn = QPushButton("← Back")
        back_btn.setFixedSize(70, 32)
        back_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        back_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {COLOR_TEXT_SECONDARY};
                border: 1px solid {COLOR_BORDER};
                border-radius: 6px;
                font-size: 13px;
            }}
            QPushButton:hover {{
                background-color: {COLOR_BG_CARD};
                color: {COLOR_TEXT_PRIMARY};
            }}
        """)
        back_btn.clicked.connect(self.back_requested.emit)
        header_layout.addWidget(back_btn)

        title_lbl = QLabel("Settings")
        title_lbl.setStyleSheet(f"color: {COLOR_TEXT_PRIMARY}; font-size: 24px; font-weight: bold;")
        header_layout.addWidget(title_lbl)

        header_layout.addStretch()

        save_btn = QPushButton("Save Settings")
        save_btn.setFixedSize(110, 32)
        save_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        save_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {COLOR_ACCENT_GREEN};
                color: #FFFFFF;
                border: 1px solid rgba(240, 246, 252, 0.1);
                border-radius: 6px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background-color: #2EA043;
            }}
        """)
        save_btn.clicked.connect(self.save_settings)
        header_layout.addWidget(save_btn)

        main_layout.addLayout(header_layout)

        # Scroll area for settings sections
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet(f"background-color: {COLOR_BG_MAIN}; border: none;")

        container = QWidget()
        c_layout = QVBoxLayout(container)
        c_layout.setContentsMargins(0, 0, 0, 0)
        c_layout.setSpacing(20)

        # 1. Appearance Section
        c_layout.addWidget(self._build_appearance_section())

        # 2. Editor Section
        c_layout.addWidget(self._build_editor_section())

        # 3. Workspace Section
        c_layout.addWidget(self._build_workspace_section())

        # 4. General Section
        c_layout.addWidget(self._build_general_section())

        c_layout.addStretch()

        scroll.setWidget(container)
        main_layout.addWidget(scroll, stretch=1)

    def _create_group_box(self, title: str) -> QGroupBox:
        gb = QGroupBox(title)
        gb.setStyleSheet(f"""
            QGroupBox {{
                background-color: {COLOR_BG_CARD};
                border: 1px solid {COLOR_BORDER};
                border-radius: 8px;
                margin-top: 14px;
                padding-top: 20px;
                font-size: 14px;
                font-weight: bold;
                color: {COLOR_TEXT_PRIMARY};
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                left: 14px;
                padding: 0 4px;
            }}
        """)
        return gb

    def _build_appearance_section(self) -> QGroupBox:
        gb = self._create_group_box("Appearance")
        layout = QVBoxLayout(gb)
        layout.setContentsMargins(20, 14, 20, 20)
        layout.setSpacing(14)

        # Theme indicator (GitHub Dark)
        t_row = QHBoxLayout()
        t_lbl = QLabel("Color Theme")
        t_lbl.setStyleSheet(f"color: {COLOR_TEXT_PRIMARY}; font-size: 13px;")
        t_row.addWidget(t_lbl)
        t_row.addStretch()
        t_val = QLabel("GitHub Dark (Default)")
        t_val.setStyleSheet(f"color: {COLOR_TEXT_MUTED}; font-size: 13px;")
        t_row.addWidget(t_val)
        layout.addLayout(t_row)

        # Editor Font Family
        f_row = QHBoxLayout()
        f_lbl = QLabel("Editor Font Family")
        f_lbl.setStyleSheet(f"color: {COLOR_TEXT_PRIMARY}; font-size: 13px;")
        f_row.addWidget(f_lbl)
        f_row.addStretch()
        self.font_combo = QComboBox()
        self.font_combo.setFixedWidth(200)
        self.font_combo.addItems(["Consolas", "Cascadia Code", "Courier New", "Lucida Console"])
        self._style_input(self.font_combo)
        f_row.addWidget(self.font_combo)
        layout.addLayout(f_row)

        # Editor Font Size
        s_row = QHBoxLayout()
        s_lbl = QLabel("Editor Font Size")
        s_lbl.setStyleSheet(f"color: {COLOR_TEXT_PRIMARY}; font-size: 13px;")
        s_row.addWidget(s_lbl)
        s_row.addStretch()
        self.font_size_spin = QSpinBox()
        self.font_size_spin.setRange(10, 28)
        self.font_size_spin.setFixedWidth(80)
        self._style_input(self.font_size_spin)
        s_row.addWidget(self.font_size_spin)
        layout.addLayout(s_row)

        return gb

    def _build_editor_section(self) -> QGroupBox:
        gb = self._create_group_box("Editor")
        layout = QVBoxLayout(gb)
        layout.setContentsMargins(20, 14, 20, 20)
        layout.setSpacing(14)

        # Tab Size
        tab_row = QHBoxLayout()
        tab_lbl = QLabel("Tab Indentation Size")
        tab_lbl.setStyleSheet(f"color: {COLOR_TEXT_PRIMARY}; font-size: 13px;")
        tab_row.addWidget(tab_lbl)
        tab_row.addStretch()
        self.tab_spin = QSpinBox()
        self.tab_spin.setRange(2, 8)
        self.tab_spin.setFixedWidth(80)
        self._style_input(self.tab_spin)
        tab_row.addWidget(self.tab_spin)
        layout.addLayout(tab_row)

        # Word Wrap
        self.word_wrap_cb = QCheckBox("Enable Word Wrap in Editor")
        self._style_checkbox(self.word_wrap_cb)
        layout.addWidget(self.word_wrap_cb)

        # Line Numbers
        self.line_numbers_cb = QCheckBox("Show Line Numbers in Editor")
        self._style_checkbox(self.line_numbers_cb)
        layout.addWidget(self.line_numbers_cb)

        # Default Open Mode
        mode_row = QHBoxLayout()
        mode_lbl = QLabel("Default Document Mode")
        mode_lbl.setStyleSheet(f"color: {COLOR_TEXT_PRIMARY}; font-size: 13px;")
        mode_row.addWidget(mode_lbl)
        mode_row.addStretch()
        self.open_mode_combo = QComboBox()
        self.open_mode_combo.setFixedWidth(180)
        self.open_mode_combo.addItem("Preview Mode", userData="preview")
        self.open_mode_combo.addItem("Edit Mode", userData="edit")
        self._style_input(self.open_mode_combo)
        mode_row.addWidget(self.open_mode_combo)
        layout.addLayout(mode_row)

        return gb

    def _build_workspace_section(self) -> QGroupBox:
        gb = self._create_group_box("Workspace")
        layout = QVBoxLayout(gb)
        layout.setContentsMargins(20, 14, 20, 20)
        layout.setSpacing(14)

        # Default sorting
        sort_row = QHBoxLayout()
        sort_lbl = QLabel("Default File Sorting")
        sort_lbl.setStyleSheet(f"color: {COLOR_TEXT_PRIMARY}; font-size: 13px;")
        sort_row.addWidget(sort_lbl)
        sort_row.addStretch()
        self.sort_combo = QComboBox()
        self.sort_combo.setFixedWidth(180)
        for key, name in SORT_OPTIONS.items():
            self.sort_combo.addItem(name, userData=key)
        self._style_input(self.sort_combo)
        sort_row.addWidget(self.sort_combo)
        layout.addLayout(sort_row)

        return gb

    def _build_general_section(self) -> QGroupBox:
        gb = self._create_group_box("General")
        layout = QVBoxLayout(gb)
        layout.setContentsMargins(20, 14, 20, 20)
        layout.setSpacing(14)

        # Restore last session
        self.restore_session_cb = QCheckBox("Restore last opened workspace on application launch")
        self._style_checkbox(self.restore_session_cb)
        layout.addWidget(self.restore_session_cb)

        # Confirm before delete
        self.confirm_del_cb = QCheckBox("Confirm before deleting files and folders")
        self._style_checkbox(self.confirm_del_cb)
        layout.addWidget(self.confirm_del_cb)

        # Unsaved warnings
        self.unsaved_warn_cb = QCheckBox("Warn before closing documents with unsaved edits")
        self._style_checkbox(self.unsaved_warn_cb)
        layout.addWidget(self.unsaved_warn_cb)

        return gb

    def _style_input(self, widget):
        widget.setStyleSheet(f"""
            QComboBox, QSpinBox {{
                background-color: {COLOR_BG_MAIN};
                color: {COLOR_TEXT_PRIMARY};
                border: 1px solid {COLOR_BORDER};
                border-radius: 6px;
                padding: 4px 8px;
                font-size: 13px;
            }}
            QComboBox::drop-down {{
                border: none;
            }}
            QComboBox QAbstractItemView {{
                background-color: {COLOR_BG_CARD};
                color: {COLOR_TEXT_PRIMARY};
                selection-background-color: {COLOR_BG_SECONDARY};
                border: 1px solid {COLOR_BORDER};
            }}
        """)

    def _style_checkbox(self, cb: QCheckBox):
        cb.setStyleSheet(f"""
            QCheckBox {{
                color: {COLOR_TEXT_PRIMARY};
                font-size: 13px;
                spacing: 8px;
            }}
            QCheckBox::indicator {{
                width: 18px;
                height: 18px;
                border: 1px solid {COLOR_BORDER};
                border-radius: 4px;
                background-color: {COLOR_BG_MAIN};
            }}
            QCheckBox::indicator:checked {{
                background-color: {COLOR_ACCENT_GREEN};
                border-color: {COLOR_ACCENT_GREEN};
            }}
        """)

    def load_settings(self):
        """Populate UI from settings service."""
        # Appearance
        font = self.settings_service.get_font_family()
        idx = self.font_combo.findText(font)
        if idx >= 0:
            self.font_combo.setCurrentIndex(idx)
        self.font_size_spin.setValue(self.settings_service.get_font_size())

        # Editor
        self.tab_spin.setValue(self.settings_service.get_tab_size())
        self.word_wrap_cb.setChecked(self.settings_service.get_word_wrap())
        self.line_numbers_cb.setChecked(self.settings_service.get_line_numbers())

        open_mode = self.settings_service.get_default_open_mode()
        m_idx = self.open_mode_combo.findData(open_mode)
        if m_idx >= 0:
            self.open_mode_combo.setCurrentIndex(m_idx)

        # Workspace
        sort_key = self.settings_service.get_default_sort()
        s_idx = self.sort_combo.findData(sort_key)
        if s_idx >= 0:
            self.sort_combo.setCurrentIndex(s_idx)

        # General
        self.restore_session_cb.setChecked(self.settings_service.get_restore_last_session())
        self.confirm_del_cb.setChecked(self.settings_service.get_confirm_before_delete())
        self.unsaved_warn_cb.setChecked(self.settings_service.get_unsaved_warnings())

    def save_settings(self):
        """Save UI values back to settings service."""
        self.settings_service.set_font_family(self.font_combo.currentText())
        self.settings_service.set_font_size(self.font_size_spin.value())
        self.settings_service.set_tab_size(self.tab_spin.value())
        self.settings_service.set_word_wrap(self.word_wrap_cb.isChecked())
        self.settings_service.set_line_numbers(self.line_numbers_cb.isChecked())

        mode_data = self.open_mode_combo.currentData()
        if mode_data:
            self.settings_service.set_default_open_mode(mode_data)

        sort_data = self.sort_combo.currentData()
        if sort_data:
            self.settings_service.set_default_sort(sort_data)

        self.settings_service.set_restore_last_session(self.restore_session_cb.isChecked())
        self.settings_service.set_confirm_before_delete(self.confirm_del_cb.isChecked())
        self.settings_service.set_unsaved_warnings(self.unsaved_warn_cb.isChecked())

        self.settings_saved.emit()
