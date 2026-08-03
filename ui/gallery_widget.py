"""Gallery widget for MAroUploadEr V1.

Displays uploaded files in a visual gallery grid with
thumbnails and file information.
"""

import os
from pathlib import Path
from typing import Any, Dict, List, Optional

from PyQt6.QtCore import Qt, QSize, pyqtSignal
from PyQt6.QtGui import QFont, QIcon, QPixmap
from PyQt6.QtWidgets import (
    QApplication,
    QFileDialog,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from core.database import DatabaseManager
from core.thumbnail import get_thumbnail, classify_file


class GalleryItem(QWidget):
    """Individual gallery item widget."""

    clicked = pyqtSignal(str)

    def __init__(
        self, url: str, file_name: str, file_type: str,
        thumbnail_url: str = "", parent: QWidget = None
    ) -> None:
        super().__init__(parent)
        self.url = url
        self.file_name = file_name
        self.file_type = file_type
        self.setFixedSize(160, 180)
        self.setStyleSheet("""
            GalleryItem {
                background-color: #0d0d0d;
                border: 1px solid #1a1a2e;
                border-radius: 8px;
            }
            GalleryItem:hover {
                border-color: #00d4ff;
                background-color: rgba(0, 212, 255, 0.05);
            }
        """)
        self.setup_ui()

    def setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(6)

        # Thumbnail
        thumb_label = QLabel()
        thumb_label.setFixedSize(120, 120)
        thumb_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        if self.url:
            pixmap = get_thumbnail(self.url)
            if pixmap:
                scaled = pixmap.scaled(
                    120, 120,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
                thumb_label.setPixmap(scaled)
            else:
                thumb_label.setText(classify_file(self.file_name).upper())
                thumb_label.setStyleSheet("color: #00d4ff; font-size: 24px; font-weight: bold;")
        else:
            thumb_label.setText(classify_file(self.file_name).upper())
            thumb_label.setStyleSheet("color: #00d4ff; font-size: 24px; font-weight: bold;")

        layout.addWidget(thumb_label)

        # Name
        name = self.file_name
        if len(name) > 20:
            name = name[:17] + "..."
        name_label = QLabel(name)
        name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        name_label.setStyleSheet("color: #e0e0e0; font-size: 11px; background: transparent;")
        name_label.setToolTip(self.file_name)
        layout.addWidget(name_label)

        # Type
        type_label = QLabel(classify_file(self.file_name).upper())
        type_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        type_label.setStyleSheet("color: #7f8c8d; font-size: 9px; background: transparent;")
        layout.addWidget(type_label)

    def mousePressEvent(self, event) -> None:
        self.clicked.emit(self.url)


class GalleryWidget(QWidget):
    """Gallery view showing uploaded files in a grid."""

    def __init__(self, parent: QWidget = None) -> None:
        super().__init__(parent)
        self.db = DatabaseManager()
        self._records: List[Dict[str, Any]] = []
        self.setup_ui()

    def setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        header = QLabel("Gallery")
        header.setStyleSheet("""
            QLabel {
                color: #00d4ff;
                font-size: 20px;
                font-weight: bold;
            }
        """)
        layout.addWidget(header)

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setStyleSheet("""
            QScrollArea {
                background: transparent;
                border: none;
            }
        """)

        self.grid_container = QWidget()
        self.grid_container.setStyleSheet("background: transparent;")
        self.grid_layout = QGridLayout(self.grid_container)
        self.grid_layout.setSpacing(12)
        self.grid_layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)

        self.scroll_area.setWidget(self.grid_container)
        layout.addWidget(self.scroll_area, stretch=1)

    def refresh(self) -> None:
        self._records = self.db.get_records()
        self._build_grid()

    def _build_grid(self) -> None:
        while self.grid_layout.count():
            item = self.grid_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        cols = max(1, self.width() // 180)

        for i, record in enumerate(self._records):
            item = GalleryItem(
                url=record.get("direct_url", ""),
                file_name=record.get("file_name", ""),
                file_type=record.get("file_type", ""),
                thumbnail_url=record.get("thumbnail_url", ""),
            )
            item.clicked.connect(self._on_item_clicked)
            row = i // cols
            col = i % cols
            self.grid_layout.addWidget(item, row, col)

        if not self._records:
            empty = QLabel("No uploads yet.\nStart uploading files to see them here.")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty.setStyleSheet("color: #555; font-size: 14px;")
            self.grid_layout.addWidget(empty, 0, 0, 1, cols)

    def _on_item_clicked(self, url: str) -> None:
        if url:
            import webbrowser
            webbrowser.open(url)

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self._build_grid()
