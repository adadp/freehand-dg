"""The unofficial Windows port's platform layer, run on any OS with Windows mocked in (freehand.runtime.oscompat,
freehand.terminals, and the call sites that use them). POSIX behaviour must stay exactly what it was."""
from __future__ import annotations

import os
import shutil
import signal
import subprocess
import sys
import types
from pathlib import Path, PureWindowsPath

import pytest

from freehand.runtime import oscompat


class FakeStartupInfo:
    def __init__(self):
        self.dwFlags, self.wShowWindow = 0, 1


@pytest.fixture
def windows(monkeypatch):
    monkeypatch.setattr(oscompat, "WINDOWS", True)
    for name, value in (("CREATE_NEW_PROCESS_GROUP", 0x200), ("CREATE_NO_WINDOW", 0x08000000),
                        ("DETACHED_PROCESS", 0x8)):
        monkeypatch.setattr(subprocess, name, value, raising=False)
    monkeypatch.setattr(signal, "CTRL_BREAK_EVENT", 1, raising=False)
    monkeypatch.setattr(subprocess, "STARTUPINFO", FakeStartupInfo, raising=False)
    return monkeypatch


# ---- POSIX is unchanged ------------------------------------------------------------------------------------------ #
@pytest.mark.skipif(sys.platform == "win32", reason="POSIX behaviour")
def test_posix_behaviour_is_what_it_was(monkeypatch):
    assert oscompat.WINDOWS is False
    assert oscompat.new_group_kwargs() == {"start_new_session": True}
    assert oscompat.detached_kwargs() == {"start_new_session": True}
    assert oscompat.bash_path() == (shutil.which("bash") or shutil.which("sh") or "bash")
    assert oscompat.bash_argv("echo hi") == [oscompat.bash_path(), "-lc", "echo hi"]
    calls = []
    monkeypatch.setattr(os, "killpg", lambda pid, sig: calls.append((pid, sig)))
    oscompat.kill_group(42)
    oscompat.stop_group(43)
    oscompat.hangup_group(44)
    assert calls == [(42, signal.SIGKILL), (43, signal.SIGTERM), (44, signal.SIGHUP)]
    import fcntl
    assert oscompat.fcntl_module() is fcntl


@pytest.mark.skipif(sys.platform == "win32", reason="POSIX behaviour")
def test_posix_process_group_is_really_killed(tmp_path):
    proc = subprocess.Popen(oscompat.bash_argv("sleep 30 & sleep 30; wait"), **oscompat.new_group_kwargs())
    oscompat.kill_group(proc.pid)
    assert proc.wait(5) == -signal.SIGKILL
    with pytest.raises(ProcessLookupError):
        oscompat.kill_group(proc.pid)


# ---- finding Git for Windows' bash -------------------------------------------------------------------------------- #
def fake_fs(*present):
    files = {str(PureWindowsPath(p)) for p in present}
    return lambda p: str(PureWindowsPath(p)) in files


def test_git_bash_from_freehand_bash_wins():
    found = oscompat.find_git_bash({"FREEHAND_BASH": r"D:\tools\bash.exe"}, registry=lambda: [],
                                   which=lambda name: None, exists=fake_fs(r"D:\tools\bash.exe"))
    assert found == r"D:\tools\bash.exe"
    assert oscompat.find_git_bash({"FREEHAND_BASH": r"D:\gone.exe"}, registry=lambda: [], which=lambda n: None,
                                  exists=fake_fs()) is None


def test_git_bash_from_registry():
    found = oscompat.find_git_bash({}, registry=lambda: [r"E:\Git"], which=lambda name: None,
                                   exists=fake_fs(r"E:\Git\bin\bash.exe"))
    assert PureWindowsPath(found) == PureWindowsPath(r"E:\Git\bin\bash.exe")


def test_git_bash_beside_git_on_path():
    found = oscompat.find_git_bash({}, registry=lambda: [], which=lambda n: r"F:\Git\cmd\git.exe" if n == "git" else None,
                                   exists=fake_fs(r"F:\Git\bin\bash.exe"))
    assert PureWindowsPath(found) == PureWindowsPath(r"F:\Git\bin\bash.exe")


def test_git_bash_never_the_wsl_launcher(monkeypatch):
    monkeypatch.setattr(oscompat, "_is_wsl_launcher", lambda p: "System32" in p or "WindowsApps" in p)
    env = {"ProgramFiles": r"C:\Program Files"}
    wsl = r"C:\Windows\System32\bash.exe"
    found = oscompat.find_git_bash(env, registry=lambda: [], which=lambda n: wsl if n == "bash" else None,
                                   exists=fake_fs(wsl, r"C:\Program Files\Git\bin\bash.exe"))
    assert PureWindowsPath(found) == PureWindowsPath(r"C:\Program Files\Git\bin\bash.exe")
    assert oscompat.find_git_bash({}, registry=lambda: [], which=lambda n: wsl if n == "bash" else None,
                                  exists=fake_fs(wsl)) is None


def test_git_bash_per_user_install():
    env = {"LOCALAPPDATA": r"C:\Users\sam\AppData\Local"}
    found = oscompat.find_git_bash(env, registry=lambda: [], which=lambda n: None,
                                   exists=fake_fs(r"C:\Users\sam\AppData\Local\Programs\Git\bin\bash.exe"))
    assert found and found.endswith("bash.exe") and "Programs" in found


def test_missing_git_bash_is_a_clear_error(windows):
    windows.setattr(oscompat, "find_git_bash", lambda *a, **k: None)
    with pytest.raises(oscompat.BashNotFound, match="Git for Windows"):
        oscompat.bash_path()


def test_windows_bash_argv(windows):
    windows.setattr(oscompat, "find_git_bash", lambda *a, **k: r"C:\Program Files\Git\bin\bash.exe")
    assert oscompat.bash_argv("ls") == [r"C:\Program Files\Git\bin\bash.exe", "-lc", "ls"]
    assert oscompat.bash_argv("ls", login=False)[1] == "-c"


# ---- process groups and trees ------------------------------------------------------------------------------------ #
def test_windows_group_flags(windows):
    flags = oscompat.new_group_kwargs()["creationflags"]
    assert flags & 0x200 and flags & 0x08000000 and "start_new_session" not in oscompat.new_group_kwargs()
    detached = oscompat.detached_kwargs()["creationflags"]
    # no DETACHED_PROCESS: with it Windows ignores CREATE_NO_WINDOW and every console child opens its own window
    assert detached & 0x200 and detached & 0x08000000 and not detached & 0x8


def test_windows_kill_is_a_tree_kill(windows):
    runs = []

    def run(argv, **kwargs):
        runs.append(argv)
        return types.SimpleNamespace(returncode=128 if argv[-1] == "7" else 0)
    windows.setattr(oscompat.subprocess, "run", run)
    oscompat.kill_group(1234)
    assert runs[-1] == ["taskkill", "/T", "/F", "/PID", "1234"]
    with pytest.raises(ProcessLookupError):
        oscompat.kill_group(7)
    oscompat.hangup_group(55)
    assert runs[-1][-1] == "55"


def test_windows_stop_is_ctrl_break(windows):
    sent = []
    windows.setattr(oscompat.os, "kill", lambda pid, sig: sent.append((pid, sig)))
    oscompat.stop_group(99)
    assert sent == [(99, signal.CTRL_BREAK_EVENT)]


def test_open_folder_and_editor(windows):
    windows.setattr(oscompat.sys, "platform", "win32")
    assert oscompat.open_folder_argv(r"C:\work") == ["explorer.exe", r"C:\work"]
    assert oscompat.default_editor() == "notepad"


def test_replace_retries_on_windows_sharing_violation(windows, tmp_path):
    attempts = []
    real = os.replace

    def flaky(src, dst):
        attempts.append(1)
        if len(attempts) < 3:
            raise PermissionError("in use")
        real(src, dst)
    windows.setattr(oscompat.os, "replace", flaky)
    windows.setattr(oscompat.time, "sleep", lambda s: None)
    (tmp_path / "a").write_text("new")
    oscompat.replace(tmp_path / "a", tmp_path / "b")
    assert (tmp_path / "b").read_text() == "new" and len(attempts) == 3


# ---- locks ------------------------------------------------------------------------------------------------------- #
class FakeMsvcrt:
    """msvcrt.locking for the tests: byte-range locks per file, owned by a descriptor, at its current offset."""
    LK_UNLCK, LK_LOCK, LK_NBLCK, LK_RLCK, LK_NBRLCK = 0, 1, 2, 3, 4

    def __init__(self) -> None:
        self.held: dict[tuple[int, int], int] = {}

    def locking(self, fd, mode, nbytes):
        key = (os.fstat(fd).st_ino, os.lseek(fd, 0, os.SEEK_CUR))
        if mode == self.LK_UNLCK:
            if self.held.get(key) != fd:
                raise OSError("not locked")
            del self.held[key]
        elif key in self.held and self.held[key] != fd:
            raise OSError(36, "locked")
        else:
            self.held[key] = fd


def test_win_flock_semantics(monkeypatch, tmp_path):
    fake = FakeMsvcrt()
    monkeypatch.setitem(sys.modules, "msvcrt", fake)
    lock = oscompat.WinFcntl
    path = tmp_path / "session.lock"
    with open(path, "a+") as mine, open(path, "a+") as theirs:
        mine.write("x")
        mine.flush()
        mine.seek(1)
        lock.flock(mine, lock.LOCK_EX | lock.LOCK_NB)
        assert mine.tell() == 1                             # the position is kept
        assert list(fake.held)[0][1] == lock.OFFSET         # far past the end, where no reader looks
        with pytest.raises(BlockingIOError):
            lock.flock(theirs, lock.LOCK_EX | lock.LOCK_NB)
        fd = os.open(path, os.O_RDONLY)                     # control.locked_elsewhere's way of looking
        try:
            with pytest.raises(OSError):
                lock.flock(fd, lock.LOCK_SH | lock.LOCK_NB)
        finally:
            os.close(fd)
        lock.flock(mine, lock.LOCK_UN)
        lock.flock(theirs, lock.LOCK_SH | lock.LOCK_NB)
        lock.flock(theirs, lock.LOCK_UN)
        assert not fake.held


def test_fcntl_module_on_windows(monkeypatch):
    monkeypatch.setattr(oscompat, "WINDOWS", True)
    monkeypatch.setitem(sys.modules, "fcntl", None)        # import fcntl raises ImportError, as on Windows
    assert oscompat.fcntl_module() is oscompat.WinFcntl


def test_session_lock_works_with_the_windows_locks(isolated_home, tmp_path):
    """The native lock shared by workbench and session deletion must see a live turn."""
    from freehand import session, workbench
    from freehand.runtime import osutil
    d = session.create(None, interactive=True)
    lock = session.session_lock_path(d)
    lock.parent.mkdir(parents=True, exist_ok=True)
    assert workbench.locked(d) is False
    with lock.open("a+") as held:
        osutil.lock(held, exclusive=True, blocking=False)
        try:
            assert workbench.locked(d) is True
            with pytest.raises(RuntimeError, match="working"):
                with session.locked(d):
                    pytest.fail("allowed a second lock")
        finally:
            osutil.unlock(held)
    assert workbench.locked(d) is False


# ---- call sites -------------------------------------------------------------------------------------------------- #
def test_hooks_use_git_bash_on_windows(windows, tmp_path):
    from freehand import hooks
    from freehand.runtime import osutil
    windows.setattr(osutil, "WINDOWS", True)
    windows.setattr(osutil, "find_bash", lambda: r"C:\Git\bin\bash.exe")
    seen = {}
    def run(argv, **kwargs):
        seen.update(argv=argv, **kwargs)
        return types.SimpleNamespace(returncode=0)
    windows.setattr(subprocess, "run", run)
    assert hooks._run_shell_json("echo hi", {}, 2, tmp_path)[0] == 0
    assert seen["argv"][:2] == [r"C:\Git\bin\bash.exe", "-c"]
    assert seen["env"][osutil.COMMAND_ENV] == "echo hi" and not seen["shell"]
    assert seen["creationflags"] & subprocess.CREATE_NO_WINDOW


@pytest.mark.skipif(sys.platform == "win32", reason="POSIX behaviour")
def test_hooks_use_the_system_shell_on_posix(monkeypatch, tmp_path):
    from freehand import hooks
    seen = {}
    def run(argv, **kwargs):
        seen.update(argv=argv, **kwargs)
        return types.SimpleNamespace(returncode=0)
    monkeypatch.setattr(subprocess, "run", run)
    assert hooks._run_shell_json("echo hi", {}, 2, tmp_path)[0] == 0
    assert seen["argv"] == "echo hi" and seen["shell"] is True


def test_mcp_command_with_a_windows_path(windows):
    from freehand import workbench
    from freehand.runtime import osutil
    windows.setattr(osutil, "WINDOWS", True)
    argv, env = workbench.parse_mcp(r'C:\Tools\mcp\server.exe --root "C:\My Projects\x"', "A=1")
    assert argv == [r"C:\Tools\mcp\server.exe", "--root", r"C:\My Projects\x"] and env == {"A": "1"}


def test_session_environment_names_git_bash(windows, tmp_path):
    from freehand import session
    windows.setattr(subprocess, "run", lambda *a, **k: types.SimpleNamespace(returncode=1, stdout="", stderr=""))
    text = session.environment(tmp_path)
    assert "Git Bash" in text


def test_run_shell_uses_the_platform_layer(monkeypatch, tmp_path):
    from freehand import inputs
    seen = {}

    class P:
        pid, returncode = 1, 0
        stdout = types.SimpleNamespace(read1=lambda n: b"")

        def wait(self, *a):
            return 0

    def popen(argv, **kwargs):
        seen.update(argv=argv, **kwargs)
        return P()
    monkeypatch.setattr(oscompat, "WINDOWS", True)
    monkeypatch.setattr(oscompat, "find_git_bash", lambda *a, **k: r"C:\Git\bin\bash.exe")
    for name, value in (("CREATE_NEW_PROCESS_GROUP", 0x200), ("CREATE_NO_WINDOW", 0x08000000)):
        monkeypatch.setattr(subprocess, name, value, raising=False)
    monkeypatch.setattr(subprocess, "STARTUPINFO", FakeStartupInfo, raising=False)
    monkeypatch.setattr(inputs.osutil, "WINDOWS", True)
    monkeypatch.setattr(inputs.osutil, "find_bash", lambda: r"C:\Git\bin\bash.exe")
    monkeypatch.setattr(inputs.osutil, "popen", popen)
    assert inputs.run_shell("dir", tmp_path)[0] == 0
    assert seen["argv"][:2] == [r"C:\Git\bin\bash.exe", "-lc"]
    assert seen["env"][inputs.osutil.COMMAND_ENV] == "dir" and seen["cwd"] == tmp_path


# ---- terminals --------------------------------------------------------------------------------------------------- #
class FakeNativePty:
    def __init__(self, argv, cwd, env, rows, cols):
        self.argv, self.cwd, self.env, self.size = argv, cwd, env, (rows, cols)
        self.exitstatus = None
        self.chunks, self.written = [b"hello ", b"world"], []
        self.disposed = False

    def read(self, size):
        if self.chunks:
            return self.chunks.pop(0)
        import time
        while self.exitstatus is None:
            time.sleep(0.01)
        return b""

    def write(self, data):
        self.written.append(data)
        return len(data)

    def resize(self, rows, cols):
        self.size = (rows, cols)

    def poll(self):
        return self.exitstatus

    def close(self):
        self.exitstatus = 1

    def wait(self):
        return self.exitstatus

    def dispose(self):
        self.disposed = True


@pytest.mark.skipif(sys.platform != "win32", reason="native Windows terminal selection")
def test_windows_terminal(monkeypatch, tmp_path):
    import time
    from freehand import terminals, winpty
    made = []
    monkeypatch.setattr(terminals.osutil, "find_bash", lambda: r"C:\Git\bin\bash.exe")
    monkeypatch.setattr(winpty, "ConPty", lambda *a: made.append(FakeNativePty(*a)) or made[-1])
    monkeypatch.delenv("FREEHAND_TERMINAL_SHELL", raising=False)
    monkeypatch.delenv("SHELL", raising=False)
    term = terminals.Terminal(tmp_path, "s1")
    pty = made[0]
    try:
        assert pty.argv == [r"C:\Git\bin\bash.exe", "--login", "-i"] and pty.cwd == str(tmp_path)
        assert pty.env["TERM"] == "xterm-256color" and pty.env["CHERE_INVOKING"] == "1"
        end = time.monotonic() + 2
        while "world" not in term.read()["output"] and time.monotonic() < end:
            time.sleep(0.01)
        state = term.read()
        assert state["output"] == "hello world" and state["exit"] is None and state["owner"] == "s1"
        term.write("ls\r")
        assert pty.written == [b"ls\r"]
        term.resize(1000, 1)
        assert pty.size == (1000, 1)
        size = winpty._size(*pty.size)
        assert (size.X, size.Y) == (10, 200)
        with pytest.raises(ValueError, match="64 KB"):
            term.write("x" * 70000)
    finally:
        term.close()
    assert term.read()["exit"] == 1
    with pytest.raises(ValueError, match="exited"):
        term.write("again")
    end = time.monotonic() + 2
    while not pty.disposed and time.monotonic() < end:
        time.sleep(0.01)
    assert pty.disposed


def test_windows_terminal_shell_choice(monkeypatch):
    from freehand import terminals
    monkeypatch.setenv("FREEHAND_TERMINAL_SHELL", "pwsh.exe")
    monkeypatch.setattr(terminals.osutil, "resolve_command", lambda argv: argv)
    assert terminals.windows_shell() == ["pwsh.exe"]
    monkeypatch.delenv("FREEHAND_TERMINAL_SHELL")
    monkeypatch.delenv("SHELL", raising=False)
    monkeypatch.setattr(terminals.osutil, "find_bash", lambda: None)
    monkeypatch.setattr(shutil, "which", lambda name: "powershell.exe" if name == "powershell" else None)
    assert terminals.windows_shell() == ["powershell.exe", "-NoLogo"]


def test_windows_bundle_uses_native_conpty_and_no_legacy_dependency():
    import runpy
    root = Path(__file__).resolve().parents[1]
    args = runpy.run_path(str(root / "desktop/scripts/bundle-cli.py"))["pyinstaller_args"]("win32")
    assert "freehand.winpty" in args and "freehand.terminals_win" not in args and "winpty" not in args
    assert not (root / "src/freehand/terminals_win.py").exists()
    assert "pywinpty" not in (root / "pyproject.toml").read_text(encoding="utf-8")
    assert "pywinpty" not in (root / "uv.lock").read_text(encoding="utf-8")


def test_runtime_still_loads_on_its_own(tmp_path):
    """The runtime folder is copied into task containers and run as a script: oscompat must go with it."""
    import importlib.util
    root = Path(__file__).resolve().parent.parent / "src" / "freehand" / "runtime"
    done = subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0, sys.argv[1]); import agent; "
                           "print(agent._osutil.__name__)", str(root)], capture_output=True, text=True,
                          cwd=tmp_path, env={**os.environ, "PYTHONPATH": ""})
    assert done.returncode == 0, done.stderr
    assert done.stdout.strip() == "osutil"
    assert importlib.util.find_spec("freehand.runtime.oscompat") is not None


def test_wsl_launcher_is_recognised():
    assert oscompat._is_wsl_launcher(r"C:\Windows\System32\bash.exe")
    assert oscompat._is_wsl_launcher(r"C:\Users\sam\AppData\Local\Microsoft\WindowsApps\bash.exe")
    assert not oscompat._is_wsl_launcher(r"C:\Program Files\Git\bin\bash.exe")
