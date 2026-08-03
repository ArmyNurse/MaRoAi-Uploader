"""Main window for MAroUploadEr V1.

Central application window with custom title bar, navigation toolbar,
and stacked widget for page switching.
"""

from typing import Optional

from PyQt6.QtCore import Qt, QPropertyAnimation, QEasingCurve, QRect, pyqtSignal
from PyQt6.QtGui import QAction, QColor, QKeySequence, QIcon
from PyQt6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QSizePolicy,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from core.config import ConfigManager
from core.database import DatabaseManager
from core.logger import get_logger
from core.upload_manager import UploadManager
from ui.about_widget import AboutWidget
from ui.export_widget import ExportWidget
from ui.gallery_widget import GalleryWidget
from ui.history_widget import HistoryWidget
from ui.home_widget import HomeWidget
from ui.settings_widget import SettingsWidget
from ui.title_bar import TitleBar

logger = get_logger("main_window")


class NavButton(QPushButton):
    """Navigation button with active state indicator."""

    def __init__(self, text: str, icon: str = "") -> None:
        super().__init__()
        self._active = False
        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumHeight(40)
        self.setText(f"  {icon}  {text}" if icon else text)
        self.setStyleSheet("""
            QPushButton {
                background: transparent;
                color: #7f8c8d;
                border: none;
                border-radius: 8px;
                padding: 8px 16px;
                font-size: 13px;
                font-weight: 500;
                text-align: left;
            }
            QPushButton:hover {
                background: rgba(0, 212, 255, 0.08);
                color: #e0e0e0;
            }
        """)

    def set_active(self, active: bool) -> None:
        self._active = active
        if active:
            self.setStyleSheet("""
                QPushButton {
                    background: rgba(0, 212, 255, 0.12);
                    color: #00d4ff;
                    border: none;
                    border-right: 3px solid #00d4ff;
                    border-radius: 8px;
                    padding: 8px 16px;
                    font-size: 13px;
                    font-weight: bold;
                    text-align: left;
                }
                QPushButton:hover {
                    background: rgba(0, 212, 255, 0.18);
                }
            """)
        else:
            self.setStyleSheet("""
                QPushButton {
                    background: transparent;
                    color: #7f8c8d;
                    border: none;
                    border-radius: 8px;
                    padding: 8px 16px;
                    font-size: 13px;
                    font-weight: 500;
                    text-align: left;
                }
                QPushButton:hover {
                    background: rgba(0, 212, 255, 0.08);
                    color: #e0e0e0;
                }
            """)
        self.setChecked(active)


class MainWindow(QMainWindow):
    """Main application window."""

    def __init__(self) -> None:
        super().__init__()
        self.config = ConfigManager()
        self.db = DatabaseManager()
        self.upload_manager = UploadManager()
        self._nav_buttons: list = []
        self.setup_window()
        self.setup_ui()
        self.setup_shortcuts()
        self._load_window_state()

    def setup_window(self) -> None:
        self.setWindowTitle("MAroUploadEr V1")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setMinimumSize(900, 600)

        win_w = self.config.get("window", "width", 1200)
        win_h = self.config.get("window", "height", 800)
        self.resize(win_w, win_h)

        screen = QApplication.primaryScreen()
        if screen:
            center = screen.availableGeometry().center()
            self.move(center.x() - win_w // 2, center.y() - win_h // 2)

        self.setStyleSheet("""
            QMainWindow {
                background-color: #0d0d0d;
            }
        """)

    def setup_ui(self) -> None:
        central = QWidget()
        central.setObjectName("central")
        central.setStyleSheet("""
            #central {
                background-color: #0d0d0d;
                border-radius: 12px;
            }
        """)
        self.setCentralWidget(central)

        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(8, 0, 8, 8)
        main_layout.setSpacing(0)

        # Title bar
        self.title_bar = TitleBar(self)
        self.title_bar.minimize_clicked.connect(self.showMinimized)
        self.title_bar.maximize_clicked.connect(self._toggle_maximize)
        self.title_bar.close_clicked.connect(self.close)
        main_layout.addWidget(self.title_bar)

        # Content area
        content = QWidget()
        content.setStyleSheet("""
            QWidget {
                background-color: #0d0d0d;
                border-bottom-left-radius: 12px;
                border-bottom-right-radius: 12px;
            }
        """)
        content_layout = QHBoxLayout(content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        # Sidebar
        sidebar = QWidget()
        sidebar.setFixedWidth(180)
        sidebar.setStyleSheet("""
            QWidget {
                background-color: rgba(13, 13, 13, 0.9);
                border-right: 1px solid #1a1a2e;
            }
        """)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(8, 8, 8, 8)
        sidebar_layout.setSpacing(4)

        nav_items = [
            ("Home", "🏠"),
            ("Upload Files", "📁"),
            ("Upload Folder", "📂"),
            ("Gallery", "🖼"),
            ("History", "📜"),
            ("Export", "📊"),
            ("Settings", "⚙"),
            ("About", "ℹ"),
        ]

        self.stacked = QStackedWidget()
        self.home_page = HomeWidget(self.upload_manager)
        self.gallery_page = GalleryWidget()
        self.history_page = HistoryWidget()
        self.export_page = ExportWidget()
        self.settings_page = SettingsWidget()
        self.about_page = AboutWidget()

        self.stacked.addWidget(self.home_page)      # 0
        self.stacked.addWidget(self.gallery_page)    # 1
        self.stacked.addWidget(self.history_page)    # 2
        self.stacked.addWidget(self.export_page)     # 3
        self.stacked.addWidget(self.settings_page)   # 4
        self.stacked.addWidget(self.about_page)      # 5

        for i, (text, icon) in enumerate(nav_items):
            btn = NavButton(text, icon)
            btn.clicked.connect(lambda checked, idx=i: self._switch_page(idx))
            sidebar_layout.addWidget(btn)
            self._nav_buttons.append(btn)

        sidebar_layout.addStretch()

        # App info at bottom of sidebar
        version_label = QLabel("MAroUploadEr V1")
        version_label.setStyleSheet("""
            QLabel {
                color: #3a3a5a;
                font-size: 10px;
                padding: 8px;
                background: transparent;
            }
        """)
        version_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sidebar_layout.addWidget(version_label)

        content_layout.addWidget(sidebar)
        content_layout.addWidget(self.stacked, stretch=1)

        main_layout.addWidget(content, stretch=1)

        # Connect settings save signal
        self.settings_page.settings_saved.connect(self._on_settings_saved)

    def _switch_page(self, index: int) -> None:
        for i, btn in enumerate(self._nav_buttons):
            btn.set_active(i == index)

        # Map nav items to stacked widget pages
        page_map = {
            0: 0,  # Home
            1: 0,  # Upload Files -> Home
            2: 0,  # Upload Folder -> Home
            3: 1,  # Gallery
            4: 2,  # History
            5: 3,  # Export
            6: 4,  # Settings
            7: 5,  # About
        }
        page_idx = page_map.get(index, 0)
        self.stacked.setCurrentIndex(page_idx)

        # Refresh data when switching to certain pages
        if page_idx == 1:
            self.gallery_page.refresh()
        elif page_idx == 2:
            self.history_page.refresh()
        elif page_idx == 3:
            self.export_page.refresh()

        # Handle special navigation
        if index == 1:  # Upload Files
            self.home_page._select_files()
        elif index == 2:  # Upload Folder
            self.home_page._select_folder()

    def _toggle_maximize(self) -> None:
        if self.isMaximized():
            self.showNormal()
        else:
            self.showMaximized()

    def setup_shortcuts(self) -> None:
        # Ctrl+O - Open files
        open_files = QAction("Open Files", self)
        open_files.setShortcut(QKeySequence("Ctrl+O"))
        open_files.triggered.connect(lambda: self.home_page._select_files())
        self.addAction(open_files)

        # Ctrl+Shift+O - Open folder
        open_folder = QAction("Open Folder", self)
        open_folder.setShortcut(QKeySequence("Ctrl+Shift+O"))
        open_folder.triggered.connect(lambda: self.home_page._select_folder())
        self.addAction(open_folder)

        # Ctrl+U - Upload
        upload = QAction("Upload", self)
        upload.setShortcut(QKeySequence("Ctrl+U"))
        upload.triggered.connect(lambda: self.home_page._start_upload())
        self.addAction(upload)

        # Ctrl+C - Copy URL (from home page table)
        copy_url = QAction("Copy URL", self)
        copy_url.setShortcut(QKeySequence("Ctrl+C"))
        copy_url.triggered.connect(self._copy_selected_url)
        self.addAction(copy_url)

        # Delete key
        delete = QAction("Delete", self)
        delete.setShortcut(QKeySequence("Delete"))
        delete.triggered.connect(self._delete_selected)
        self.addAction(delete)

        # F5 - Refresh
        refresh = QAction("Refresh", self)
        refresh.setShortcut(QKeySequence("F5"))
        refresh.triggered.connect(self._refresh_current)
        self.addAction(refresh)

    def _copy_selected_url(self) -> None:
        current = self.stacked.currentIndex()
        if current == 0:
            urls = self.home_page.file_table.get_selected_urls()
            if urls:
                QApplication.clipboard().setText("\n".join(urls))

    def _delete_selected(self) -> None:
        current = self.stacked.currentIndex()
        if current == 0:
            self.home_page._delete_selected()

    def _refresh_current(self) -> None:
        current = self.stacked.currentIndex()
        if current == 1:
            self.gallery_page.refresh()
        elif current == 2:
            self.history_page.refresh()

    def _on_settings_saved(self) -> None:
        self.upload_manager._init_client()
        logger.info("Upload client re-initialized with new settings")

    def _load_window_state(self) -> None:
        maximized = self.config.get("window", "maximized", False)
        if maximized:
            self.showMaximized()
            self.title_bar.set_maximized_state(True)

    def closeEvent(self, event) -> None:
        self.config.set("window", "x", self.x())
        self.config.set("window", "y", self.y())
        self.config.set("window", "width", self.width())
        self.config.set("window", "height", self.height())
        self.config.set("window", "maximized", self.isMaximized())
        try:
            self.config.save()
        except Exception:
            pass
        self.db.close()
        event.accept()
