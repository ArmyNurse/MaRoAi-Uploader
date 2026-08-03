"""ImageKit API client for MAroUploadEr V1.

Handles communication with ImageKit.io API for file uploads.
Uses the official imagekitio SDK (v5+) with raw requests fallback.
"""

import os
from pathlib import Path
from typing import Any, Dict, Optional, Tuple, Union

import requests

from core.logger import get_logger

logger = get_logger("imagekit_client")

# Try importing the official SDK
try:
    from imagekitio import ImageKit as ImageKitSDK

    HAS_SDK = True
except ImportError:
    HAS_SDK = False
    logger.warning("imagekitio SDK not installed, using raw requests")

_UPLOAD_URL = "https://upload.imagekit.io/api/v1/files/upload"
_API_URL = "https://api.imagekit.io/v1"


class ImageKitClient:
    """Client for interacting with ImageKit.io API."""

    def __init__(
        self,
        public_key: str = "",
        private_key: str = "",
        url_endpoint: str = "",
    ) -> None:
        self.public_key = public_key
        self.private_key = private_key
        self.url_endpoint = url_endpoint.rstrip("/")
        self._sdk = None

        if self.is_configured() and HAS_SDK:
            try:
                self._sdk = ImageKitSDK(
                    private_key=self.private_key,
                )
                logger.info("ImageKit SDK initialized successfully")
            except Exception as e:
                logger.warning(f"SDK init failed, using raw requests: {e}")
                self._sdk = None

    def is_configured(self) -> bool:
        return bool(self.public_key and self.private_key and self.url_endpoint)

    def test_connection(self) -> Tuple[bool, str]:
        """Test connectivity to ImageKit API."""
        if not self.is_configured():
            return False, "API keys not configured"

        try:
            resp = requests.get(
                f"{_API_URL}/files",
                auth=(self.private_key, ""),
                params={"limit": 1},
                timeout=15,
            )
            if resp.status_code == 200:
                return True, "Connection successful"
            if resp.status_code == 401:
                return False, "Invalid API keys - authentication failed"
            return False, f"API error: HTTP {resp.status_code}"
        except requests.exceptions.Timeout:
            return False, "Connection timed out"
        except requests.exceptions.ConnectionError:
            return False, "Cannot reach ImageKit servers"
        except Exception as e:
            return False, f"Connection failed: {str(e)}"

    def upload_file(
        self,
        file_path: str,
        file_name: Optional[str] = None,
        folder: str = "",
        is_private: bool = False,
        use_signed_urls: bool = False,
        timeout: int = 120,
    ) -> Dict[str, Any]:
        """Upload a file to ImageKit. Returns result dict."""
        if not os.path.isfile(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")

        if file_name is None:
            file_name = Path(file_path).name

        file_size = os.path.getsize(file_path)
        ext = Path(file_name).suffix.lower()

        result: Dict[str, Any] = {
            "success": False,
            "url": "",
            "thumbnail_url": "",
            "file_id": "",
            "file_name": file_name,
            "file_size": file_size,
            "file_type": ext,
            "error": "",
            "status_code": 0,
        }

        # Try SDK first
        if self._sdk:
            try:
                with open(file_path, "rb") as f:
                    sdk_result = self._sdk.files.upload(
                    file=f.read(),
                    file_name=file_name,
                    public_key=self.public_key,
                    folder=folder.lstrip("/") if folder else None,
                    use_unique_file_name=True,
                    is_private_file=is_private or use_signed_urls,
                    timeout=timeout,
                )

                if sdk_result and sdk_result.url:
                    result["success"] = True
                    result["url"] = sdk_result.url
                    result["thumbnail_url"] = sdk_result.thumbnail_url or ""
                    result["file_id"] = sdk_result.file_id or ""
                    logger.info(f"SDK upload OK: {file_name}")
                    return result
                else:
                    err = getattr(sdk_result, "error", "SDK returned no URL")
                    result["error"] = str(err)
                    logger.warning(f"SDK upload returned no URL: {file_name}")
                    return self._upload_direct(
                        file_path, file_name, folder, is_private,
                        use_signed_urls, timeout
                    )

            except Exception as e:
                logger.warning(f"SDK upload failed, fallback to direct: {e}")

        return self._upload_direct(
            file_path, file_name, folder, is_private,
            use_signed_urls, timeout
        )

    def _upload_direct(
        self,
        file_path: str,
        file_name: str,
        folder: str = "",
        is_private: bool = False,
        use_signed_urls: bool = False,
        timeout: int = 120,
    ) -> Dict[str, Any]:
        """Upload via direct REST API call."""
        result: Dict[str, Any] = {
            "success": False,
            "url": "",
            "thumbnail_url": "",
            "file_id": "",
            "file_name": file_name,
            "file_size": os.path.getsize(file_path),
            "file_type": Path(file_name).suffix.lower(),
            "error": "",
            "status_code": 0,
        }

        try:
            with open(file_path, "rb") as f:
                file_bytes = f.read()

            files = {"file": (file_name, file_bytes)}
            data: Dict[str, str] = {
                "publicKey": self.public_key,
                "fileName": file_name,
                "useUniqueFileName": "true",
                "isPrivateFile": "true" if (is_private or use_signed_urls) else "false",
            }
            if folder:
                data["folder"] = folder.lstrip("/")

            resp = requests.post(
                _UPLOAD_URL,
                auth=(self.private_key, ""),
                files=files,
                data=data,
                timeout=timeout,
            )

            if resp.status_code == 200:
                j = resp.json()
                result["success"] = True
                result["url"] = j.get("url", "")
                result["thumbnail_url"] = j.get("thumbnailUrl", "")
                result["file_id"] = j.get("fileId", "")
                logger.info(f"Direct upload OK: {file_name}")
            else:
                try:
                    err = resp.json()
                    msg = err.get("message", err.get("error", f"HTTP {resp.status_code}"))
                except Exception:
                    msg = f"HTTP {resp.status_code}"
                result["error"] = msg
                result["status_code"] = resp.status_code
                logger.error(f"Direct upload failed: {file_name} -> {msg}")

        except requests.exceptions.Timeout:
            result["error"] = "Upload timed out (server not responding)"
            result["status_code"] = -1
        except requests.exceptions.ConnectionError:
            result["error"] = "Connection error (check internet)"
            result["status_code"] = -1
        except Exception as e:
            result["error"] = str(e)
            result["status_code"] = -1

        return result

    def delete_file(self, file_id: str) -> Tuple[bool, str]:
        """Delete a file from ImageKit by file_id."""
        try:
            resp = requests.delete(
                f"{_API_URL}/files/{file_id}",
                auth=(self.private_key, ""),
                timeout=10,
            )
            if resp.status_code in (200, 204):
                return True, "Deleted"
            return False, f"Delete failed: HTTP {resp.status_code}"
        except Exception as e:
            return False, f"Delete error: {str(e)}"
