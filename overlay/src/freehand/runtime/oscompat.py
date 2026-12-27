"""What differs between Windows and POSIX systems, in one place (unofficial Windows port).

On macOS and Linux every function here does exactly what the code did before it was written: start a command in a
session of its own, kill that session's process group, run `bash -lc`. On Windows, commands run in Git for Windows'
bash, a process tree stands in for a process group, and file locks are byte-range locks (see WinFcntl).
"""
from __future__ import annotations

import os
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path, PureWindowsPath
from typing import Any

WINDOWS = sys.platform == "win32"

GIT_BASH_HELP = ("Freehand runs commands with bash. On Windows it uses Git for Windows' bash.exe, which was not "
                 "found: install Git for Windows (https://gitforwindows.org/, or `winget install --id Git.Git -e`), "
                 "or set FREEHAND_BASH to the full path of bash.exe. (Freehand also runs inside WSL2: wsl --install.)")


class BashNotFound(RuntimeError):
    pass


def _registry_git_roots() -> list[str]:
    """Where the registry says Git for Windows is installed (machine-wide, then per user)."""
    roots: list[str] = []
    try:
        import winreg  # type: ignore[import-not-found]
    except ImportError:
        return roots
    for hive in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
        for view in (0, getattr(winreg, "KEY_WOW64_64KEY", 0)):
            try:
                with winreg.OpenKey(hive, r"SOFTWARE\GitForWindows", 0, winreg.KEY_READ | view) as key:
                    value, _ = winreg.QueryValueEx(key, "InstallPath")
                    if value and value not in roots:
                        roots.append(value)
            except OSError:
                continue
    return roots


def _is_wsl_launcher(path: str) -> bool:
    """C:\\Windows\\System32\\bash.exe (and the WindowsApps alias) start WSL, not Git Bash: never use them."""
    import ntpath
    lowered = ntpath.normcase(ntpath.abspath(path) if WINDOWS else path)
    system = ntpath.normcase(os.environ.get("SystemRoot") or os.environ.get("windir") or r"C:\Windows")
    return lowered.startswith(system + "\\") or "\\windowsapps\\" in lowered


def find_git_bash(env: dict[str, str] | None = None, registry: Any = None, which: Any = None,
                  exists: Any = None) -> str | None:
    """Git for Windows' bash.exe: FREEHAND_BASH, the registry, git.exe on PATH, bash.exe on PATH, then the standard
    install folders. The arguments are for tests."""
    env = os.environ if env is None else env
    which = which or shutil.which
    exists = exists or (lambda p: Path(p).is_file())
    named = env.get("FREEHAND_BASH")
    if named:
        return named if exists(named) else None
    W = PureWindowsPath                            # Windows paths, also when tests run elsewhere
    candidates: list[PureWindowsPath] = []
    for root in (registry() if registry else _registry_git_roots()):
        candidates += [W(root) / "bin" / "bash.exe", W(root) / "usr" / "bin" / "bash.exe"]
    git = which("git")
    if git:                                        # ...\Git\cmd\git.exe or ...\Git\bin\git.exe or ...\mingw64\bin
        here = W(os.path.realpath(git) if WINDOWS else git).parent
        for root in (here.parent, here.parent.parent):
            candidates += [root / "bin" / "bash.exe", root / "usr" / "bin" / "bash.exe"]
    on_path = which("bash")
    if on_path and not _is_wsl_launcher(on_path):
        candidates.append(W(on_path))
    for var in ("ProgramFiles", "ProgramW6432", "ProgramFiles(x86)"):
        if env.get(var):
            candidates.append(W(env[var]) / "Git" / "bin" / "bash.exe")
    if env.get("LOCALAPPDATA"):
        candidates.append(W(env["LOCALAPPDATA"]) / "Programs" / "Git" / "bin" / "bash.exe")
    for candidate in candidates:
        if exists(str(candidate)) and not _is_wsl_launcher(str(candidate)):
            return str(candidate)
    return None


def bash_path() -> str:
    """The shell the bash tool and `!command` use. POSIX: bash, else sh, from PATH (as before)."""
    if not WINDOWS:
        return shutil.which("bash") or shutil.which("sh") or "bash"
    found = find_git_bash()
    if not found:
        raise BashNotFound(GIT_BASH_HELP)
    return found


def bash_argv(command: str, login: bool = True) -> list[str]:
    return [bash_path(), "-lc" if login else "-c", command]


# Windows process-creation values, spelled out so that they can be used (and tested) on any system.
_CREATE_NEW_PROCESS_GROUP = 0x00000200
_CREATE_NO_WINDOW = 0x08000000
_DETACHED_PROCESS = 0x00000008
_STARTF_USESHOWWINDOW = 0x00000001
_SW_HIDE = 0


def hidden(**kwargs: Any) -> dict[str, Any]:
    """Popen/run arguments for a child process that nobody is meant to see: *kwargs* (usually none) plus, on
    Windows, no console window. On macOS and Linux it returns *kwargs* unchanged.

    Why this exists. Freehand's background server and the programs it starts (git, npm, the Codex CLI, bash, hooks,
    MCP servers) are console programs. A console program started without a console of its own to inherit makes
    Windows open a new, visible one: the black cmd window that flashed while Settings -> Usage fetched its data.
    `codex.cmd` and `npx.cmd` are batch files, so they start cmd.exe first and flash the same way.

    What it does. CREATE_NO_WINDOW gives the child a console that has no window, and everything the child starts
    inherits that console, so a hidden bash can run any number of console programs without a flash. STARTUPINFO with
    SW_HIDE is added as well, for what honors it (shell=True, batch files).

    CREATE_NO_WINDOW and DETACHED_PROCESS exclude each other: Windows ignores CREATE_NO_WINDOW when DETACHED_PROCESS
    is set, and a detached process has no console at all, so each console program it starts would open its own
    window. So DETACHED_PROCESS is removed here, and the other flags (CREATE_NEW_PROCESS_GROUP) are kept. The
    child still outlives its parent: a console of its own does not tie it to the parent's.

    Use it for children that run in the background. (no_console() is the same without SW_HIDE, for programs that
    show a window on purpose.) Do not use it where the person works in the process: an editor
    in their terminal, `freehand update`, the Freehand re-start in the same terminal (they need the console they
    are in), or a terminal tab (those get a native Windows ConPTY). A GUI program started on purpose (explorer.exe)
    needs no console flag either, and SW_HIDE would hide its window."""
    out = no_console(**kwargs)
    if WINDOWS and out.get("startupinfo") is None:
        info = subprocess.STARTUPINFO()                       # type: ignore[attr-defined]
        info.dwFlags |= _STARTF_USESHOWWINDOW
        info.wShowWindow = _SW_HIDE
        out["startupinfo"] = info
    return out


def no_console(**kwargs: Any) -> dict[str, Any]:
    """Like hidden(), without the SW_HIDE start-up flag: no console window for the child, and its own window (an
    editor or file manager the person asked for) is shown as usual. *kwargs* unchanged on macOS and Linux."""
    if not WINDOWS:
        return kwargs
    out = dict(kwargs)
    out["creationflags"] = (int(out.get("creationflags") or 0) & ~_DETACHED_PROCESS) | _CREATE_NO_WINDOW
    return out


def hide_own_console() -> bool:
    """Windows: hide this process's console window, if it has a visible one. For the background server and the
    command that starts it for the desktop app, which are started without one (CREATE_NO_WINDOW, DETACHED_PROCESS):
    should a console host or default terminal show one anyway, it goes at once. True when a window was hidden.
    Nothing on macOS and Linux."""
    if not WINDOWS:
        return False
    try:
        import ctypes
        window = ctypes.windll.kernel32.GetConsoleWindow()         # type: ignore[attr-defined]
        if window and ctypes.windll.user32.IsWindowVisible(window):  # type: ignore[attr-defined]
            ctypes.windll.user32.ShowWindow(window, _SW_HIDE)        # type: ignore[attr-defined]
            return True
    except (AttributeError, OSError):
        pass
    return False


def new_group_kwargs() -> dict[str, Any]:
    """Popen arguments that put a command in a group of its own, so that it and what it starts can be stopped
    together: a new session on POSIX; a new process group without a console window on Windows (see hidden())."""
    if WINDOWS:
        return hidden(creationflags=_CREATE_NEW_PROCESS_GROUP)
    return {"start_new_session": True}


def detached_kwargs() -> dict[str, Any]:
    """Popen arguments for a background server that outlives the process that started it. On Windows it is a new
    process group with a console of its own that has no window, not DETACHED_PROCESS, so that the console programs
    the server starts have a console to inherit instead of each opening a visible one (see hidden())."""
    if WINDOWS:
        return {**hidden(creationflags=_CREATE_NEW_PROCESS_GROUP), "close_fds": True}
    return {"start_new_session": True}


def _taskkill(pid: int) -> None:
    done = subprocess.run(["taskkill", "/T", "/F", "/PID", str(pid)], stdin=subprocess.DEVNULL,
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, **hidden())
    if done.returncode == 128:                    # "process not found"
        raise ProcessLookupError(pid)


def kill_group(pid: int) -> None:
    """Kill a process started with new_group_kwargs() and everything it started: SIGKILL to its process group on
    POSIX; `taskkill /T /F` (the whole tree) on Windows. Raises ProcessLookupError when it is gone, as killpg does."""
    if WINDOWS:
        _taskkill(pid)
    else:
        os.killpg(pid, signal.SIGKILL)


def stop_group(pid: int) -> None:
    """Ask a group to stop: SIGTERM on POSIX; CTRL_BREAK_EVENT on Windows (its group was made with
    CREATE_NEW_PROCESS_GROUP). Raises OSError when it is gone."""
    if WINDOWS:
        os.kill(pid, signal.CTRL_BREAK_EVENT)     # type: ignore[attr-defined]
    else:
        os.killpg(pid, signal.SIGTERM)


def hangup_group(pid: int) -> None:
    """A terminal closing: SIGHUP to the group on POSIX; on Windows the console closing is a tree kill."""
    if WINDOWS:
        _taskkill(pid)
    else:
        os.killpg(pid, signal.SIGHUP)


def open_folder_argv(folder: str) -> list[str]:
    if sys.platform == "darwin":
        return ["/usr/bin/open", folder]
    if WINDOWS:
        return ["explorer.exe", folder]
    return ["xdg-open", folder]


def default_editor() -> str:
    if WINDOWS:
        return "notepad"
    return "nano" if shutil.which("nano") else "vi"


def replace(src: str | os.PathLike[str], dst: str | os.PathLike[str], attempts: int = 20) -> None:
    """os.replace; on Windows retried for a moment while another process (or a virus scanner) has the target open,
    which makes Windows refuse the rename."""
    for attempt in range(attempts if WINDOWS else 1):
        try:
            os.replace(src, dst)
            return
        except PermissionError:
            if not WINDOWS or attempt == attempts - 1:
                raise
            time.sleep(0.05)


class WinFcntl:
    """The part of fcntl's flock() that Freehand uses, for Windows, with msvcrt byte-range locks.

    Windows locks are mandatory, so the lock covers one byte far past the end of the file, where no reader looks.
    Windows has no shared locks: LOCK_SH is taken as exclusive; Freehand only takes it for a moment, to see whether
    another process holds the lock. A failed non-blocking attempt raises BlockingIOError, as fcntl does."""
    LOCK_SH, LOCK_EX, LOCK_NB, LOCK_UN = 1, 2, 4, 8
    OFFSET = 0x7FFFFFFE

    @classmethod
    def flock(cls, f: Any, operation: int) -> None:
        import msvcrt  # type: ignore[import-not-found]
        fd = f if isinstance(f, int) else f.fileno()
        here = os.lseek(fd, 0, os.SEEK_CUR)
        try:
            os.lseek(fd, cls.OFFSET, os.SEEK_SET)
            if operation & cls.LOCK_UN:
                try:
                    msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
                except OSError:
                    pass
                return
            while True:
                try:
                    msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
                    return
                except OSError:
                    if operation & cls.LOCK_NB:
                        raise BlockingIOError("the file is locked by another process") from None
                    time.sleep(0.05)
                    os.lseek(fd, cls.OFFSET, os.SEEK_SET)
        finally:
            os.lseek(fd, here, os.SEEK_SET)


def fcntl_module() -> Any:
    """fcntl on POSIX, WinFcntl on Windows, None elsewhere."""
    try:
        import fcntl
        return fcntl
    except ImportError:
        return WinFcntl if WINDOWS else None
