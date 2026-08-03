"""Upload manager for MAroUploadEr V1.

Manages concurrent file uploads using a thread pool queue system.
Provides real-time progress reporting, automatic retry, and
non-blocking UI interaction.
"""

import os
import threading
import time
from collections import deque
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

import requests
from PyQt6.QtCore import QObject, pyqtSignal

from api.imagekit_client import ImageKitClient
from core.config import ConfigManager
from core.database import DatabaseManager
from core.logger import get_logger

logger = get_logger("upload_manager")


class UploadStatus(Enum):
    PENDING = "pending"
    UPLOADING = "uploading"
    UPLOADED = "uploaded"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class UploadItem:
    file_path: str
    file_name: str = ""
    file_size: int = 0
    file_type: str = ""
    status: UploadStatus = UploadStatus.PENDING
    progress: float = 0.0
    url: str = ""
    thumbnail_url: str = ""
    file_id: str = ""
    error: str = ""
    retry_count: int = 0
    db_id: int = 0


class UploadSignals(QObject):
    progress_updated = pyqtSignal(int, float)
    status_changed = pyqtSignal(int, str)
    url_updated = pyqtSignal(int, str)
    item_completed = pyqtSignal(int)
    all_completed = pyqtSignal()
    upload_error = pyqtSignal(int, str)
    overall_progress = pyqtSignal(float, int, int, int, int)
    speed_updated = pyqtSignal(float, str)
    connection_error = pyqtSignal(str)


class UploadManager(QObject):
    """Manages upload queue with concurrent thread execution."""

    def __init__(self) -> None:
        super().__init__()
        self.config = ConfigManager()
        self.db = DatabaseManager()
        self.signals = UploadSignals()
        self.client: Optional[ImageKitClient] = None
        self._queue: deque = deque()
        self._active: Dict[int, threading.Thread] = {}
        self._items: Dict[int, UploadItem] = {}
        self._item_id_counter = 0
        self._lock = threading.Lock()
        self._running = False
        self._cancelled: set = set()
        self._start_time: float = 0.0
        self._total_uploaded = 0
        self._total_bytes = 0
        self._uploaded_bytes = 0
        self._semaphore: Optional[threading.Semaphore] = None

    def _init_client(self) -> None:
        self.client = ImageKitClient(
            public_key=self.config.public_key,
            private_key=self.config.private_key,
            url_endpoint=self.config.url_endpoint,
        )

    def add_file(self, file_path: str) -> int:
        if not os.path.isfile(file_path):
            return -1
        with self._lock:
            self._item_id_counter += 1
            item_id = self._item_id_counter
            path = Path(file_path)
            item = UploadItem(
                file_path=file_path,
                file_name=path.name,
                file_size=os.path.getsize(file_path),
                file_type=path.suffix.lower(),
            )
            self._items[item_id] = item
            self._queue.append(item_id)
            self._total_bytes += item.file_size
        return item_id

    def add_files(self, file_paths: List[str]) -> List[int]:
        ids = []
        for fp in file_paths:
            item_id = self.add_file(fp)
            if item_id > 0:
                ids.append(item_id)
        return ids

    def add_folder(self, folder_path: str) -> List[int]:
        ids = []
        if not os.path.isdir(folder_path):
            return ids
        for root, _, files in os.walk(folder_path):
            for fname in files:
                fpath = os.path.join(root, fname)
                item_id = self.add_file(fpath)
                if item_id > 0:
                    ids.append(item_id)
        return ids

    def remove_item(self, item_id: int) -> bool:
        with self._lock:
            if item_id in self._items:
                if item_id in self._active:
                    self._cancelled.add(item_id)
                del self._items[item_id]
                if item_id in self._queue:
                    self._queue.remove(item_id)
                return True
        return False

    def clear_all(self) -> None:
        with self._lock:
            for item_id in list(self._active.keys()):
                self._cancelled.add(item_id)
            self._queue.clear()
            self._items.clear()
            self._total_bytes = 0
            self._uploaded_bytes = 0

    def get_item(self, item_id: int) -> Optional[UploadItem]:
        with self._lock:
            return self._items.get(item_id)

    def get_items(self) -> List[UploadItem]:
        with self._lock:
            return list(self._items.values())

    def get_pending_count(self) -> int:
        return len(self._queue)

    def start_upload(self) -> None:
        if self._running:
            return
        if not self.client:
            self._init_client()
        if not self.client or not self.client.is_configured():
            self.signals.connection_error.emit(
                "ImageKit not configured. Go to Settings and enter your API keys."
            )
            logger.error("Upload blocked: client not configured")
            return

        self._running = True
        self._start_time = time.time()
        self._total_uploaded = 0
        self._uploaded_bytes = 0
        self._total_bytes = sum(
            item.file_size for item in self._items.values()
            if item.status not in (UploadStatus.UPLOADED, UploadStatus.CANCELLED)
        )

        thread_count = max(1, self.config.threads)
        self._semaphore = threading.Semaphore(thread_count)
        self._process_queue()

    def _process_queue(self) -> None:
        threading.Thread(target=self._queue_worker, daemon=True).start()

    def _queue_worker(self) -> None:
        while True:
            item_id = None
            with self._lock:
                if not self._queue:
                    remaining_active = len(self._active)
                    if remaining_active == 0:
                        self._running = False
                        self.signals.all_completed.emit()
                        return
                else:
                    item_id = self._queue.popleft()
                    if item_id in self._cancelled:
                        self._cancelled.discard(item_id)
                        continue
                    self._active[item_id] = threading.Thread(
                        target=self._upload_worker, args=(item_id,)
                    )
                    self._active[item_id].daemon = True
                    self._active[item_id].start()

            if item_id is not None:
                self._semaphore.acquire()
            else:
                time.sleep(0.1)

    def _upload_worker(self, item_id: int) -> None:
        try:
            self._do_upload(item_id)
        finally:
            self._semaphore.release()
            with self._lock:
                self._active.pop(item_id, None)
            self._process_queue()

    def _do_upload(self, item_id: int) -> None:
        item = self.get_item(item_id)
        if not item:
            return

        if item_id in self._cancelled:
            self._cancelled.discard(item_id)
            item.status = UploadStatus.CANCELLED
            return

        item.status = UploadStatus.UPLOADING
        item.progress = 0.0
        self.signals.status_changed.emit(item_id, "uploading")
        self.signals.progress_updated.emit(item_id, 0.0)

        max_retries = self.config.retry_attempts
        timeout = max(30, self.config.timeout)
        folder = self.config.folder
        is_private = self.config.is_private

        for attempt in range(max_retries + 1):
            if item_id in self._cancelled:
                self._cancelled.discard(item_id)
                item.status = UploadStatus.CANCELLED
                self.signals.status_changed.emit(item_id, "cancelled")
                self._emit_overall()
                return

            try:
                if item.file_size > 0:
                    item.progress = 0.2
                    self.signals.progress_updated.emit(item_id, 0.2)

                result = self.client.upload_file(
                    file_path=item.file_path,
                    file_name=item.file_name,
                    folder=folder,
                    is_private=is_private,
                    timeout=timeout,
                )

                if result["success"]:
                    item.progress = 1.0
                    item.status = UploadStatus.UPLOADED
                    item.url = result["url"]
                    item.thumbnail_url = result["thumbnail_url"]
                    item.file_id = result["file_id"]

                    self.signals.progress_updated.emit(item_id, 1.0)
                    self.signals.status_changed.emit(item_id, "uploaded")
                    self.signals.url_updated.emit(item_id, item.url)
                    self.signals.item_completed.emit(item_id)

                    self._uploaded_bytes += item.file_size
                    self._total_uploaded += 1

                    self.db.add_record(
                        file_name=item.file_name,
                        file_size=item.file_size,
                        file_type=item.file_type,
                        direct_url=item.url,
                        thumbnail_url=item.thumbnail_url,
                        file_path=item.file_path,
                        status="completed",
                        folder=folder,
                    )

                    self._emit_overall()
                    return

                error_msg = result.get("error", "Unknown error")
                if attempt < max_retries:
                    time.sleep(self.config.retry_delay)
                    continue

                item.status = UploadStatus.FAILED
                item.error = error_msg
                self.signals.upload_error.emit(item_id, error_msg)
                self.signals.status_changed.emit(item_id, "failed")
                self.signals.item_completed.emit(item_id)

                self.db.add_record(
                    file_name=item.file_name,
                    file_size=item.file_size,
                    file_type=item.file_type,
                    file_path=item.file_path,
                    status="failed",
                    folder=folder,
                )

                self._emit_overall()
                return

            except requests.exceptions.Timeout:
                if attempt < max_retries:
                    time.sleep(self.config.retry_delay)
                    continue
                item.status = UploadStatus.FAILED
                item.error = "Request timed out"
                self.signals.upload_error.emit(item_id, "Request timed out")
                self.signals.status_changed.emit(item_id, "failed")
                self.signals.item_completed.emit(item_id)
                self._emit_overall()
                return

            except requests.exceptions.ConnectionError as e:
                err_str = f"Connection error: {str(e)[:60]}"
                if attempt < max_retries:
                    time.sleep(self.config.retry_delay)
                    continue
                item.status = UploadStatus.FAILED
                item.error = err_str
                self.signals.upload_error.emit(item_id, err_str)
                self.signals.status_changed.emit(item_id, "failed")
                self.signals.item_completed.emit(item_id)
                self._emit_overall()
                return

            except Exception as e:
                err_str = str(e)
                if attempt < max_retries:
                    time.sleep(self.config.retry_delay)
                    continue
                item.status = UploadStatus.FAILED
                item.error = err_str
                self.signals.upload_error.emit(item_id, err_str)
                self.signals.status_changed.emit(item_id, "failed")
                self.signals.item_completed.emit(item_id)
                self._emit_overall()
                return

    def _emit_overall(self) -> None:
        total = len(self._items)
        uploaded = sum(
            1 for it in self._items.values()
            if it.status == UploadStatus.UPLOADED
        )
        failed = sum(
            1 for it in self._items.values()
            if it.status == UploadStatus.FAILED
        )
        pending = sum(
            1 for it in self._items.values()
            if it.status == UploadStatus.PENDING
        )

        elapsed = time.time() - self._start_time
        if elapsed > 0 and self._uploaded_bytes > 0:
            speed_bps = self._uploaded_bytes / elapsed
            speed_str = self._format_speed(speed_bps)
        else:
            speed_bps = 0
            speed_str = "0 B/s"

        progress = 0.0
        if self._total_bytes > 0:
            progress = min(1.0, self._uploaded_bytes / self._total_bytes)

        self.signals.overall_progress.emit(
            progress, uploaded, failed, total, pending
        )
        self.signals.speed_updated.emit(speed_bps, speed_str)

    def _format_speed(self, bytes_per_sec: float) -> str:
        if bytes_per_sec >= 1024 * 1024:
            return f"{bytes_per_sec / (1024*1024):.1f} MB/s"
        elif bytes_per_sec >= 1024:
            return f"{bytes_per_sec / 1024:.1f} KB/s"
        return f"{bytes_per_sec:.0f} B/s"

    def retry_item(self, item_id: int) -> None:
        item = self.get_item(item_id)
        if not item:
            return
        if item.status in (UploadStatus.FAILED, UploadStatus.CANCELLED):
            item.status = UploadStatus.PENDING
            item.progress = 0.0
            item.error = ""
            self._queue.append(item_id)
            if not self._running:
                self.start_upload()
            else:
                self._process_queue()

    def retry_all_failed(self) -> None:
        added = False
        for item_id, item in list(self._items.items()):
            if item.status in (UploadStatus.FAILED, UploadStatus.CANCELLED):
                item.status = UploadStatus.PENDING
                item.progress = 0.0
                item.error = ""
                self._queue.append(item_id)
                added = True
        if added:
            if not self._running:
                self.start_upload()
            else:
                self._process_queue()

    def cancel_item(self, item_id: int) -> None:
        with self._lock:
            self._cancelled.add(item_id)

    def cancel_all(self) -> None:
        with self._lock:
            for item_id in list(self._items.keys()):
                self._cancelled.add(item_id)
            self._queue.clear()

    def stop(self) -> None:
        self.cancel_all()
        self._running = False
