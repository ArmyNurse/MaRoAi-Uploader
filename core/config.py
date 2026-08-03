"""Configuration manager for MAroUploadEr V1.

Handles loading, saving, and accessing application settings
stored in a JSON configuration file.
"""

import json
import os
from pathlib import Path
from typing import Any, Dict, Optional


class ConfigManager:
    """Manages application configuration stored in JSON format."""

    _instance: Optional["ConfigManager"] = None
    _config_file: Path
    _data: Dict[str, Any]

    def __new__(cls) -> "ConfigManager":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self) -> None:
        if hasattr(self, "_initialized") and self._initialized:
            return
        self._initialized = True
        settings_dir = Path(__file__).resolve().parent.parent / "settings"
        settings_dir.mkdir(parents=True, exist_ok=True)
        self._config_file = settings_dir / "config.json"
        self._data = self._load()

    def _load(self) -> Dict[str, Any]:
        if self._config_file.exists():
            try:
                with open(self._config_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except (json.JSONDecodeError, OSError):
                return self._defaults()
        return self._defaults()

    def _defaults(self) -> Dict[str, Any]:
        return {
            "imagekit": {
                "public_key": "",
                "private_key": "",
                "url_endpoint": "",
                "folder": "",
                "is_private": False,
                "use_signed_urls": False,
            },
            "upload": {
                "threads": 3,
                "timeout": 30,
                "retry_attempts": 3,
                "retry_delay": 2,
                "max_file_size_mb": 500,
            },
            "appearance": {
                "theme": "dark",
                "language": "en",
            },
            "window": {
                "x": 100,
                "y": 100,
                "width": 1200,
                "height": 800,
                "maximized": False,
            },
        }

    def save(self) -> None:
        try:
            with open(self._config_file, "w", encoding="utf-8") as f:
                json.dump(self._data, f, indent=4, ensure_ascii=False)
        except OSError as e:
            raise RuntimeError(f"Failed to save configuration: {e}")

    def get(self, section: str, key: str, default: Any = None) -> Any:
        return self._data.get(section, {}).get(key, default)

    def set(self, section: str, key: str, value: Any) -> None:
        if section not in self._data:
            self._data[section] = {}
        self._data[section][key] = value

    def get_section(self, section: str) -> Dict[str, Any]:
        return self._data.get(section, {})

    def set_section(self, section: str, data: Dict[str, Any]) -> None:
        self._data[section] = data

    @property
    def config_file(self) -> Path:
        return self._config_file

    @property
    def public_key(self) -> str:
        return self._data.get("imagekit", {}).get("public_key", "")

    @property
    def private_key(self) -> str:
        return self._data.get("imagekit", {}).get("private_key", "")

    @property
    def url_endpoint(self) -> str:
        return self._data.get("imagekit", {}).get("url_endpoint", "")

    @property
    def folder(self) -> str:
        return self._data.get("imagekit", {}).get("folder", "")

    @property
    def is_private(self) -> bool:
        return self._data.get("imagekit", {}).get("is_private", False)

    @property
    def threads(self) -> int:
        return max(1, self._data.get("upload", {}).get("threads", 3))

    @property
    def timeout(self) -> int:
        return max(5, self._data.get("upload", {}).get("timeout", 30))

    @property
    def retry_attempts(self) -> int:
        return max(0, self._data.get("upload", {}).get("retry_attempts", 3))

    @property
    def retry_delay(self) -> int:
        return max(1, self._data.get("upload", {}).get("retry_delay", 2))

    @property
    def max_file_size_mb(self) -> int:
        return max(1, self._data.get("upload", {}).get("max_file_size_mb", 500))
