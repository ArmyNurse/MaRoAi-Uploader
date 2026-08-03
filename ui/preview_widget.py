"""Preview widget for MAroUploadEr V1.

Displays a large preview of selected image files or
an icon representation for video and other file types.
"""

import os
from pathlib import Path
from typing import Optional

from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QFont, QPixmap
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from core.thumbnail import (
    IMAGE_EXTENSIONS,
    VIDEO_EXTENSIONS,
    classify_file,
    generate_type_icon,
    get_thumbnail,
)

PREVIEW_SIZE = (480, 360)


class PreviewWidget(QFrame):
    """Widget for displaying file previews."""

    def __init__(self, parent: QWidget = None) -> None:
        super().__init__(parent)
        self._current_file: Optional[str] = None
        self.setup_ui()

    def setup_ui(self) -> None:
        self.setFixedWidth(320)
        self.setStyleSheet("""
            PreviewWidget {
                background-color: #0d0d0d;
                border: 1px solid #1a1a2e;
                border-radius: 12px;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        header = QLabel("Preview")
        header.setStyleSheet("""
            QLabel {
                color: #00d4ff;
                font-size: 14px;
                font-weight: bold;
                padding: 4px 0;
                background: transparent;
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

        self.preview_container = QWidget()
        self.preview_container.setStyleSheet("background: transparent;")
        preview_layout = QVBoxLayout(self.preview_container)
        preview_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.preview_label = QLabel("No file selected")
        self.preview_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview_label.setMinimumSize(280, 200)
        self.preview_label.setStyleSheet("""
            QLabel {
                color: #555;
                font-size: 14px;
                background: transparent;
                border: 1px dashed #2a2a4a;
                border-radius: 8px;
            }
        """)

        preview_layout.addWidget(self.preview_label)
        self.scroll_area.setWidget(self.preview_container)
        layout.addWidget(self.scroll_area)

        self.info_widget = QWidget()
        self.info_widget.setStyleSheet("background: transparent;")
        info_layout = QVBoxLayout(self.info_widget)
        info_layout.setContentsMargins(0, 4, 0, 0)
        info_layout.setSpacing(2)

        self.name_label = QLabel("")
        self.name_label.setStyleSheet("""
            QLabel { color: #e0e0e0; font-size: 12px; background: transparent; }
        """)
        self.name_label.setWordWrap(True)

        self.size_label = QLabel("")
        self.size_label.setStyleSheet("""
            QLabel { color: #7f8c8d; font-size: 11px; background: transparent; }
        """)

        info_layout.addWidget(self.name_label)
        info_layout.addWidget(self.size_label)
        layout.addWidget(self.info_widget)

    def show_preview(self, file_path: str) -> None:
        self._current_file = file_path
        if not os.path.isfile(file_path):
            self.clear_preview()
            return

        path = Path(file_path)
        file_type = classify_file(file_path)
        file_size = os.path.getsize(file_path)

        self.name_label.setText(path.name)
        self.size_label.setText(self._format_size(file_size))

        if file_type == "image":
            try:
                pixmap = QPixmap(file_path)
                if not pixmap.isNull():
                    scaled = pixmap.scaled(
                        280, 280,
                        Qt.AspectRatioMode.KeepAspectRatio,
                        Qt.TransformationMode.SmoothTransformation,
                    )
                    self.preview_label.setPixmap(scaled)
                    self.preview_label.setStyleSheet("""
                        QLabel {
                            background: transparent;
                            border: 1px solid #2a2a4a;
                            border-radius: 8px;
                        }
                    """)
                    return
            except Exception:
                pass

        if file_type == "video":
            icon = generate_type_icon("video", (120, 120))
            self.preview_label.setPixmap(icon)
            self.preview_label.setStyleSheet("""
                QLabel {
                    background: rgba(231, 76, 60, 0.1);
                    border: 1px solid #2a2a4a;
                    border-radius: 8px;
                }
            """)
            return

        icon = generate_type_icon(file_type, (120, 120))
        self.preview_label.setPixmap(icon)
        self.preview_label.setStyleSheet("""
            QLabel {
                background: rgba(26, 26, 46, 0.5);
                border: 1px solid #2a2a4a;
                border-radius: 8px;
            }
        """)

    def clear_preview(self) -> None:
        self._current_file = None
        self.preview_label.setText("No file selected")
        self.preview_label.setPixmap(QPixmap())
        self.preview_label.setStyleSheet("""
            QLabel {
                color: #555;
                font-size: 14px;
                background: transparent;
                border: 1px dashed #2a2a4a;
                border-radius: 8px;
            }
        """)
        self.name_label.setText("")
        self.size_label.setText("")

    def _format_size(self, size_bytes: int) -> str:
        if size_bytes >= 1024 * 1024:
            return f"{size_bytes / (1024*1024):.1f} MB"
        elif size_bytes >= 1024:
            return f"{size_bytes / 1024:.1f} KB"
        return f"{size_bytes} B"
