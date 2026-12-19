# -*- mode: python ; coding: utf-8 -*-
# Roy 0.39 PyInstaller spec, canonical copy inside the repo.
# Run from the repo root: pyinstaller roy.spec
# Twin spec outside the repo: ~/workspace/nova-project/roy.spec
# (same datas and UPX rule, paths with the roy/ prefix, run from the
# project root). Keep the two in agreement.
import sys

# UPX is off on Windows: the UPX packed binary failed to start there
# in stage 10. It is off on macOS too, where packing an arm64 binary
# breaks the signature Gatekeeper checks. On Linux it stays on.
USE_UPX = sys.platform not in ("win32", "darwin")

a = Analysis(
    ['roy.py'],
    pathex=[],
    binaries=[],
    datas=[('lib', 'lib'), ('bin', 'bin'), ('lldb_roy.py', '.'),
           ('sqlite3.c', '.'), ('sqlite3.h', '.'), ('win32_tcc_shim.h', '.')],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='roy',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=USE_UPX,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
