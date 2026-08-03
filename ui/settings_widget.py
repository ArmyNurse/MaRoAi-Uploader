"""Settings widget for MAroUploadEr V1.

Configuration interface for ImageKit API credentials,
upload preferences, thread count, timeout, and more.
"""

from typing import Optional, Tuple

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from api.imagekit_client import ImageKitClient
from core.config import ConfigManager
from core.logger import get_logger

logger = get_logger("settings_widget")


class SettingsWidget(QWidget):
    """Application settings interface."""

    settings_saved = pyqtSignal()

    def __init__(self, parent: QWidget = None) -> None:
        super().__init__(parent)
        self.config = ConfigManager()
        self.setup_ui()
        self._load_settings()

    def setup_ui(self) -> None:
        scroll = QVBoxLayout(self)
        scroll.setContentsMargins(16, 16, 16, 16)
        scroll.setSpacing(16)

        header = QLabel("Settings")
        header.setStyleSheet("""
            QLabel {
                color: #00d4ff;
                font-size: 20px;
                font-weight: bold;
            }
        """)
        scroll.addWidget(header)

        # ImageKit Settings
        ik_group = QGroupBox("ImageKit Configuration")
        ik_group.setStyleSheet("""
            QGroupBox {
                background-color: rgba(13, 13, 13, 0.8);
                border: 1px solid #1a1a2e;
                border-radius: 12px;
                margin-top: 16px;
                padding: 20px 16px 16px 16px;
                font-weight: bold;
                color: #00d4ff;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                padding: 0 8px;
                color: #00d4ff;
            }
        """)

        ik_layout = QFormLayout(ik_group)
        ik_layout.setSpacing(12)
        ik_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight)

        self.public_key_input = QLineEdit()
        self.public_key_input.setPlaceholderText("Enter your ImageKit Public Key")
        self.public_key_input.setEchoMode(QLineEdit.EchoMode.Password)
        ik_layout.addRow("Public Key:", self.public_key_input)

        self.private_key_input = QLineEdit()
        self.private_key_input.setPlaceholderText("Enter your ImageKit Private Key")
        self.private_key_input.setEchoMode(QLineEdit.EchoMode.Password)
        ik_layout.addRow("Private Key:", self.private_key_input)

        self.url_endpoint_input = QLineEdit()
        self.url_endpoint_input.setPlaceholderText("https://ik.imagekit.io/your_endpoint")
        ik_layout.addRow("URL Endpoint:", self.url_endpoint_input)

        self.folder_input = QLineEdit()
        self.folder_input.setPlaceholderText("e.g., uploads/images")
        ik_layout.addRow("Folder Name:", self.folder_input)

        self.is_private_check = QCheckBox("Make uploaded files private")
        self.is_private_check.setStyleSheet("color: #e0e0e0;")
        ik_layout.addRow("Privacy:", self.is_private_check)

        scroll.addWidget(ik_group)

        # Upload Settings
        up_group = QGroupBox("Upload Preferences")
        up_group.setStyleSheet("""
            QGroupBox {
                background-color: rgba(13, 13, 13, 0.8);
                border: 1px solid #1a1a2e;
                border-radius: 12px;
                margin-top: 16px;
                padding: 20px 16px 16px 16px;
                font-weight: bold;
                color: #00d4ff;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                padding: 0 8px;
                color: #00d4ff;
            }
        """)

        up_layout = QFormLayout(up_group)
        up_layout.setSpacing(12)
        up_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight)

        self.threads_spin = QSpinBox()
        self.threads_spin.setMinimum(1)
        self.threads_spin.setMaximum(16)
        self.threads_spin.setValue(3)
        self.threads_spin.setStyleSheet("""
            QSpinBox {
                background: #1a1a2e; color: #e0e0e0;
                border: 1px solid #2a2a4a; border-radius: 6px;
                padding: 6px; font-size: 13px;
            }
            QSpinBox:focus { border-color: #00d4ff; }
        """)
        up_layout.addRow("Threads:", self.threads_spin)

        self.timeout_spin = QSpinBox()
        self.timeout_spin.setMinimum(5)
        self.timeout_spin.setMaximum(300)
        self.timeout_spin.setValue(30)
        self.timeout_spin.setSuffix(" seconds")
        up_layout.addRow("Timeout:", self.timeout_spin)

        self.retry_spin = QSpinBox()
        self.retry_spin.setMinimum(0)
        self.retry_spin.setMaximum(10)
        self.retry_spin.setValue(3)
        up_layout.addRow("Retry Attempts:", self.retry_spin)

        self.max_size_spin = QSpinBox()
        self.max_size_spin.setMinimum(1)
        self.max_size_spin.setMaximum(2000)
        self.max_size_spin.setValue(500)
        self.max_size_spin.setSuffix(" MB")
        up_layout.addRow("Max File Size:", self.max_size_spin)

        scroll.addWidget(up_group)

        # Buttons
        buttons = QWidget()
        buttons.setStyleSheet("""
            QWidget {
                background-color: rgba(13, 13, 13, 0.8);
                border: 1px solid #1a1a2e;
                border-radius: 8px;
            }
        """)
        btn_layout = QHBoxLayout(buttons)
        btn_layout.setContentsMargins(12, 8, 12, 8)
        btn_layout.setSpacing(12)

        self.test_btn = QPushButton("🔌 Test Connection")
        self.test_btn.setStyleSheet("""
            QPushButton {
                background: #1a1a2e; color: #f39c12;
                border: 1px solid #f39c12; border-radius: 6px;
                padding: 8px 20px; font-weight: bold;
            }
            QPushButton:hover { background: rgba(243, 156, 18, 0.15); }
        """)
        self.test_btn.clicked.connect(self._test_connection)

        self.save_btn = QPushButton("💾 Save Settings")
        self.save_btn.setStyleSheet("""
            QPushButton {
                background: #00d4ff; color: #0d0d0d;
                border: none; border-radius: 6px;
                padding: 8px 24px; font-weight: bold;
            }
            QPushButton:hover { background: #00b8e6; }
        """)
        self.save_btn.clicked.connect(self._save_settings)

        self.show_keys_btn = QPushButton("👁 Show/Hide Keys")
        self.show_keys_btn.setStyleSheet("""
            QPushButton {
                background: transparent; color: #7f8c8d;
                border: 1px solid #2a2a4a; border-radius: 6px;
                padding: 8px 16px;
            }
            QPushButton:hover { border-color: #00d4ff; }
        """)
        self.show_keys_btn.clicked.connect(self._toggle_key_visibility)

        btn_layout.addWidget(self.test_btn)
        btn_layout.addWidget(self.save_btn)
        btn_layout.addStretch()
        btn_layout.addWidget(self.show_keys_btn)

        scroll.addWidget(buttons)
        scroll.addStretch()

    def _load_settings(self) -> None:
        self.public_key_input.setText(self.config.public_key)
        self.private_key_input.setText(self.config.private_key)
        self.url_endpoint_input.setText(self.config.url_endpoint)
        self.folder_input.setText(self.config.folder)
        self.is_private_check.setChecked(self.config.is_private)
        self.threads_spin.setValue(self.config.threads)
        self.timeout_spin.setValue(self.config.timeout)
        self.retry_spin.setValue(self.config.retry_attempts)
        self.max_size_spin.setValue(self.config.max_file_size_mb)

    def _save_settings(self) -> None:
        try:
            self.config.set_section("imagekit", {
                "public_key": self.public_key_input.text().strip(),
                "private_key": self.private_key_input.text().strip(),
                "url_endpoint": self.url_endpoint_input.text().strip(),
                "folder": self.folder_input.text().strip(),
                "is_private": self.is_private_check.isChecked(),
                "use_signed_urls": False,
            })
            self.config.set_section("upload", {
                "threads": self.threads_spin.value(),
                "timeout": self.timeout_spin.value(),
                "retry_attempts": self.retry_spin.value(),
                "retry_delay": 2,
                "max_file_size_mb": self.max_size_spin.value(),
            })
            self.config.save()
            self.settings_saved.emit()
            logger.info("Settings saved successfully")
            QMessageBox.information(
                self, "Settings",
                "Settings saved successfully!"
            )
        except Exception as e:
            logger.error(f"Failed to save settings: {e}")
            QMessageBox.critical(
                self, "Error",
                f"Failed to save settings: {e}"
            )

    def _test_connection(self) -> None:
        public_key = self.public_key_input.text().strip()
        private_key = self.private_key_input.text().strip()
        url_endpoint = self.url_endpoint_input.text().strip()

        if not public_key or not private_key:
            QMessageBox.warning(
                self, "Test Connection",
                "Please enter both Public Key and Private Key first."
            )
            return

        self.test_btn.setText("⏳ Testing...")
        self.test_btn.setEnabled(False)
        QApplication.processEvents()

        client = ImageKitClient(
            public_key=public_key,
            private_key=private_key,
            url_endpoint=url_endpoint,
        )
        success, message = client.test_connection()

        self.test_btn.setEnabled(True)
        if success:
            self.test_btn.setText("✅ Connection OK")
            self.test_btn.setStyleSheet("""
                QPushButton {
                    background: rgba(46, 204, 113, 0.15);
                    color: #2ecc71;
                    border: 1px solid #2ecc71;
                    border-radius: 6px;
                    padding: 8px 20px;
                    font-weight: bold;
                }
                QPushButton:hover { background: rgba(46, 204, 113, 0.25); }
            """)
        else:
            self.test_btn.setText("❌ Connection Failed")
            self.test_btn.setStyleSheet("""
                QPushButton {
                    background: rgba(231, 76, 60, 0.15);
                    color: #e74c3c;
                    border: 1px solid #e74c3c;
                    border-radius: 6px;
                    padding: 8px 20px;
                    font-weight: bold;
                }
                QPushButton:hover { background: rgba(231, 76, 60, 0.25); }
            """)
            QMessageBox.warning(self, "Test Connection", message)

        QApplication.processEvents()

    def _toggle_key_visibility(self) -> None:
        current = self.public_key_input.echoMode()
        new_mode = (
            QLineEdit.EchoMode.Normal
            if current == QLineEdit.EchoMode.Password
            else QLineEdit.EchoMode.Password
        )
        self.public_key_input.setEchoMode(new_mode)
        self.private_key_input.setEchoMode(new_mode)
