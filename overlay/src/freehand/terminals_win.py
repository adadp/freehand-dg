"""User-operated terminals on Windows (unofficial Windows port): ConPTY through pywinpty, with the same interface
as terminals.Terminal. They do not send commands or output to the agent."""
from __future__ import annotations

import os
import threading
import time
import uuid
from pathlib import Path
from typing import Any

from freehand.runtime import oscompat


def terminal_shell(env: dict[str, str] | None = None) -> list[str]:
    """FREEHAND_TERMINAL_SHELL (a full command line), else Git Bash as a login shell, else PowerShell."""
    env = os.environ if env is None else env
    named = env.get("FREEHAND_TERMINAL_SHELL")
    if named:
        return [named]
    bash = oscompat.find_git_bash(env)
    if bash:
        return [bash, "--login", "-i"]
    return ["powershell.exe", "-NoLogo"]


class _Process:
    """What the workbench reads of a terminal's process: poll() and wait(), like subprocess.Popen."""

    def __init__(self, pty: Any) -> None:
        self.pty = pty
        self.pid = pty.pid

    def poll(self) -> int | None:
        if self.pty.isalive():
            return None
        status = self.pty.exitstatus
        return 0 if status is None else int(status)

    def wait(self, timeout: float | None = None) -> int:
        end = None if timeout is None else time.monotonic() + timeout
        while self.poll() is None:
            if end is not None and time.monotonic() > end:
                import subprocess
                raise subprocess.TimeoutExpired("terminal", timeout or 0)
            time.sleep(0.05)
        return int(self.poll() or 0)


class Terminal:
    def __init__(self, cwd: Path, owner: str, spawn: Any = None) -> None:
        if spawn is None:
            try:
                from winpty import PtyProcess  # type: ignore[import-not-found]
            except ImportError:
                raise ValueError("Integrated terminals on Windows need the pywinpty package.") from None
            spawn = PtyProcess.spawn
        self.id, self.owner, self.cwd, self.name = uuid.uuid4().hex, owner, str(cwd), ""
        self.lock = threading.Lock()
        self.output, self.offset = "", 0
        self.started = time.time()
        env = {**os.environ, "TERM": "xterm-256color", "COLORTERM": "truecolor", "CHERE_INVOKING": "1"}
        # CHERE_INVOKING keeps Git Bash's login profile from changing to the home folder
        self.pty = spawn(terminal_shell(), cwd=str(cwd), env=env, dimensions=(30, 100))
        self.process = _Process(self.pty)
        threading.Thread(target=self._read, daemon=True, name="freehand-terminal").start()

    def _read(self) -> None:
        try:
            while True:
                try:
                    data = self.pty.read(16384)
                except EOFError:
                    break
                if not data:
                    if not self.pty.isalive():
                        break
                    time.sleep(0.01)
                    continue
                with self.lock:
                    self.output += data
                    cut = max(0, len(self.output) - 1_000_000)
                    self.output = self.output[cut:]
                    self.offset += cut
        except OSError:
            pass

    def read(self, after: int = 0) -> dict[str, Any]:
        with self.lock:
            return {"id": self.id, "cwd": self.cwd, "owner": self.owner, "started": self.started, "name": self.name,
                    "output": self.output[max(0, after - self.offset):], "reset": after < self.offset,
                    "cursor": self.offset + len(self.output), "exit": self.process.poll()}

    def write(self, text: str) -> None:
        if self.process.poll() is not None:
            raise ValueError("This terminal has exited. Start a new terminal.")
        if len(text.encode()) > 65536:
            raise ValueError("Terminal input is limited to 64 KB.")
        try:
            self.pty.write(text)
        except (OSError, EOFError):
            raise ValueError("This terminal has closed.") from None

    def resize(self, rows: int, cols: int) -> None:
        if self.process.poll() is None:
            self.pty.setwinsize(max(2, min(rows, 200)), max(10, min(cols, 500)))

    def close(self) -> None:
        if self.process.poll() is not None:
            return
        try:
            oscompat.kill_group(self.process.pid)  # the shell and everything started in it
        except ProcessLookupError:
            pass
        try:
            self.pty.terminate(force=True)
        except Exception:  # noqa: BLE001
            pass
        try:
            self.process.wait(timeout=2)
        except Exception:  # noqa: BLE001
            pass
