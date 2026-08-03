#!/usr/bin/env python3
"""MAroUploadEr V1 - Professional File Uploader for ImageKit.

Created By Maru Faltas
A modern, lightweight desktop application for uploading files
to ImageKit.io and managing direct URLs.

Usage:
    python main.py

Requirements:
    PyQt6, requests, imagekitio, Pillow, openpyxl
"""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import QApplication

from core.logger import get_logger
from ui.main_window import MainWindow

logger = get_logger("main")


def setup_app() -> QApplication:
    """Initialize and configure the QApplication instance."""
    app = QApplication(sys.argv)
    app.setApplicationName("MAroUploadEr")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("MaruFaltas")

    # Set application-wide font
    font = QFont("Segoe UI", 10)
    font.setStyleStrategy(QFont.StyleStrategy.PreferAntialias)
    app.setFont(font)

    # Enable high DPI scaling
    app.setStyle("Fusion")

    # Load global stylesheet
    style_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "resources", "style.qss"
    )
    if os.path.isfile(style_path):
        try:
            with open(style_path, "r", encoding="utf-8") as f:
                app.setStyleSheet(f.read())
        except Exception as e:
            logger.warning(f"Could not load stylesheet: {e}")

    return app


def main() -> None:
    """Application entry point."""
    app = setup_app()

    logger.info("Starting MAroUploadEr V1")
    logger.info(f"Python version: {sys.version}")

    window = MainWindow()
    window.show()

    exit_code = app.exec()
    logger.info(f"Application exited with code {exit_code}")
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
