# SPDX-FileCopyrightText: 2026 ADADP AI LTD
# SPDX-License-Identifier: MIT
"""Windows snapshot admission: Git may hash scratch copies, never live project paths."""
from __future__ import annotations

import contextlib
import ctypes
import hashlib
import msvcrt
import os
import re
import stat
import tempfile
from ctypes import wintypes
from pathlib import Path
from typing import Any

_kernel = ctypes.WinDLL("kernel32", use_last_error=True)
_invalid = ctypes.c_void_p(-1).value
_open = _kernel.CreateFileW
_open.argtypes = (wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID,
                  wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE)
_open.restype = wintypes.HANDLE
_close = _kernel.CloseHandle
_close.argtypes = (wintypes.HANDLE,)
_close.restype = wintypes.BOOL
_final = _kernel.GetFinalPathNameByHandleW
_final.argtypes = (wintypes.HANDLE, wintypes.LPWSTR, wintypes.DWORD, wintypes.DWORD)
_final.restype = wintypes.DWORD


class _FileInfo(ctypes.Structure):
    _fields_ = [("attributes", wintypes.DWORD), ("created", wintypes.FILETIME),
                ("accessed", wintypes.FILETIME), ("written", wintypes.FILETIME),
                ("volume", wintypes.DWORD), ("size_high", wintypes.DWORD),
                ("size_low", wintypes.DWORD), ("links", wintypes.DWORD),
                ("index_high", wintypes.DWORD), ("index_low", wintypes.DWORD)]


_info = _kernel.GetFileInformationByHandle
_info.argtypes = (wintypes.HANDLE, ctypes.POINTER(_FileInfo))
_info.restype = wintypes.BOOL


def _final_path(handle: int) -> Path:
    output = ctypes.create_unicode_buffer(32768)
    count = _final(handle, output, len(output), 0)
    if not count or count >= len(output):
        raise ctypes.WinError(ctypes.get_last_error())
    name = output.value
    if name.startswith("\\\\?\\UNC\\"):
        name = "\\\\" + name[8:]
    elif name.startswith("\\\\?\\"):
        name = name[4:]
    return Path(name)


@contextlib.contextmanager
def _opened(path: Path):
    """Verify the actual open handle before reading (and read that very handle)."""
    # Generic read, share read only, OPEN_EXISTING, BACKUP_SEMANTICS + OPEN_REPARSE_POINT.
    # Sharing excludes writes/deletes until the bytes have been copied. The final handle
    # comparison detects redirected ancestors; OPEN_REPARSE_POINT exposes a redirected leaf.
    name = str(path)
    if not name.startswith("\\\\?\\"):
        name = "\\\\?\\UNC\\" + name[2:] if name.startswith("\\\\") else "\\\\?\\" + name
    handle = _open(name, 0x80000000, 1, None, 3, 0x02200000, None)
    if handle == _invalid:
        error = ctypes.get_last_error()
        # Sharing/access failures are not deletions.
        if error in (2, 3, 267):
            yield None, False
            return
        raise ctypes.WinError(error)
    try:
        record = _FileInfo()
        if not _info(handle, ctypes.byref(record)):
            raise ctypes.WinError(ctypes.get_last_error())
        if record.attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT or _final_path(handle) != path:
            raise OSError("a selected path redirects outside its verified project location")
        if record.attributes & stat.FILE_ATTRIBUTE_DIRECTORY:
            yield None, True
            return
        # Same bytes can be named both inside the project and inside app state via a hard link.
        if record.links != 1:
            raise OSError("a selected file has multiple hard links")
        fd = msvcrt.open_osfhandle(handle, os.O_RDONLY | os.O_BINARY)
        handle = None  # fd now owns it
        with os.fdopen(fd, "rb") as source:
            yield source, False
    finally:
        if handle is not None:
            _close(handle)


@contextlib.contextmanager
def _scratch(git_dir: Path):
    """Remove only our own flat scratch files; never walk project or private history directories."""
    folder = Path(tempfile.mkdtemp(prefix="admit-", dir=git_dir))
    files: set[Path] = set()
    try:
        yield folder, files
    finally:
        for entry in files:
            entry.unlink(missing_ok=True)
        folder.rmdir()

def stage(git: Any, git_dir: Path, project: Path, untracked: list[str], gitlink: Any, *,
          remaining: int, max_file: int, suffixes: tuple[str, ...], check_expired: Any,
          limit_error: Any, paths: list[str] | None = None) -> tuple[list[str], int]:
    """Resolve and copy the complete admission set before writing any Git objects or index entries."""
    algo = git("rev-parse", "--show-object-format").strip()
    old: dict[str, tuple[str, str]] = {}
    for row in filter(None, git("ls-files", "--stage", "-z").split("\0")):
        record, path = row.split("\t", 1)
        mode, oid, number = record.split()
        if number != "0":
            raise OSError("the snapshot index is unmerged")
        old[path] = mode, oid
    zero = "0" * hashlib.new(algo).digest_size * 2
    def selected(name: str) -> bool:
        return paths is None or any(name == p or name.startswith(p + "/") or p.startswith(name + "/") for p in paths)
    new = {name: value for name, value in old.items() if not selected(name)}
    skipped: list[str] = []
    used = 0
    with _scratch(git_dir) as (scratch, files):
        paths_to_hash = []
        expected = []
        for name in dict.fromkeys([*old, *(p.rstrip("/") for p in untracked)]):
            if not selected(name):
                continue
            check_expired()
            parts = name.split("/")
            if any(p in ("", ".", "..") or "\\" in p or ":" in p or "\ufffd" in p for p in parts):
                raise OSError("a selected path has no unambiguous Windows name")
            path = project.joinpath(*parts)
            with _opened(path) as (source, directory):
                if directory and (name + "/" in untracked or old.get(name, ("", ""))[0] == "160000"):
                    # Gitlinks have no local blob; store only the nested repository's validated HEAD ID.
                    oid = gitlink(name)
                    if re.fullmatch("[0-9a-f]{" + str(len(zero)) + "}", oid):
                        new[name] = ("160000", oid)
                    else:
                        skipped.append(name + "/")
                if source is None:
                    continue
                mode = "100755" if old.get(name, ("", ""))[0] == "100755" else "100644"
                size = os.fstat(source.fileno()).st_size
                if size > max_file or name.lower().endswith(suffixes):
                    skipped.append(name)
                    continue
                digest = hashlib.new(algo, f"blob {size}\0".encode("ascii"))
                target = scratch / str(len(paths_to_hash))
                with target.open("xb") as copy:
                    files.add(target)
                    left = size
                    while left:
                        check_expired()
                        block = source.read(min(left, 1024 * 1024))
                        if not block:
                            raise OSError("a verified file changed size during snapshot admission")
                        digest.update(block)
                        copy.write(block)
                        left -= len(block)
                    if source.read(1):
                        raise OSError("a verified file changed size during snapshot admission")
                oid = digest.hexdigest()
                new[name] = mode, oid
                if old.get(name) != (mode, oid):
                    if size > remaining - used:
                        raise limit_error("Changes exceed the file snapshot budget. No partial checkpoint was saved.")
                    used += size
                    paths_to_hash.append(target.as_posix())
                    expected.append(oid)
                else:
                    target.unlink()
                    files.discard(target)
        if paths_to_hash:
            staged = git("hash-object", "-w", "--no-filters", "--stdin-paths",
                         data=("\n".join(paths_to_hash) + "\n").encode("utf-8")).splitlines()
            if staged != expected:
                raise OSError("the snapshot copy could not be verified")
        records = [f"0 {zero}\t{path}\0" for path in old.keys() - new.keys()]
        records.extend(f"{mode} {oid}\t{path}\0" for path, (mode, oid) in new.items()
                       if old.get(path) != (mode, oid))
        if records:
            git("update-index", "-z", "--index-info", data="".join(records).encode("utf-8"))
    return skipped, used
