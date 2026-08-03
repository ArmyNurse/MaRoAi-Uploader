"""Drag & Drop widget for MAroUploadEr V1.

Provides a visual drop area that accepts files via drag and drop.
Supports images, videos, PDFs, archives, and all file types.
"""

from pathlib import Path
from typing import Callable, List

from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QColor, QDragEnterEvent, QDropEvent, QFont, QPainter, QPaintEvent, QPen
from PyQt6.QtWidgets import QLabel, QVBoxLayout, QWidget


class DragDropWidget(QWidget):
    """Drag and drop area widget for file selection."""

    files_dropped = pyqtSignal(list)

    def __init__(self, parent: QWidget = None) -> None:
        super().__init__(parent)
        self._drag_over = False
        self._pulse = 0.0
        self._pulse_dir = 1
        self._accepted_extensions: set = set()
        self._setup_ui()
        self.setAcceptDrops(True)
        self._pulse_timer = QTimer()
        self._pulse_timer.timeout.connect(self._animate_pulse)
        self._pulse_timer.start(30)

    def _setup_ui(self) -> None:
        self.setMinimumHeight(180)
        self.setStyleSheet("""
            DragDropWidget {
                background-color: rgba(13, 13, 13, 0.6);
                border: 2px dashed #2a2a4a;
                border-radius: 16px;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(12)

        self.icon_label = QLabel("📁")
        self.icon_label.setStyleSheet("font-size: 48px; background: transparent;")
        self.icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.text_label = QLabel("Drop files here")
        self.text_label.setStyleSheet("""
            QLabel {
                color: #7f8c8d;
                font-size: 16px;
                font-weight: 500;
                background: transparent;
            }
        """)
        self.text_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.hint_label = QLabel("or click Browse to select files")
        self.hint_label.setStyleSheet("""
            QLabel {
                color: #555;
                font-size: 12px;
                background: transparent;
            }
        """)
        self.hint_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.format_label = QLabel("Images · Videos · PDF · ZIP · All files")
        self.format_label.setStyleSheet("""
            QLabel {
                color: #3a3a5a;
                font-size: 11px;
                background: transparent;
            }
        """)
        self.format_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(self.icon_label)
        layout.addWidget(self.text_label)
        layout.addWidget(self.hint_label)
        layout.addWidget(self.format_label)

    def _animate_pulse(self) -> None:
        if self._drag_over:
            self._pulse += 0.02 * self._pulse_dir
            if self._pulse >= 1.0:
                self._pulse_dir = -1
            elif self._pulse <= 0.0:
                self._pulse_dir = 1
            self.update()

    def dragEnterEvent(self, event: QDragEnterEvent) -> None:
        if event.mimeData().hasUrls():
            self._drag_over = True
            event.acceptProposedAction()
            self.setStyleSheet("""
                DragDropWidget {
                    background-color: rgba(0, 212, 255, 0.08);
                    border: 2px solid #00d4ff;
                    border-radius: 16px;
                }
            """)
            self.text_label.setText("Release to add files")
            self.text_label.setStyleSheet("""
                QLabel { color: #00d4ff; font-size: 16px; font-weight: 500; background: transparent; }
            """)

    def dragLeaveEvent(self, event) -> None:
        self._drag_over = False
        self._reset_style()

    def dropEvent(self, event: QDropEvent) -> None:
        self._drag_over = False
        self._reset_style()
        files = []
        for url in event.mimeData().urls():
            if url.isLocalFile():
                path = url.toLocalFile()
                p = Path(path)
                if p.exists():
                    files.append(str(p))
        if files:
            self.files_dropped.emit(files)
        event.acceptProposedAction()

    def _reset_style(self) -> None:
        self.setStyleSheet("""
            DragDropWidget {
                background-color: rgba(13, 13, 13, 0.6);
                border: 2px dashed #2a2a4a;
                border-radius: 16px;
            }
        """)
        self.text_label.setText("Drop files here")
        self.text_label.setStyleSheet("""
            QLabel {
                color: #7f8c8d;
                font-size: 16px;
                font-weight: 500;
                background: transparent;
            }
        """)

    def paintEvent(self, event: QPaintEvent) -> None:
        super().paintEvent(event)
        if self._drag_over:
            painter = QPainter(self)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            alpha = int(50 + 80 * self._pulse)
            pen = QPen(QColor(0, 212, 255, alpha), 2)
            painter.setPen(pen)
            painter.drawRoundedRect(self.rect().adjusted(2, 2, -2, -2), 16, 16)
