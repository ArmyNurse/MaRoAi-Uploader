"""Logging configuration for MAroUploadEr V1.

Provides a centralized logging system that writes to both
file and console with formatted output.
"""

import logging
import sys
from pathlib import Path
from typing import Optional


class LoggerManager:
    """Manages application logging with file and console handlers."""

    _instance: Optional["LoggerManager"] = None
    _logger: logging.Logger

    def __new__(cls) -> "LoggerManager":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self) -> None:
        if hasattr(self, "_initialized") and self._initialized:
            return
        self._initialized = True
        self._logger = logging.getLogger("MAroUploadEr")
        self._logger.setLevel(logging.DEBUG)
        self._setup_handlers()

    def _setup_handlers(self) -> None:
        if self._logger.handlers:
            return

        log_dir = Path(__file__).resolve().parent.parent / "logs"
        log_dir.mkdir(parents=True, exist_ok=True)
        log_file = log_dir / "app.log"

        file_handler = logging.FileHandler(
            log_file, encoding="utf-8", mode="a"
        )
        file_handler.setLevel(logging.DEBUG)
        file_format = logging.Formatter(
            "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        file_handler.setFormatter(file_format)

        stream_handler = logging.StreamHandler(sys.stdout)
        stream_handler.setLevel(logging.INFO)
        stream_format = logging.Formatter(
            "%(asctime)s | %(levelname)-8s | %(message)s",
            datefmt="%H:%M:%S",
        )
        stream_handler.setFormatter(stream_format)

        self._logger.addHandler(file_handler)
        self._logger.addHandler(stream_handler)

    @property
    def logger(self) -> logging.Logger:
        return self._logger


def get_logger(name: Optional[str] = None) -> logging.Logger:
    if name:
        return LoggerManager().logger.getChild(name)
    return LoggerManager().logger
