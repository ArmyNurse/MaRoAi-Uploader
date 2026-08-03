"""History widget for MAroUploadEr V1.

Displays upload history with search, sort, delete,
and URL copy/open functionality.
"""

from typing import Any, Dict, List, Optional

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from core.database import DatabaseManager


class HistoryWidget(QWidget):
    """Upload history viewer with search and management."""

    def __init__(self, parent: QWidget = None) -> None:
        super().__init__(parent)
        self.db = DatabaseManager()
        self._search_text = ""
        self._sort_col = "uploaded_at"
        self._sort_order = "DESC"
        self.setup_ui()

    def setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        # Header
        header = QLabel("Upload History")
        header.setStyleSheet("""
            QLabel {
                color: #00d4ff;
                font-size: 20px;
                font-weight: bold;
            }
        """)
        layout.addWidget(header)

        # Search bar
        search_bar = QWidget()
        search_bar.setStyleSheet("""
            QWidget {
                background-color: rgba(13, 13, 13, 0.8);
                border: 1px solid #1a1a2e;
                border-radius: 8px;
            }
        """)
        search_layout = QHBoxLayout(search_bar)
        search_layout.setContentsMargins(12, 8, 12, 8)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍 Search by filename, URL, or type...")
        self.search_input.setStyleSheet("""
            QLineEdit {
                background: #1a1a2e;
                color: #e0e0e0;
                border: 1px solid #2a2a4a;
                border-radius: 6px;
                padding: 6px 12px;
                font-size: 13px;
            }
            QLineEdit:focus { border-color: #00d4ff; }
        """)
        self.search_input.textChanged.connect(self._on_search)

        self.delete_all_btn = QPushButton("🗑 Clear All")
        self.delete_all_btn.setStyleSheet("""
            QPushButton {
                background: transparent; color: #e74c3c;
                border: 1px solid #e74c3c; border-radius: 6px;
                padding: 6px 12px;
            }
            QPushButton:hover { background: rgba(231, 76, 60, 0.15); }
        """)
        self.delete_all_btn.clicked.connect(self._delete_all)

        search_layout.addWidget(self.search_input, stretch=1)
        search_layout.addWidget(self.delete_all_btn)

        layout.addWidget(search_bar)

        # Table
        self.table = QTableWidget()
        self.table.setStyleSheet("""
            QTableWidget {
                background-color: #0d0d0d;
                border: 1px solid #1a1a2e;
                border-radius: 8px;
                gridline-color: #1a1a2e;
            }
            QTableWidget::item { padding: 6px; }
            QTableWidget::item:selected {
                background-color: #0f3460;
                color: #00d4ff;
            }
        """)

        headers = ["", "File Name", "Size", "Type", "Status", "Date", "URL"]
        self.table.setColumnCount(len(headers))
        self.table.setHorizontalHeaderLabels(headers)

        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)
        self.table.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)
        self.table.horizontalHeader().setSectionResizeMode(6, QHeaderView.ResizeMode.Stretch)

        self.table.setColumnWidth(0, 40)
        self.table.setColumnWidth(2, 90)
        self.table.setColumnWidth(3, 70)
        self.table.setColumnWidth(4, 90)
        self.table.setColumnWidth(5, 160)

        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.table.setShowGrid(False)
        self.table.setAlternatingRowColors(False)

        self.table.horizontalHeader().sectionClicked.connect(self._on_sort)

        layout.addWidget(self.table, stretch=1)

        # Action buttons
        actions = QWidget()
        actions.setStyleSheet("""
            QWidget {
                background-color: rgba(13, 13, 13, 0.8);
                border: 1px solid #1a1a2e;
                border-radius: 8px;
            }
        """)
        actions_layout = QHBoxLayout(actions)
        actions_layout.setContentsMargins(12, 8, 12, 8)
        actions_layout.setSpacing(8)

        self.copy_btn = QPushButton("📋 Copy Selected URLs")
        self.copy_btn.setStyleSheet("""
            QPushButton {
                background: transparent; color: #e0e0e0;
                border: 1px solid #2a2a4a; border-radius: 6px;
                padding: 6px 12px;
            }
            QPushButton:hover { border-color: #00d4ff; color: #00d4ff; }
        """)
        self.copy_btn.clicked.connect(self._copy_selected)

        self.open_btn = QPushButton("🔗 Open Selected")
        self.open_btn.setStyleSheet("""
            QPushButton {
                background: transparent; color: #e0e0e0;
                border: 1px solid #2a2a4a; border-radius: 6px;
                padding: 6px 12px;
            }
            QPushButton:hover { border-color: #2ecc71; color: #2ecc71; }
        """)
        self.open_btn.clicked.connect(self._open_selected)

        self.delete_btn = QPushButton("🗑 Delete Selected")
        self.delete_btn.setStyleSheet("""
            QPushButton {
                background: transparent; color: #e0e0e0;
                border: 1px solid #2a2a4a; border-radius: 6px;
                padding: 6px 12px;
            }
            QPushButton:hover { border-color: #e74c3c; color: #e74c3c; }
        """)
        self.delete_btn.clicked.connect(self._delete_selected)

        actions_layout.addWidget(self.copy_btn)
        actions_layout.addWidget(self.open_btn)
        actions_layout.addWidget(self.delete_btn)
        actions_layout.addStretch()

        layout.addWidget(actions)

    def refresh(self) -> None:
        self._load_data()

    def _load_data(self) -> None:
        records = self.db.get_records(
            search=self._search_text,
            sort_by=self._sort_col,
            sort_order=self._sort_order,
        )
        self.table.setRowCount(0)

        for record in records:
            row = self.table.rowCount()
            self.table.insertRow(row)

            # Checkbox
            check_item = QTableWidgetItem("")
            check_item.setFlags(Qt.ItemFlag.ItemIsUserCheckable | Qt.ItemFlag.ItemIsEnabled)
            check_item.setCheckState(Qt.CheckState.Unchecked)
            self.table.setItem(row, 0, check_item)

            # File Name
            name_item = QTableWidgetItem(record.get("file_name", ""))
            name_item.setFlags(name_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
            self.table.setItem(row, 1, name_item)

            # Size
            size = record.get("file_size", 0)
            size_text = self._format_size(size) if size else "-"
            size_item = QTableWidgetItem(size_text)
            size_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            size_item.setFlags(size_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
            self.table.setItem(row, 2, size_item)

            # Type
            type_item = QTableWidgetItem(record.get("file_type", "").upper())
            type_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            type_item.setFlags(type_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
            self.table.setItem(row, 3, type_item)

            # Status
            status = record.get("status", "")
            status_item = QTableWidgetItem(status.capitalize())
            status_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            status_item.setFlags(status_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
            status_item.setForeground(QColor(
                "#2ecc71" if status == "completed" else "#e74c3c"
            ))
            self.table.setItem(row, 4, status_item)

            # Date
            uploaded_at = record.get("uploaded_at", "")
            date_text = uploaded_at[:19] if uploaded_at else "-"
            date_item = QTableWidgetItem(date_text)
            date_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            date_item.setFlags(date_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
            self.table.setItem(row, 5, date_item)

            # URL
            url_item = QTableWidgetItem(record.get("direct_url", ""))
            url_item.setFlags(url_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
            self.table.setItem(row, 6, url_item)

            self.table.setRowHeight(row, 36)

    def _on_search(self, text: str) -> None:
        self._search_text = text
        self._load_data()

    def _on_sort(self, column: int) -> None:
        col_map = {1: "file_name", 2: "file_size", 3: "file_type",
                    4: "status", 5: "uploaded_at", 6: "direct_url"}
        sort_col = col_map.get(column, "uploaded_at")
        if sort_col == self._sort_col:
            self._sort_order = "ASC" if self._sort_order == "DESC" else "DESC"
        else:
            self._sort_col = sort_col
            self._sort_order = "DESC"
        self._load_data()

    def _get_selected_record_ids(self) -> List[int]:
        ids = []
        for row in range(self.table.rowCount()):
            item = self.table.item(row, 0)
            if item and item.checkState() == Qt.CheckState.Checked:
                ids.append(row)
        return ids

    def _copy_selected(self) -> None:
        urls = []
        for row in range(self.table.rowCount()):
            item = self.table.item(row, 0)
            if item and item.checkState() == Qt.CheckState.Checked:
                url = self.table.item(row, 6).text()
                if url:
                    urls.append(url)
        if urls:
            QApplication.clipboard().setText("\n".join(urls))

    def _open_selected(self) -> None:
        import webbrowser
        for row in range(self.table.rowCount()):
            item = self.table.item(row, 0)
            if item and item.checkState() == Qt.CheckState.Checked:
                url = self.table.item(row, 6).text()
                if url:
                    webbrowser.open(url)

    def _delete_selected(self) -> None:
        rows = reversed(sorted(self._get_selected_record_ids()))
        for row in rows:
            self.table.removeRow(row)

    def _delete_all(self) -> None:
        self.db.delete_all()
        self.table.setRowCount(0)

    def _format_size(self, size_bytes: int) -> str:
        if size_bytes >= 1024 * 1024:
            return f"{size_bytes / (1024*1024):.1f} MB"
        elif size_bytes >= 1024:
            return f"{size_bytes / 1024:.1f} KB"
        return f"{size_bytes} B"
