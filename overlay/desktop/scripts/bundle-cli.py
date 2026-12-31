#!/usr/bin/env python3
"""Freeze the Freehand CLI into desktop/runtime/freehand with PyInstaller, on any OS (the cross-platform twin of
bundle-cli.sh, written for the unofficial Windows build). Run it on the target OS and architecture: PyInstaller does
not cross-compile. Never copy a developer's home, settings or credentials into the bundle.

    uv run --with pyinstaller python desktop/scripts/bundle-cli.py
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DESKTOP = ROOT / "desktop"


def pyinstaller_args(platform: str = sys.platform) -> list[str]:
    args = ["--noconfirm", "--clean", "--onedir", "--name", "freehand",
            "--distpath", str(DESKTOP / "runtime"), "--workpath", str(DESKTOP / ".pyinstaller"),
            "--specpath", str(DESKTOP / ".pyinstaller"),
            "--collect-all", "freehand", "--collect-all", "anthropic", "--collect-all", "prompt_toolkit",
            "--collect-all", "rich", "--hidden-import", "freehand.terminal_child", "--hidden-import", "freehand.__main__"]
    # The pinned zipapp imports standard-library modules dynamically.
    args.extend(x for module in ['argparse', 'ast', 'bisect', 'codecs', 'collections.abc', 'configparser', 'copy', 'dataclasses', 'datetime', 'decimal', 'doctest', 'fnmatch', 'functools', 'hashlib', 'heapq', 'importlib.resources', 'inspect', 'io', 'itertools', 'json', 'math', 'operator', 'pathlib', 'posixpath', 're', 'shlex', 'stat', 'subprocess', 'tempfile', 'threading', 'tokenize', 'tomllib', 'types', 'typing', 'unicodedata', 'urllib.parse', 'warnings'] for x in ("--hidden-import",module))
    for filename in ("checkwash-0.13.2.pyz","CHECKWASH-LICENSE.txt","CHECKWASH-PROVENANCE.txt"):
        args += ["--add-data", str(ROOT/"src"/"freehand"/"delivery_guard_data"/filename)+":freehand/delivery_guard_data"]
    if platform == "win32":
        # Upstream now supplies native ctypes ConPTY; no third-party pywinpty package or helper is required.
        args += ["--hidden-import", "freehand.winpty", "--python-option", "X utf8", "--console"]
    return args + [str(DESKTOP / "bundle_entry.py")]


def main() -> int:
    os.chdir(ROOT)
    subprocess.run([sys.executable, "-m", "PyInstaller", *pyinstaller_args()], check=True)
    exe = DESKTOP / "runtime" / "freehand" / ("freehand.exe" if sys.platform == "win32" else "freehand")
    with tempfile.TemporaryDirectory() as home:          # a throwaway home: the check reads no real settings
        out = subprocess.run([str(exe), "--version"], env={**os.environ, "FREEHAND_HOME": home},
                             capture_output=True, text=True, check=True)
    print(out.stdout.strip())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
