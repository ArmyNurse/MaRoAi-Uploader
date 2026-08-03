"""Home/Upload widget for MAroUploadEr V1.

Main upload interface with file selection, drag & drop area,
file table, preview panel, and upload controls.
"""

import os
from pathlib import Path
from typing import List, Optional

from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QAction, QClipboard, QKeySequence
from PyQt6.QtWidgets import (
    QApplication,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QSplitter,
    QVBoxLayout,
    QWidget,
)

from core.config import ConfigManager
from core.logger import get_logger
from core.upload_manager import UploadManager, UploadStatus
from ui.drag_drop_widget import DragDropWidget
from ui.file_table import FileTableWidget
from ui.preview_widget import PreviewWidget

logger = get_logger("home_widget")


class HomeWidget(QWidget):
    """Main upload interface widget."""

    def __init__(self, upload_manager: UploadManager, parent: QWidget = None) -> None:
        super().__init__(parent)
        self.upload_manager = upload_manager
        self.config = ConfigManager()
        self._selected_files: List[str] = []
        self.setup_ui()
        self._connect_signals()
        self._setup_shortcuts()

    def setup_ui(self) -> None:
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(12)

        # Toolbar
        toolbar = QWidget()
        toolbar.setStyleSheet("""
            QWidget {
                background-color: rgba(13, 13, 13, 0.8);
                border: 1px solid #1a1a2e;
                border-radius: 12px;
            }
        """)
        toolbar_layout = QHBoxLayout(toolbar)
        toolbar_layout.setContentsMargins(12, 8, 12, 8)
        toolbar_layout.setSpacing(8)

        self.select_files_btn = QPushButton("📁 Select Files")
        self.select_files_btn.setToolTip("Ctrl+O")
        self.select_files_btn.setStyleSheet("""
            QPushButton {
                background: #0f3460; color: #00d4ff;
                border: 1px solid #00d4ff; border-radius: 8px;
                padding: 8px 16px; font-weight: bold;
            }
            QPushButton:hover { background: #16213e; }
        """)

        self.select_folder_btn = QPushButton("📂 Select Folder")
        self.select_folder_btn.setToolTip("Ctrl+Shift+O")
        self.select_folder_btn.setStyleSheet("""
            QPushButton {
                background: #1a1a2e; color: #e0e0e0;
                border: 1px solid #2a2a4a; border-radius: 8px;
                padding: 8px 16px;
            }
            QPushButton:hover { border-color: #00d4ff; }
        """)

        self.upload_btn = QPushButton("⬆ Upload")
        self.upload_btn.setToolTip("Ctrl+U")
        self.upload_btn.setStyleSheet("""
            QPushButton {
                background: #00d4ff; color: #0d0d0d;
                border: none; border-radius: 8px;
                padding: 8px 24px; font-weight: bold;
            }
            QPushButton:hover { background: #00b8e6; }
            QPushButton:disabled { background: #2a2a4a; color: #555; }
        """)
        self.upload_btn.setEnabled(False)

        self.cancel_btn = QPushButton("✕ Cancel")
        self.cancel_btn.setStyleSheet("""
            QPushButton {
                background: transparent; color: #e74c3c;
                border: 1px solid #e74c3c; border-radius: 8px;
                padding: 8px 16px;
            }
            QPushButton:hover { background: rgba(231, 76, 60, 0.15); }
        """)

        self.delete_selected_btn = QPushButton("🗑 Delete Selected")
        self.delete_selected_btn.setStyleSheet("""
            QPushButton {
                background: transparent; color: #e0e0e0;
                border: 1px solid #2a2a4a; border-radius: 8px;
                padding: 8px 12px;
            }
            QPushButton:hover { border-color: #e74c3c; color: #e74c3c; }
        """)

        self.delete_all_btn = QPushButton("🗑 Delete All")
        self.delete_all_btn.setStyleSheet("""
            QPushButton {
                background: transparent; color: #e0e0e0;
                border: 1px solid #2a2a4a; border-radius: 8px;
                padding: 8px 12px;
            }
            QPushButton:hover { border-color: #e74c3c; color: #e74c3c; }
        """)

        self.retry_btn = QPushButton("🔄 Retry All")
        self.retry_btn.setStyleSheet("""
            QPushButton {
                background: transparent; color: #e0e0e0;
                border: 1px solid #2a2a4a; border-radius: 8px;
                padding: 8px 12px;
            }
            QPushButton:hover { border-color: #f39c12; color: #f39c12; }
        """)

        toolbar_layout.addWidget(self.select_files_btn)
        toolbar_layout.addWidget(self.select_folder_btn)
        toolbar_layout.addSpacing(8)
        toolbar_layout.addWidget(self.upload_btn)
        toolbar_layout.addWidget(self.cancel_btn)
        toolbar_layout.addSpacing(8)
        toolbar_layout.addWidget(self.delete_selected_btn)
        toolbar_layout.addWidget(self.delete_all_btn)
        toolbar_layout.addWidget(self.retry_btn)
        toolbar_layout.addStretch()

        main_layout.addWidget(toolbar)

        # Drag & Drop
        self.drag_drop = DragDropWidget()
        main_layout.addWidget(self.drag_drop)

        # Main content splitter: table + preview
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setStyleSheet("""
            QSplitter::handle {
                background: #1a1a2e;
                width: 2px;
            }
        """)

        # File table
        self.file_table = FileTableWidget()
        splitter.addWidget(self.file_table)

        # Preview
        self.preview_widget = PreviewWidget()
        splitter.addWidget(self.preview_widget)
        splitter.setSizes([600, 320])

        main_layout.addWidget(splitter, stretch=1)

        # Status bar
        status_bar = QWidget()
        status_bar.setStyleSheet("""
            QWidget {
                background-color: rgba(13, 13, 13, 0.8);
                border: 1px solid #1a1a2e;
                border-radius: 8px;
            }
        """)
        status_layout = QHBoxLayout(status_bar)
        status_layout.setContentsMargins(12, 6, 12, 6)
        status_layout.setSpacing(16)

        self.speed_label = QLabel("Speed: --")
        self.speed_label.setStyleSheet("color: #7f8c8d; font-size: 11px; background: transparent;")

        self.uploaded_label = QLabel("Uploaded: 0")
        self.uploaded_label.setStyleSheet("color: #2ecc71; font-size: 11px; background: transparent;")

        self.failed_label = QLabel("Failed: 0")
        self.failed_label.setStyleSheet("color: #e74c3c; font-size: 11px; background: transparent;")

        self.pending_label = QLabel("Pending: 0")
        self.pending_label.setStyleSheet("color: #f39c12; font-size: 11px; background: transparent;")

        self.search_input = QPushButton("🔍 Search")
        self.search_input.setStyleSheet("""
            QPushButton {
                background: #1a1a2e; color: #7f8c8d;
                border: 1px solid #2a2a4a; border-radius: 6px;
                padding: 4px 12px; font-size: 11px;
            }
            QPushButton:hover { border-color: #00d4ff; }
        """)
        self.search_input.setFixedWidth(100)

        status_layout.addWidget(self.speed_label)
        status_layout.addWidget(self.uploaded_label)
        status_layout.addWidget(self.failed_label)
        status_layout.addWidget(self.pending_label)
        status_layout.addStretch()
        status_layout.addWidget(self.search_input)

        main_layout.addWidget(status_bar)

    def _connect_signals(self) -> None:
        self.select_files_btn.clicked.connect(self._select_files)
        self.select_folder_btn.clicked.connect(self._select_folder)
        self.upload_btn.clicked.connect(self._start_upload)
        self.cancel_btn.clicked.connect(self._cancel_all)
        self.delete_selected_btn.clicked.connect(self._delete_selected)
        self.delete_all_btn.clicked.connect(self._delete_all)
        self.retry_btn.clicked.connect(self._retry_all)

        self.drag_drop.files_dropped.connect(self._add_files)

        self.file_table.copy_url_requested.connect(self._copy_url)
        self.file_table.open_url_requested.connect(self._open_url)
        self.file_table.delete_requested.connect(self._delete_item)
        self.file_table.retry_requested.connect(self._retry_item)
        self.file_table.copy_markdown_requested.connect(self._copy_markdown)
        self.file_table.copy_html_requested.connect(self._copy_html)
        self.file_table.itemClicked.connect(self._on_table_item_clicked)

        um = self.upload_manager
        um.signals.progress_updated.connect(self.file_table.update_progress)
        um.signals.status_changed.connect(self.file_table.update_status)
        um.signals.url_updated.connect(self.file_table.update_url)
        um.signals.overall_progress.connect(self._on_overall_progress)
        um.signals.speed_updated.connect(self._on_speed_updated)
        um.signals.all_completed.connect(self._on_all_completed)
        um.signals.connection_error.connect(self._on_connection_error)

    def _setup_shortcuts(self) -> None:
        pass

    def _select_files(self) -> None:
        files, _ = QFileDialog.getOpenFileNames(
            self, "Select Files",
            "",
            "All Files (*);;Images (*.jpg *.jpeg *.png *.gif *.bmp *.webp);;"
            "Videos (*.mp4 *.avi *.mkv *.mov *.wmv);;"
            "PDF (*.pdf);;Archives (*.zip *.rar *.7z)"
        )
        if files:
            self._add_files(files)

    def _select_folder(self) -> None:
        folder = QFileDialog.getExistingDirectory(
            self, "Select Folder"
        )
        if folder:
            files = []
            for root, _, filenames in os.walk(folder):
                for fname in filenames:
                    files.append(os.path.join(root, fname))
            if files:
                self._add_files(files)

    def _add_files(self, files: List[str]) -> None:
        ids = self.upload_manager.add_files(files)
        for item_id in ids:
            item = self.upload_manager.get_item(item_id)
            if item:
                self.file_table.add_item(item_id, item)
        self._update_upload_button()
        logger.info(f"Added {len(ids)} files to queue")

    def _start_upload(self) -> None:
        if self.upload_manager.get_pending_count() == 0:
            return
        self.upload_btn.setEnabled(False)
        self.select_files_btn.setEnabled(False)
        self.select_folder_btn.setEnabled(False)
        self.upload_manager.start_upload()

    def _cancel_all(self) -> None:
        self.upload_manager.stop()
        self._reset_controls()
        logger.info("Upload cancelled by user")

    def _delete_selected(self) -> None:
        rows = set()
        for model_index in self.file_table.selectedIndexes():
            rows.add(model_index.row())
        item_ids = []
        for item_id, row in list(self.file_table._items.items()):
            if row in rows:
                item_ids.append(item_id)
        for item_id in item_ids:
            self._delete_item(item_id)

    def _delete_all(self) -> None:
        reply = QMessageBox.question(
            self, "Delete All",
            "Remove all files from the queue?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.upload_manager.clear_all()
            self.file_table.clear_all()
            self._update_upload_button()
            self.preview_widget.clear_preview()

    def _retry_all(self) -> None:
        self.upload_manager.retry_all_failed()
        self._update_upload_button()

    def _delete_item(self, item_id: int) -> None:
        self.upload_manager.remove_item(item_id)
        self.file_table.remove_item(item_id)
        self._update_upload_button()

    def _retry_item(self, item_id: int) -> None:
        self.upload_manager.retry_item(item_id)
        self._update_upload_button()

    def _copy_url(self, url: str) -> None:
        clipboard = QApplication.clipboard()
        clipboard.setText(url)
        logger.info(f"Copied URL: {url[:50]}...")

    def _open_url(self, url: str) -> None:
        import webbrowser
        webbrowser.open(url)

    def _copy_markdown(self, text: str) -> None:
        QApplication.clipboard().setText(text)

    def _copy_html(self, text: str) -> None:
        QApplication.clipboard().setText(text)

    def _on_table_item_clicked(self, index) -> None:
        row = index.row()
        for item_id, r in self.file_table._items.items():
            if r == row:
                item = self.upload_manager.get_item(item_id)
                if item and os.path.isfile(item.file_path):
                    self.preview_widget.show_preview(item.file_path)
                break

    def _on_overall_progress(
        self, progress: float, uploaded: int,
        failed: int, total: int, pending: int
    ) -> None:
        self.uploaded_label.setText(f"Uploaded: {uploaded}")
        self.failed_label.setText(f"Failed: {failed}")
        self.pending_label.setText(f"Pending: {pending}")

    def _on_speed_updated(self, speed_bps: float, speed_str: str) -> None:
        self.speed_label.setText(f"Speed: {speed_str}")

    def _on_all_completed(self) -> None:
        self._reset_controls()
        logger.info("All uploads completed")

    def _on_connection_error(self, message: str) -> None:
        QMessageBox.warning(self, "Configuration Error", message)
        self._reset_controls()

    def _reset_controls(self) -> None:
        self.upload_btn.setEnabled(True)
        self.select_files_btn.setEnabled(True)
        self.select_folder_btn.setEnabled(True)

    def _update_upload_button(self) -> None:
        count = self.upload_manager.get_pending_count()
        self.upload_btn.setEnabled(count > 0)
