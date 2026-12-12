"""Secrets that MCP servers need (API keys, tokens), kept out of config.json (unofficial Windows port).

config.json refers to a secret as `${secret:NAME}` in a server's env, headers or arguments; it is read from here only
when the server is started or called (mcp.expand). Where secrets are kept:

- Windows: the Windows Credential Manager (a generic credential named "Freehand/NAME" for this Windows account,
  encrypted by Windows with the account's logon secret), through advapi32's CredWrite/CredRead.
- macOS and Linux: ~/.freehand/secrets.json (0600), like auth.json.
- Windows file storage is for explicit development/tests only (FREEHAND_SECRET_STORE=file and
  FREEHAND_TEST_FILE_SECRETS=1). It is plaintext and chmod does not enforce Windows ACLs.
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path
from typing import Any

from freehand.runtime import auth

NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]{0,63}")
PREFIX = "Freehand/"
MAX_BYTES = 2560                         # CRED_MAX_CREDENTIAL_BLOB_SIZE


class SecretError(ValueError):
    pass


def _windows() -> bool:
    if sys.platform != "win32":
        return False
    if os.environ.get("FREEHAND_SECRET_STORE") == "file":
        if os.environ.get("FREEHAND_TEST_FILE_SECRETS") != "1":
            raise SecretError("Plaintext secret storage on Windows is for tests only: remove the FREEHAND_SECRET_STORE "
                              "environment variable to use the Windows Credential Manager, then add the secrets again. "
                              "The existing secrets.json was not changed or deleted.")
        return False
    return True


def where() -> str:
    """Where secrets are kept, in words for the settings page."""
    try:
        windows = _windows()
    except SecretError:
        return "not available: FREEHAND_SECRET_STORE=file is for tests only on Windows"
    if windows:
        return "Windows Credential Manager"
    return str(_file()) + (" (plaintext test storage)" if sys.platform == "win32" else "")


def _check(name: str) -> None:
    if not NAME.fullmatch(name or ""):
        raise SecretError("A secret's name is letters, digits and _, starting with a letter or _.")


# ---- Windows Credential Manager ----------------------------------------------------------------------------------- #
def _advapi() -> Any:
    import ctypes
    from ctypes import wintypes

    class CREDENTIAL(ctypes.Structure):
        _fields_ = [("Flags", wintypes.DWORD), ("Type", wintypes.DWORD), ("TargetName", wintypes.LPWSTR),
                    ("Comment", wintypes.LPWSTR), ("LastWritten", wintypes.FILETIME),
                    ("CredentialBlobSize", wintypes.DWORD), ("CredentialBlob", ctypes.POINTER(ctypes.c_ubyte)),
                    ("Persist", wintypes.DWORD), ("AttributeCount", wintypes.DWORD),
                    ("Attributes", ctypes.c_void_p), ("TargetAlias", wintypes.LPWSTR),
                    ("UserName", wintypes.LPWSTR)]
    lib = ctypes.WinDLL("advapi32", use_last_error=True)
    lib.CredWriteW.argtypes = [ctypes.POINTER(CREDENTIAL), wintypes.DWORD]
    lib.CredWriteW.restype = wintypes.BOOL
    lib.CredReadW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD,
                              ctypes.POINTER(ctypes.POINTER(CREDENTIAL))]
    lib.CredReadW.restype = wintypes.BOOL
    lib.CredDeleteW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD]
    lib.CredDeleteW.restype = wintypes.BOOL
    lib.CredEnumerateW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, ctypes.POINTER(wintypes.DWORD),
                                   ctypes.POINTER(ctypes.POINTER(ctypes.POINTER(CREDENTIAL)))]
    lib.CredEnumerateW.restype = wintypes.BOOL
    lib.CredFree.argtypes = [ctypes.c_void_p]
    lib.CredFree.restype = None
    return ctypes, wintypes, lib, CREDENTIAL


_GENERIC, _PERSIST_LOCAL_MACHINE, _NOT_FOUND = 1, 2, 1168


def _win_set(name: str, value: str) -> None:
    ctypes, wintypes, lib, CREDENTIAL = _advapi()
    blob = value.encode("utf-8")
    buf = (ctypes.c_ubyte * len(blob)).from_buffer_copy(blob) if blob else (ctypes.c_ubyte * 1)()
    cred = CREDENTIAL()
    cred.Type = _GENERIC
    cred.TargetName = PREFIX + name
    cred.Comment = "Freehand MCP server secret"
    cred.CredentialBlobSize = len(blob)
    cred.CredentialBlob = ctypes.cast(buf, ctypes.POINTER(ctypes.c_ubyte))
    cred.Persist = _PERSIST_LOCAL_MACHINE
    cred.UserName = "freehand"
    if not lib.CredWriteW(ctypes.byref(cred), 0):
        raise SecretError(f"Windows Credential Manager refused the secret (error {ctypes.get_last_error()}).")


def _win_get(name: str) -> str | None:
    ctypes, wintypes, lib, CREDENTIAL = _advapi()
    found = ctypes.POINTER(CREDENTIAL)()
    if not lib.CredReadW(PREFIX + name, _GENERIC, 0, ctypes.byref(found)):
        if ctypes.get_last_error() == _NOT_FOUND:
            return None
        raise SecretError(f"Windows Credential Manager could not read {name} (error {ctypes.get_last_error()}).")
    try:
        size = found.contents.CredentialBlobSize
        return bytes(found.contents.CredentialBlob[:size]).decode("utf-8") if size else ""
    finally:
        lib.CredFree(found)


def _win_delete(name: str) -> None:
    ctypes, wintypes, lib, CREDENTIAL = _advapi()
    if not lib.CredDeleteW(PREFIX + name, _GENERIC, 0) and ctypes.get_last_error() != _NOT_FOUND:
        raise SecretError(f"Windows Credential Manager could not remove {name} (error {ctypes.get_last_error()}).")


def _win_names() -> list[str]:
    ctypes, wintypes, lib, CREDENTIAL = _advapi()
    count = wintypes.DWORD()
    items = ctypes.POINTER(ctypes.POINTER(CREDENTIAL))()
    if not lib.CredEnumerateW(PREFIX + "*", 0, ctypes.byref(count), ctypes.byref(items)):
        return []
    try:
        return sorted(items[i].contents.TargetName[len(PREFIX):] for i in range(count.value))
    finally:
        lib.CredFree(items)


# ---- a file of this account's own --------------------------------------------------------------------------------- #
def _file() -> Path:
    return auth.home() / "secrets.json"


def _read() -> dict[str, str]:
    try:
        data = json.loads(_file().read_text(encoding="utf-8"))
        return {str(k): str(v) for k, v in data.items()} if isinstance(data, dict) else {}
    except (FileNotFoundError, ValueError):
        return {}


def _write(data: dict[str, str]) -> None:
    path = _file()
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)
    os.replace(tmp, path)
    os.chmod(path, 0o600)


# ---- the interface ------------------------------------------------------------------------------------------------- #
def set_secret(name: str, value: str) -> None:
    _check(name)
    if not isinstance(value, str) or len(value.encode("utf-8")) > MAX_BYTES:
        raise SecretError(f"A secret is text of at most {MAX_BYTES} bytes.")
    if _windows():
        _win_set(name, value)
    else:
        data = _read()
        data[name] = value
        _write(data)


def get_secret(name: str) -> str | None:
    _check(name)
    if _windows():
        return _win_get(name)
    return _read().get(name)


def delete_secret(name: str) -> None:
    _check(name)
    if _windows():
        _win_delete(name)
    else:
        data = _read()
        if data.pop(name, None) is not None:
            _write(data)


def names() -> list[str]:
    return _win_names() if _windows() else sorted(_read())
