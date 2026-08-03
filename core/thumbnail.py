"""Thumbnail generator for MAroUploadEr V1.

Creates small thumbnails for image files without loading
full images into memory. Provides icon representations
for non-image file types.
"""

import io
import os
from pathlib import Path
from typing import Optional, Tuple

from PIL import Image, ImageDraw, ImageFont
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QFont, QIcon, QPixmap

# Cache for generated thumbnails
_thumbnail_cache: dict = {}
THUMBNAIL_SIZE = (64, 64)

# File type icon colors
TYPE_COLORS = {
    "video": "#e74c3c",
    "pdf": "#e74c3c",
    "zip": "#f39c12",
    "archive": "#f39c12",
    "document": "#3498db",
    "audio": "#9b59b6",
    "code": "#2ecc71",
    "default": "#7f8c8d",
}

# File type extensions
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".tiff", ".ico"}
VIDEO_EXTENSIONS = {".mp4", ".avi", ".mkv", ".mov", ".wmv", ".flv", ".webm"}
PDF_EXTENSIONS = {".pdf"}
ZIP_EXTENSIONS = {".zip", ".rar", ".7z", ".tar", ".gz"}
DOCUMENT_EXTENSIONS = {".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".txt", ".csv"}
AUDIO_EXTENSIONS = {".mp3", ".wav", ".ogg", ".flac", ".aac"}
CODE_EXTENSIONS = {".py", ".js", ".ts", ".html", ".css", ".cpp", ".c", ".java", ".rs", ".go", ".rb"}


def classify_file(filename: str) -> str:
    ext = Path(filename).suffix.lower()
    if ext in IMAGE_EXTENSIONS:
        return "image"
    if ext in VIDEO_EXTENSIONS:
        return "video"
    if ext in PDF_EXTENSIONS:
        return "pdf"
    if ext in ZIP_EXTENSIONS:
        return "zip"
    if ext in DOCUMENT_EXTENSIONS:
        return "document"
    if ext in AUDIO_EXTENSIONS:
        return "audio"
    if ext in CODE_EXTENSIONS:
        return "code"
    return "default"


def get_type_color(file_type: str) -> str:
    return TYPE_COLORS.get(file_type, TYPE_COLORS["default"])


def generate_text_thumbnail(
    text: str, size: Tuple[int, int] = THUMBNAIL_SIZE,
    bg_color: str = "#1a1a2e"
) -> QPixmap:
    img = Image.new("RGBA", size, bg_color)
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("segoeui.ttf", 20)
    except (IOError, OSError):
        font = ImageFont.load_default()

    bbox = draw.textbbox((0, 0), text.upper()[:2], font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    x = (size[0] - tw) / 2
    y = (size[1] - th) / 2
    draw.text((x, y), text.upper()[:2], fill="#00d4ff", font=font)

    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)
    pixmap = QPixmap()
    pixmap.loadFromData(buffer.getvalue())
    return pixmap


def generate_type_icon(
    file_type: str, size: Tuple[int, int] = THUMBNAIL_SIZE
) -> QPixmap:
    color = get_type_color(file_type)
    img = Image.new("RGBA", size, "#0d0d0d")
    draw = ImageDraw.Draw(img)

    icon_map = {
        "video": "V",
        "pdf": "P",
        "zip": "Z",
        "document": "D",
        "audio": "A",
        "code": "</>",
        "default": "?",
    }
    text = icon_map.get(file_type, "?")

    try:
        font = ImageFont.truetype("segoeui.ttf", 28)
    except (IOError, OSError):
        font = ImageFont.load_default()

    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    x = (size[0] - tw) / 2
    y = (size[1] - th) / 2
    draw.text((x, y), text, fill=color, font=font)

    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)
    pixmap = QPixmap()
    pixmap.loadFromData(buffer.getvalue())
    return pixmap


def get_thumbnail(filepath: str) -> Optional[QPixmap]:
    if filepath in _thumbnail_cache:
        return _thumbnail_cache[filepath]

    if not os.path.isfile(filepath):
        return None

    file_type = classify_file(filepath)
    if file_type == "image":
        try:
            with Image.open(filepath) as img:
                img.thumbnail(THUMBNAIL_SIZE, Image.LANCZOS)
                if img.mode != "RGBA":
                    img = img.convert("RGBA")
                buffer = io.BytesIO()
                img.save(buffer, format="PNG")
                buffer.seek(0)
                pixmap = QPixmap()
                pixmap.loadFromData(buffer.getvalue())
                _thumbnail_cache[filepath] = pixmap
                return pixmap
        except Exception:
            return generate_type_icon(file_type)
    return generate_type_icon(file_type)


def clear_cache() -> None:
    _thumbnail_cache.clear()
