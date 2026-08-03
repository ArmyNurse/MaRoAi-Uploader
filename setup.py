"""Setup script for MAroUploadEr V1.

Build configuration for PyInstaller executable conversion.
"""

import os
import sys
from pathlib import Path


def create_spec() -> str:
    """Generate PyInstaller .spec content for building executable."""
    return """
# -*- mode: python ; coding: utf-8 -*-

import sys
from pathlib import Path

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('resources', 'resources'),
        ('settings', 'settings'),
    ],
    hiddenimports=[
        'PyQt6.QtCore',
        'PyQt6.QtGui',
        'PyQt6.QtWidgets',
        'requests',
        'PIL',
        'PIL.Image',
        'PIL.ImageDraw',
        'PIL.ImageFont',
        'openpyxl',
        'csv',
        'json',
        'sqlite3',
        'threading',
        'queue',
        'pathlib',
        'datetime',
        'webbrowser',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'matplotlib', 'numpy', 'pandas', 'cv2', 'torch',
        'tensorflow', 'scipy', 'sklearn', 'ffmpeg',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='MAroUploadEr',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='resources/icon.ico' if Path('resources/icon.ico').exists() else None,
)
"""


def main() -> None:
    spec_content = create_spec()
    spec_path = Path("MAroUploadEr.spec")
    spec_path.write_text(spec_content, encoding="utf-8")
    print(f"PyInstaller spec created: {spec_path.resolve()}")
    print("\nTo build executable:")
    print("  pip install pyinstaller")
    print("  pyinstaller MAroUploadEr.spec")
    print("\nOr simply:")
    print("  pyinstaller --onefile --windowed --name MAroUploadEr main.py")


if __name__ == "__main__":
    main()
