# -*- mode: python ; coding: utf-8 -*-
# PyInstaller spec for MultiBootUSB (community fork).
#
# Build from the repository root with either:
#   python packaging/build_windows.py        (recommended: also zips + hashes the result)
#   pyinstaller --noconfirm --clean packaging/multibootusb.spec
#
# Notes:
# - The whole ``data/`` directory (GRUB/syslinux payload, 7-Zip, dd, cygwin
#   helpers, icons, version.txt, menus.zip) is bundled next to the executable
#   and found at runtime through ``scripts.osdriver.resource_path``.
# - ``console=True`` keeps the CLI (-c/-h/-v) usable. A GUI launch opens one
#   console window behind the main window; this is the trade-off for keeping
#   command-line output working in the packaged build.
# - ``uac_admin=True`` embeds a manifest that asks for elevation on Windows.

import os

project_root = os.path.abspath(os.path.join(SPECPATH, os.pardir))
data_dir = os.path.join(project_root, 'data')
icon_file = os.path.join(data_dir, 'tools', 'multibootusb.ico')

a = Analysis(
    [os.path.join(project_root, 'multibootusb')],
    pathex=[project_root],
    binaries=[],
    datas=[(data_dir, 'data')],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['tkinter', 'tests'],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='multibootusb',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=icon_file,
    uac_admin=True,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name='multibootusb',
)
