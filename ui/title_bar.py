"""Custom title bar for MAroUploadEr V1.

Provides a frameless window with custom minimize, maximize/restore,
and close buttons. Includes application title display and
draggable title bar area.
"""

from PyQt6.QtCore import Qt, QPoint, QSize, pyqtSignal
from PyQt6.QtGui import QColor, QIcon, QLinearGradient, QPaintEvent, QPainter, QPen
from PyQt6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)


class TitleBarButton(QPushButton):
    """Custom button for title bar with hover effects."""

    def __init__(
        self, text: str = "", icon: str = "", color: str = "#e0e0e0",
        hover_color: str = "#00d4ff"
    ) -> None:
        super().__init__()
        self._normal_color = color
        self._hover_color = hover_color
        self.setFixedSize(32, 24)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setText(text)
        self.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                color: {color};
                border: none;
                border-radius: 6px;
                font-size: 14px;
                font-weight: bold;
                padding: 2px 6px;
            }}
            QPushButton:hover {{
                background: rgba(0, 212, 255, 0.15);
                color: {hover_color};
            }}
            QPushButton:pressed {{
                background: rgba(0, 212, 255, 0.25);
            }}
        """)


class TitleBar(QWidget):
    """Custom title bar widget with window control buttons."""

    minimize_clicked = pyqtSignal()
    maximize_clicked = pyqtSignal()
    close_clicked = pyqtSignal()

    def __init__(self, parent: QWidget = None) -> None:
        super().__init__(parent)
        self._parent = parent
        self._drag_position: QPoint = QPoint()
        self._dragging = False
        self._maximized = False
        self.setFixedHeight(40)
        self.setup_ui()

    def setup_ui(self) -> None:
        self.setStyleSheet("""
            TitleBar {
                background-color: #0d0d0d;
                border-bottom: 1px solid #1a1a2e;
                border-top-left-radius: 12px;
                border-top-right-radius: 12px;
            }
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 0, 8, 0)
        layout.setSpacing(4)

        title_layout = QVBoxLayout()
        title_layout.setSpacing(0)

        self.title_label = QLabel("MAroUploadEr V1")
        self.title_label.setStyleSheet("""
            QLabel {
                color: #00d4ff;
                font-size: 14px;
                font-weight: bold;
                background: transparent;
            }
        """)

        self.subtitle_label = QLabel("Created By Maru Faltas")
        self.subtitle_label.setStyleSheet("""
            QLabel {
                color: #7f8c8d;
                font-size: 9px;
                background: transparent;
            }
        """)

        title_layout.addWidget(self.title_label)
        title_layout.addWidget(self.subtitle_label)

        layout.addLayout(title_layout)
        layout.addStretch()

        self.minimize_btn = TitleBarButton(
            text="─", color="#e0e0e0", hover_color="#f1c40f"
        )
        self.minimize_btn.clicked.connect(self.minimize_clicked.emit)

        self.maximize_btn = TitleBarButton(
            text="□", color="#e0e0e0", hover_color="#2ecc71"
        )
        self.maximize_btn.clicked.connect(self._on_maximize)

        self.close_btn = TitleBarButton(
            text="✕", color="#e0e0e0", hover_color="#e74c3c"
        )
        self.close_btn.clicked.connect(self.close_clicked.emit)

        layout.addWidget(self.minimize_btn)
        layout.addWidget(self.maximize_btn)
        layout.addWidget(self.close_btn)

    def _on_maximize(self) -> None:
        self._maximized = not self._maximized
        self.maximize_btn.setText("❐" if not self._maximized else "□")
        self.maximize_clicked.emit()

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._dragging = True
            self._drag_position = event.globalPosition().toPoint()
            event.accept()

    def mouseMoveEvent(self, event) -> None:
        if self._dragging and self._parent:
            if self._maximized:
                self._maximized = False
                self.maximize_btn.setText("□")
                self.maximize_clicked.emit()
            delta = event.globalPosition().toPoint() - self._drag_position
            self._parent.move(self._parent.pos() + delta)
            self._drag_position = event.globalPosition().toPoint()
            event.accept()

    def mouseReleaseEvent(self, event) -> None:
        self._dragging = False
        event.accept()

    def set_maximized_state(self, maximized: bool) -> None:
        self._maximized = maximized
        self.maximize_btn.setText("❐" if not maximized else "□")
