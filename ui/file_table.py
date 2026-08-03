"""File table widget for MAroUploadEr V1.

Displays uploaded files in a table with columns for thumbnail,
filename, size, type, status, progress, URL, and action buttons.
"""

import os
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

from PyQt6.QtCore import Qt, QSize, pyqtSignal
from PyQt6.QtGui import QColor, QFont, QIcon, QPixmap
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMenu,
    QProgressBar,
    QPushButton,
    QStyledItemDelegate,
    QStyleOptionViewItem,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from core.thumbnail import get_thumbnail, classify_file
from core.upload_manager import UploadItem, UploadStatus


class ProgressDelegate(QStyledItemDelegate):
    """Delegate for rendering progress bars in table cells."""

    def paint(self, painter, option: QStyleOptionViewItem, index) -> None:
        value = index.data(Qt.ItemDataRole.UserRole)
        if value is None:
            super().paint(painter, option, index)
            return
        progress = float(value)
        if progress <= 0:
            return

        painter.save()
        painter.setRenderHint(painter.RenderHint.Antialiasing)

        rect = option.rect.adjusted(8, 10, -8, -10)
        painter.setPen(Qt.PenStyle.NoPen)

        painter.setBrush(QColor("#1a1a2e"))
        painter.drawRoundedRect(rect, 4, 4)

        if progress > 0:
            bar_rect = rect.adjusted(0, 0, 0, 0)
            bar_rect.setWidth(int(rect.width() * progress))
            painter.setBrush(QColor("#00d4ff"))
            painter.drawRoundedRect(bar_rect, 4, 4)

        percent = f"{int(progress * 100)}%"
        painter.setPen(QColor("#e0e0e0"))
        font = QFont("Segoe UI", 9)
        painter.setFont(font)
        painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, percent)

        painter.restore()


class FileTableWidget(QTableWidget):
    """Table widget for displaying file upload items."""

    copy_url_requested = pyqtSignal(str)
    open_url_requested = pyqtSignal(str)
    delete_requested = pyqtSignal(int)
    retry_requested = pyqtSignal(int)
    copy_markdown_requested = pyqtSignal(str)
    copy_html_requested = pyqtSignal(str)

    def __init__(self, parent: QWidget = None) -> None:
        super().__init__(parent)
        self._items: Dict[int, int] = {}
        self._setup_table()

    def _setup_table(self) -> None:
        headers = ["", "File Name", "Size", "Type", "Status", "Progress", "Direct URL", "Actions"]
        self.setColumnCount(len(headers))
        self.setHorizontalHeaderLabels(headers)
        self.horizontalHeader().setSectionsClickable(False)
        self.horizontalHeader().setStretchLastSection(False)
        self.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        self.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        self.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        self.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)
        self.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)
        self.horizontalHeader().setSectionResizeMode(6, QHeaderView.ResizeMode.Stretch)
        self.horizontalHeader().setSectionResizeMode(7, QHeaderView.ResizeMode.Fixed)

        self.setColumnWidth(0, 56)
        self.setColumnWidth(2, 90)
        self.setColumnWidth(3, 70)
        self.setColumnWidth(4, 100)
        self.setColumnWidth(5, 120)
        self.setColumnWidth(7, 120)

        self.verticalHeader().setVisible(False)
        self.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.setAlternatingRowColors(False)
        self.setShowGrid(False)
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self._show_context_menu)

        self.setItemDelegateForColumn(5, ProgressDelegate(self))

    def add_item(self, item_id: int, item: UploadItem) -> int:
        row = self.rowCount()
        self.insertRow(row)
        self._items[item_id] = row

        # Thumbnail
        thumb_widget = QWidget()
        thumb_layout = QHBoxLayout(thumb_widget)
        thumb_layout.setContentsMargins(4, 2, 4, 2)
        thumb_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        thumb_label = QLabel()
        thumb_label.setFixedSize(48, 48)
        pixmap = get_thumbnail(item.file_path)
        if pixmap:
            thumb_label.setPixmap(pixmap.scaled(
                48, 48, Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            ))
        else:
            thumb_label.setText("?")
            thumb_label.setStyleSheet("color: #555; font-size: 20px;")
        thumb_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        thumb_layout.addWidget(thumb_label)
        self.setCellWidget(row, 0, thumb_widget)

        # File name
        name_item = QTableWidgetItem(item.file_name)
        name_item.setToolTip(item.file_path)
        name_item.setFlags(name_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
        self.setItem(row, 1, name_item)

        # Size
        size_text = self._format_size(item.file_size)
        size_item = QTableWidgetItem(size_text)
        size_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        size_item.setFlags(size_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
        self.setItem(row, 2, size_item)

        # Type
        file_type = classify_file(item.file_name)
        type_item = QTableWidgetItem(file_type.upper())
        type_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        type_item.setFlags(type_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
        self.setItem(row, 3, type_item)

        # Status
        status_item = QTableWidgetItem(item.status.value.capitalize())
        status_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        status_item.setFlags(status_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
        self.setItem(row, 4, status_item)

        # Progress
        progress_item = QTableWidgetItem()
        progress_item.setData(Qt.ItemDataRole.UserRole, item.progress)
        progress_item.setFlags(progress_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
        self.setItem(row, 5, progress_item)

        # URL
        url_item = QTableWidgetItem(item.url)
        url_item.setFlags(url_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
        self.setItem(row, 6, url_item)

        # Action buttons
        self._setup_action_buttons(row, item_id)

        return row

    def _setup_action_buttons(self, row: int, item_id: int) -> None:
        container = QWidget()
        layout = QHBoxLayout(container)
        layout.setContentsMargins(2, 2, 2, 2)
        layout.setSpacing(4)

        copy_btn = QPushButton("📋")
        copy_btn.setFixedSize(26, 26)
        copy_btn.setToolTip("Copy URL")
        copy_btn.setStyleSheet("""
            QPushButton {
                background: transparent; border: 1px solid #2a2a4a;
                border-radius: 4px; font-size: 12px;
            }
            QPushButton:hover { border-color: #00d4ff; }
        """)
        copy_btn.clicked.connect(lambda: self._on_copy(item_id))

        open_btn = QPushButton("🔗")
        open_btn.setFixedSize(26, 26)
        open_btn.setToolTip("Open URL")
        open_btn.setStyleSheet("""
            QPushButton {
                background: transparent; border: 1px solid #2a2a4a;
                border-radius: 4px; font-size: 12px;
            }
            QPushButton:hover { border-color: #2ecc71; }
        """)
        open_btn.clicked.connect(lambda: self._on_open(item_id))

        delete_btn = QPushButton("🗑")
        delete_btn.setFixedSize(26, 26)
        delete_btn.setToolTip("Delete")
        delete_btn.setStyleSheet("""
            QPushButton {
                background: transparent; border: 1px solid #2a2a4a;
                border-radius: 4px; font-size: 12px;
            }
            QPushButton:hover { border-color: #e74c3c; }
        """)
        delete_btn.clicked.connect(lambda: self._on_delete(item_id))

        retry_btn = QPushButton("🔄")
        retry_btn.setFixedSize(26, 26)
        retry_btn.setToolTip("Retry")
        retry_btn.setStyleSheet("""
            QPushButton {
                background: transparent; border: 1px solid #2a2a4a;
                border-radius: 4px; font-size: 12px;
            }
            QPushButton:hover { border-color: #f39c12; }
        """)
        retry_btn.clicked.connect(lambda: self._on_retry(item_id))

        layout.addWidget(copy_btn)
        layout.addWidget(open_btn)
        layout.addWidget(delete_btn)
        layout.addWidget(retry_btn)

        self.setCellWidget(row, 7, container)

    def update_status(self, item_id: int, status: str) -> None:
        row = self._items.get(item_id, -1)
        if row < 0 or row >= self.rowCount():
            return
        item = self.item(row, 4)
        if item:
            item.setText(status.capitalize())
            color = self._status_color(status)
            item.setForeground(QColor(color))

    def update_progress(self, item_id: int, progress: float) -> None:
        row = self._items.get(item_id, -1)
        if row < 0 or row >= self.rowCount():
            return
        prog_item = self.item(row, 5)
        if prog_item:
            prog_item.setData(Qt.ItemDataRole.UserRole, progress)

    def update_url(self, item_id: int, url: str) -> None:
        row = self._items.get(item_id, -1)
        if row < 0 or row >= self.rowCount():
            return
        self.item(row, 6).setText(url)

    def remove_item(self, item_id: int) -> None:
        row = self._items.pop(item_id, -1)
        if row >= 0 and row < self.rowCount():
            self.removeRow(row)
            self._renumber()

    def clear_all(self) -> None:
        self.setRowCount(0)
        self._items.clear()

    def _renumber(self) -> None:
        self._items.clear()
        for row in range(self.rowCount()):
            pass

    def _on_copy(self, item_id: int) -> None:
        row = self._items.get(item_id, -1)
        if row >= 0:
            url = self.item(row, 6).text()
            if url:
                self.copy_url_requested.emit(url)

    def _on_open(self, item_id: int) -> None:
        row = self._items.get(item_id, -1)
        if row >= 0:
            url = self.item(row, 6).text()
            if url:
                self.open_url_requested.emit(url)

    def _on_delete(self, item_id: int) -> None:
        self.delete_requested.emit(item_id)

    def _on_retry(self, item_id: int) -> None:
        self.retry_requested.emit(item_id)

    def _status_color(self, status: str) -> str:
        colors = {
            "pending": "#7f8c8d",
            "uploading": "#f39c12",
            "uploaded": "#2ecc71",
            "failed": "#e74c3c",
            "cancelled": "#7f8c8d",
        }
        return colors.get(status.lower(), "#7f8c8d")

    def _format_size(self, size_bytes: int) -> str:
        if size_bytes >= 1024 * 1024:
            return f"{size_bytes / (1024*1024):.1f} MB"
        elif size_bytes >= 1024:
            return f"{size_bytes / 1024:.1f} KB"
        return f"{size_bytes} B"

    def _show_context_menu(self, position) -> None:
        row = self.rowAt(position.y())
        if row < 0:
            return

        item_id = None
        for iid, r in self._items.items():
            if r == row:
                item_id = iid
                break
        if item_id is None:
            return

        url = self.item(row, 6).text()
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu {
                background-color: #1a1a2e;
                color: #e0e0e0;
                border: 1px solid #2a2a4a;
                border-radius: 8px;
                padding: 4px;
            }
            QMenu::item {
                padding: 8px 24px;
                border-radius: 4px;
            }
            QMenu::item:selected {
                background-color: #0f3460;
                color: #00d4ff;
            }
            QMenu::separator {
                height: 1px;
                background-color: #2a2a4a;
                margin: 4px 8px;
            }
        """)

        if url:
            copy_action = menu.addAction("📋 Copy URL")
            copy_action.triggered.connect(
                lambda: self.copy_url_requested.emit(url)
            )
            open_action = menu.addAction("🔗 Open URL")
            open_action.triggered.connect(
                lambda: self.open_url_requested.emit(url)
            )
            copy_html = menu.addAction("📝 Copy HTML")
            copy_html.triggered.connect(
                lambda: self.copy_html_requested.emit(
                    f'<a href="{url}">{url}</a>'
                )
            )
            copy_md = menu.addAction("📝 Copy Markdown")
            copy_md.triggered.connect(
                lambda: self.copy_markdown_requested.emit(
                    f"[{Path(self.item(row, 1).text()).name}]({url})"
                )
            )
            menu.addSeparator()

        delete_action = menu.addAction("🗑 Delete")
        delete_action.triggered.connect(
            lambda: self.delete_requested.emit(item_id)
        )
        retry_action = menu.addAction("🔄 Retry Upload")
        retry_action.triggered.connect(
            lambda: self.retry_requested.emit(item_id)
        )

        menu.exec(self.mapToGlobal(position))

    def get_selected_urls(self) -> List[str]:
        urls = []
        for row in range(self.rowCount()):
            if self.item(row, 0).isSelected():
                url = self.item(row, 6).text()
                if url:
                    urls.append(url)
        return urls

    def get_all_urls(self) -> List[str]:
        urls = []
        for row in range(self.rowCount()):
            url = self.item(row, 6).text()
            if url:
                urls.append(url)
        return urls
