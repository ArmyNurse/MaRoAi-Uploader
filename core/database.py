"""SQLite database manager for MAroUploadEr V1.

Handles all database operations including history tracking,
search, sorting, and deletion of upload records.
"""

import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


class DatabaseManager:
    """Manages SQLite database for upload history."""

    _instance: Optional["DatabaseManager"] = None
    _db_path: Path
    _connection: Optional[sqlite3.Connection] = None

    def __new__(cls) -> "DatabaseManager":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self) -> None:
        if hasattr(self, "_initialized") and self._initialized:
            return
        self._initialized = True
        db_dir = Path(__file__).resolve().parent.parent / "settings"
        db_dir.mkdir(parents=True, exist_ok=True)
        self._db_path = db_dir / "history.db"
        self._connect()
        self._create_tables()

    def _connect(self) -> None:
        self._connection = sqlite3.connect(
            str(self._db_path), check_same_thread=False
        )
        self._connection.row_factory = sqlite3.Row
        self._connection.execute("PRAGMA journal_mode=WAL")
        self._connection.execute("PRAGMA foreign_keys=ON")

    def _create_tables(self) -> None:
        cursor = self._connection.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS upload_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                file_name TEXT NOT NULL,
                file_size INTEGER DEFAULT 0,
                file_type TEXT DEFAULT '',
                direct_url TEXT DEFAULT '',
                thumbnail_url TEXT DEFAULT '',
                file_path TEXT DEFAULT '',
                status TEXT DEFAULT 'pending',
                uploaded_at TEXT DEFAULT '',
                folder TEXT DEFAULT ''
            )
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_history_status
            ON upload_history(status)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_history_date
            ON upload_history(uploaded_at)
        """)
        self._connection.commit()

    def add_record(
        self,
        file_name: str,
        file_size: int = 0,
        file_type: str = "",
        direct_url: str = "",
        thumbnail_url: str = "",
        file_path: str = "",
        status: str = "completed",
        folder: str = "",
    ) -> int:
        cursor = self._connection.cursor()
        cursor.execute(
            """INSERT INTO upload_history
               (file_name, file_size, file_type, direct_url,
                thumbnail_url, file_path, status, uploaded_at, folder)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                file_name,
                file_size,
                file_type,
                direct_url,
                thumbnail_url,
                file_path,
                status,
                datetime.now().isoformat(),
                folder,
            ),
        )
        self._connection.commit()
        return cursor.lastrowid

    def get_records(
        self,
        search: str = "",
        sort_by: str = "uploaded_at",
        sort_order: str = "DESC",
        limit: int = 1000,
        offset: int = 0,
    ) -> List[Dict[str, Any]]:
        allowed_sort = {
            "file_name", "file_size", "file_type", "status",
            "uploaded_at", "direct_url"
        }
        if sort_by not in allowed_sort:
            sort_by = "uploaded_at"
        if sort_order.upper() not in ("ASC", "DESC"):
            sort_order = "DESC"

        query = "SELECT * FROM upload_history"
        params: List[Any] = []

        if search:
            query += """ WHERE file_name LIKE ? OR
                         direct_url LIKE ? OR
                         file_type LIKE ?"""
            like = f"%{search}%"
            params.extend([like, like, like])

        query += f" ORDER BY {sort_by} {sort_order} LIMIT ? OFFSET ?"
        params.extend([limit, offset])

        cursor = self._connection.cursor()
        cursor.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]

    def get_record_count(self, search: str = "") -> int:
        query = "SELECT COUNT(*) FROM upload_history"
        params: List[Any] = []
        if search:
            query += """ WHERE file_name LIKE ? OR
                         direct_url LIKE ? OR
                         file_type LIKE ?"""
            like = f"%{search}%"
            params.extend([like, like, like])
        cursor = self._connection.cursor()
        cursor.execute(query, params)
        return cursor.fetchone()[0]

    def delete_record(self, record_id: int) -> bool:
        cursor = self._connection.cursor()
        cursor.execute(
            "DELETE FROM upload_history WHERE id = ?", (record_id,)
        )
        self._connection.commit()
        return cursor.rowcount > 0

    def delete_all(self) -> int:
        cursor = self._connection.cursor()
        cursor.execute("DELETE FROM upload_history")
        self._connection.commit()
        return cursor.rowcount

    def get_record_by_id(self, record_id: int) -> Optional[Dict[str, Any]]:
        cursor = self._connection.cursor()
        cursor.execute(
            "SELECT * FROM upload_history WHERE id = ?", (record_id,)
        )
        row = cursor.fetchone()
        return dict(row) if row else None

    def get_all_urls(self) -> List[str]:
        cursor = self._connection.cursor()
        cursor.execute(
            "SELECT direct_url FROM upload_history WHERE direct_url != ''"
        )
        return [row[0] for row in cursor.fetchall()]

    def close(self) -> None:
        if self._connection:
            self._connection.close()
            self._connection = None
