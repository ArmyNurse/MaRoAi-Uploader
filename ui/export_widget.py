"""Export widget for MAroUploadEr V1.

Exports upload history to Excel, CSV, JSON, and TXT formats.
Uses openpyxl for Excel export.
"""

import csv
import json
from pathlib import Path
from typing import Any, Dict, List

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QApplication,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from core.database import DatabaseManager
from core.logger import get_logger

logger = get_logger("export_widget")


class ExportWidget(QWidget):
    """Export history data to various formats."""

    def __init__(self, parent: QWidget = None) -> None:
        super().__init__(parent)
        self.db = DatabaseManager()
        self.setup_ui()

    def setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(16)

        header = QLabel("Export Upload History")
        header.setStyleSheet("""
            QLabel {
                color: #00d4ff;
                font-size: 20px;
                font-weight: bold;
            }
        """)
        layout.addWidget(header)

        desc = QLabel(
            "Export all upload history records to a file.\n"
            "Choose from Excel (.xlsx), CSV (.csv), JSON (.json), or TXT (.txt)."
        )
        desc.setStyleSheet("color: #7f8c8d; font-size: 13px;")
        desc.setWordWrap(True)
        layout.addWidget(desc)

        # Export buttons container
        container = QWidget()
        container.setStyleSheet("""
            QWidget {
                background-color: rgba(13, 13, 13, 0.8);
                border: 1px solid #1a1a2e;
                border-radius: 12px;
            }
        """)
        btn_layout = QVBoxLayout(container)
        btn_layout.setContentsMargins(24, 24, 24, 24)
        btn_layout.setSpacing(16)

        self.excel_btn = QPushButton("📊 Export to Excel (.xlsx)")
        self.excel_btn.setStyleSheet("""
            QPushButton {
                background: #1a1a2e; color: #2ecc71;
                border: 1px solid #2ecc71; border-radius: 8px;
                padding: 14px 24px; font-size: 14px; font-weight: bold;
                text-align: left;
            }
            QPushButton:hover { background: rgba(46, 204, 113, 0.1); }
        """)
        self.excel_btn.clicked.connect(lambda: self._export("xlsx"))

        self.csv_btn = QPushButton("📄 Export to CSV (.csv)")
        self.csv_btn.setStyleSheet("""
            QPushButton {
                background: #1a1a2e; color: #3498db;
                border: 1px solid #3498db; border-radius: 8px;
                padding: 14px 24px; font-size: 14px; font-weight: bold;
                text-align: left;
            }
            QPushButton:hover { background: rgba(52, 152, 219, 0.1); }
        """)
        self.csv_btn.clicked.connect(lambda: self._export("csv"))

        self.json_btn = QPushButton("📋 Export to JSON (.json)")
        self.json_btn.setStyleSheet("""
            QPushButton {
                background: #1a1a2e; color: #f39c12;
                border: 1px solid #f39c12; border-radius: 8px;
                padding: 14px 24px; font-size: 14px; font-weight: bold;
                text-align: left;
            }
            QPushButton:hover { background: rgba(243, 156, 18, 0.1); }
        """)
        self.json_btn.clicked.connect(lambda: self._export("json"))

        self.txt_btn = QPushButton("📝 Export to TXT (.txt)")
        self.txt_btn.setStyleSheet("""
            QPushButton {
                background: #1a1a2e; color: #9b59b6;
                border: 1px solid #9b59b6; border-radius: 8px;
                padding: 14px 24px; font-size: 14px; font-weight: bold;
                text-align: left;
            }
            QPushButton:hover { background: rgba(155, 89, 182, 0.1); }
        """)
        self.txt_btn.clicked.connect(lambda: self._export("txt"))

        btn_layout.addWidget(self.excel_btn)
        btn_layout.addWidget(self.csv_btn)
        btn_layout.addWidget(self.json_btn)
        btn_layout.addWidget(self.txt_btn)

        layout.addWidget(container, stretch=1)

        # Stats
        stats = QLabel("No data loaded yet")
        stats.setStyleSheet("color: #555; font-size: 12px;")
        stats.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(stats)

    def refresh(self) -> None:
        count = self.db.get_record_count()
        pass

    def _export(self, fmt: str) -> None:
        records = self.db.get_records()
        if not records:
            QMessageBox.information(
                self, "Export",
                "No records to export. Upload some files first."
            )
            return

        ext_map = {
            "xlsx": "Excel Files (*.xlsx)",
            "csv": "CSV Files (*.csv)",
            "json": "JSON Files (*.json)",
            "txt": "Text Files (*.txt)",
        }

        file_path, _ = QFileDialog.getSaveFileName(
            self, f"Export as {fmt.upper()}",
            str(Path.home() / f"exports.{fmt}"),
            ext_map.get(fmt, "All Files (*)"),
        )

        if not file_path:
            return

        try:
            if fmt == "xlsx":
                self._export_xlsx(file_path, records)
            elif fmt == "csv":
                self._export_csv(file_path, records)
            elif fmt == "json":
                self._export_json(file_path, records)
            elif fmt == "txt":
                self._export_txt(file_path, records)

            QMessageBox.information(
                self, "Export Successful",
                f"Exported {len(records)} records to:\n{file_path}"
            )
            logger.info(f"Exported {len(records)} records to {file_path}")
        except Exception as e:
            logger.error(f"Export failed: {e}")
            QMessageBox.critical(
                self, "Export Failed",
                f"Failed to export: {e}"
            )

    def _export_xlsx(self, file_path: str, records: List[Dict[str, Any]]) -> None:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill, Alignment

        wb = Workbook()
        ws = wb.active
        ws.title = "Upload History"

        headers = ["File Name", "Size (bytes)", "Type", "Status", "Upload Date", "URL"]
        header_font = Font(bold=True, color="00d4ff")
        header_fill = PatternFill(start_color="1a1a2e", end_color="1a1a2e", fill_type="solid")

        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal="center")

        for row, record in enumerate(records, 2):
            ws.cell(row=row, column=1, value=record.get("file_name", ""))
            ws.cell(row=row, column=2, value=record.get("file_size", 0))
            ws.cell(row=row, column=3, value=record.get("file_type", ""))
            ws.cell(row=row, column=4, value=record.get("status", ""))
            ws.cell(row=row, column=5, value=record.get("uploaded_at", ""))
            ws.cell(row=row, column=6, value=record.get("direct_url", ""))

        ws.column_dimensions["A"].width = 30
        ws.column_dimensions["B"].width = 15
        ws.column_dimensions["C"].width = 10
        ws.column_dimensions["D"].width = 12
        ws.column_dimensions["E"].width = 22
        ws.column_dimensions["F"].width = 50

        wb.save(file_path)

    def _export_csv(self, file_path: str, records: List[Dict[str, Any]]) -> None:
        with open(file_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["File Name", "Size (bytes)", "Type", "Status", "Upload Date", "URL"])
            for record in records:
                writer.writerow([
                    record.get("file_name", ""),
                    record.get("file_size", 0),
                    record.get("file_type", ""),
                    record.get("status", ""),
                    record.get("uploaded_at", ""),
                    record.get("direct_url", ""),
                ])

    def _export_json(self, file_path: str, records: List[Dict[str, Any]]) -> None:
        export_data = []
        for record in records:
            export_data.append({
                "file_name": record.get("file_name", ""),
                "file_size": record.get("file_size", 0),
                "file_type": record.get("file_type", ""),
                "status": record.get("status", ""),
                "uploaded_at": record.get("uploaded_at", ""),
                "direct_url": record.get("direct_url", ""),
                "thumbnail_url": record.get("thumbnail_url", ""),
            })

        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(export_data, f, indent=2, ensure_ascii=False)

    def _export_txt(self, file_path: str, records: List[Dict[str, Any]]) -> None:
        with open(file_path, "w", encoding="utf-8") as f:
            f.write("=" * 80 + "\n")
            f.write("MAroUploadEr V1 - Upload History Export\n")
            f.write(f"Generated: {__import__('datetime').datetime.now().isoformat()}\n")
            f.write(f"Total Records: {len(records)}\n")
            f.write("=" * 80 + "\n\n")

            for i, record in enumerate(records, 1):
                f.write(f"Record #{i}\n")
                f.write(f"  File Name  : {record.get('file_name', '')}\n")
                f.write(f"  Size       : {record.get('file_size', 0)} bytes\n")
                f.write(f"  Type       : {record.get('file_type', '')}\n")
                f.write(f"  Status     : {record.get('status', '')}\n")
                f.write(f"  Date       : {record.get('uploaded_at', '')}\n")
                f.write(f"  URL        : {record.get('direct_url', '')}\n")
                f.write("-" * 40 + "\n")
