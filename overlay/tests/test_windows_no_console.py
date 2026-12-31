"""No console window flashes on Windows: every child process that nobody is meant to see starts hidden.

Windows is mocked (the flags are plain integers), so this runs on Linux and macOS as well."""
from __future__ import annotations

import ast
import subprocess
import sys
import types
from pathlib import Path

import pytest

from freehand.runtime import oscompat, osutil

NO_WINDOW, NEW_GROUP, DETACHED, SW_HIDE, USE_SHOW = 0x08000000, 0x200, 0x8, 0, 1


class FakeStartupInfo:
    def __init__(self):
        self.dwFlags, self.wShowWindow = 0, 1


@pytest.fixture
def windows(monkeypatch):
    monkeypatch.setattr(oscompat, "WINDOWS", True)
    monkeypatch.setattr(osutil, "WINDOWS", True)
    monkeypatch.setattr(osutil, "find_bash", lambda: r"C:\Git\bin\bash.exe")
    for name, value in (("CREATE_NEW_PROCESS_GROUP", NEW_GROUP), ("CREATE_NO_WINDOW", NO_WINDOW),
                        ("DETACHED_PROCESS", DETACHED)):
        monkeypatch.setattr(subprocess, name, value, raising=False)
    monkeypatch.setattr(subprocess, "STARTUPINFO", FakeStartupInfo, raising=False)
    monkeypatch.setattr(oscompat, "find_git_bash", lambda *a, **k: r"C:\Git\bin\bash.exe")
    return monkeypatch


def assert_hidden(kwargs: dict) -> None:
    assert kwargs["creationflags"] & NO_WINDOW, kwargs
    assert not kwargs["creationflags"] & DETACHED, kwargs
    info = kwargs["startupinfo"]
    assert info.dwFlags & USE_SHOW and info.wShowWindow == SW_HIDE


class Stop(Exception):
    pass


def record(monkeypatch, name: str = "Popen", result=None):
    """Replace subprocess.<name> with a function that remembers its keyword arguments."""
    seen: list[dict] = []

    def fake(argv, **kwargs):
        seen.append(kwargs)
        if result is None:
            raise Stop
        return result
    monkeypatch.setattr(subprocess, name, fake)
    return seen


# ---- the helper -------------------------------------------------------------------------------------------------- #
@pytest.mark.skipif(sys.platform == "win32", reason="POSIX behaviour")
def test_nothing_changes_on_posix():
    assert oscompat.hidden() == {} and oscompat.no_console() == {}
    assert oscompat.hidden(cwd="x") == {"cwd": "x"}
    assert oscompat.new_group_kwargs() == {"start_new_session": True}
    assert oscompat.detached_kwargs() == {"start_new_session": True}


def test_hidden_merges_the_flags(windows):
    out = oscompat.hidden(creationflags=NEW_GROUP, cwd="x")
    assert out["creationflags"] == NEW_GROUP | NO_WINDOW and out["cwd"] == "x"
    assert_hidden(out)
    assert_hidden(oscompat.hidden())


def test_detached_and_no_window_exclude_each_other(windows):
    """DETACHED_PROCESS would make Windows ignore CREATE_NO_WINDOW, so it is removed: the other flags stay."""
    out = oscompat.hidden(creationflags=DETACHED | NEW_GROUP)
    assert out["creationflags"] == NEW_GROUP | NO_WINDOW


def test_hidden_keeps_a_startupinfo_the_caller_made(windows):
    mine = FakeStartupInfo()
    assert oscompat.hidden(startupinfo=mine)["startupinfo"] is mine


def test_no_console_leaves_the_childs_own_window_alone(windows):
    out = oscompat.no_console()
    assert out["creationflags"] & NO_WINDOW and "startupinfo" not in out


def test_the_background_server_has_a_hidden_console_of_its_own(windows):
    kwargs = oscompat.detached_kwargs()
    assert kwargs["creationflags"] == NEW_GROUP | NO_WINDOW and kwargs["close_fds"] is True
    assert_hidden(kwargs)
    assert_hidden(oscompat.new_group_kwargs())


def test_taskkill_is_hidden(windows):
    seen = record(windows, "run", types.SimpleNamespace(returncode=0))
    oscompat.kill_group(5)
    assert_hidden(seen[0])


# ---- the main call sites ----------------------------------------------------------------------------------------- #
def test_git_calls_are_hidden(windows, tmp_path):
    from freehand import inputs, session, snapshots, workbench
    done = types.SimpleNamespace(returncode=1, stdout="", stderr="")
    seen = record(windows, "run", done)
    session.git_root(tmp_path)
    inputs.FileIndex(tmp_path)._scan(tmp_path)
    snap = snapshots.Snapshots.__new__(snapshots.Snapshots)
    snap.workdir, snap.git_dir = tmp_path, tmp_path / "x.git"
    snap._has_commit(".")
    workbench.filters(tmp_path)
    with pytest.raises(workbench.WorkbenchError):
        workbench.run(tmp_path, ["git", "status"])
    assert len(seen) >= 4
    for kwargs in seen:
        assert_hidden(kwargs)


def test_the_usage_lookup_is_hidden(windows):
    """Settings -> Usage ("Check usage") starts codex, which is codex.cmd on Windows and so starts cmd.exe."""
    from freehand import limits
    seen = record(windows)
    with pytest.raises(Stop):
        limits._rpc(["codex.cmd", "app-server"], [], 1)
    assert_hidden(seen[0])
    windows.setattr(limits, "find_npm", lambda: "npm.cmd")
    seen = record(windows, "run")
    with pytest.raises(Stop):
        limits.install_codex()
    assert_hidden(seen[0])


def test_codex_is_found_in_the_npm_folder_on_windows(windows, tmp_path):
    from freehand import limits
    npm = tmp_path / "npm"
    npm.mkdir()
    (npm / "codex.cmd").write_text("@echo off\n")
    (npm / "codex.cmd").chmod(0o755)
    windows.setenv("APPDATA", str(tmp_path))
    windows.setattr(limits.shutil, "which", lambda name, **k: None)
    assert limits.find_codex() == str(npm / "codex.cmd")


def test_hooks_are_hidden(windows, tmp_path):
    from freehand import hooks
    windows.setattr(hooks, "configured", lambda event: [{"command": "echo hi", "timeout_s": 5}])
    seen = record(windows, "run", types.SimpleNamespace(returncode=0))
    hooks.run_event("x", {}, tmp_path)
    assert_hidden(seen[0])


def test_mcp_servers_are_hidden(windows):
    from freehand import mcp
    windows.setattr(mcp.shutil, "which", lambda name, **k: r"C:\nodejs\npx.cmd")
    seen = record(windows)
    with pytest.raises(mcp.McpError):
        try:
            mcp.Stdio({"command": "npx", "args": ["-y", "server"]})
        except Stop:
            raise mcp.McpError("stopped") from None
    assert seen[0]["creationflags"] & NO_WINDOW and not seen[0]["creationflags"] & DETACHED


def test_mcp_resolves_npx_to_the_batch_file(windows):
    from freehand import mcp
    windows.setattr(mcp.shutil, "which", lambda name, **k: r"C:\nodejs\npx.cmd")
    argv = []

    def popen(a, **kwargs):
        argv.extend(a)
        raise OSError("stop")
    windows.setattr(subprocess, "Popen", popen)
    with pytest.raises(mcp.McpError):
        mcp.Stdio({"command": "npx", "args": ["-y", "server"]})
    assert argv[0] == r"C:\nodejs\npx.cmd"


def test_the_copilot_bridge_is_hidden(windows, tmp_path):
    from freehand.runtime import copilot
    windows.setenv("FREEHAND_HOME", str(tmp_path))
    windows.setattr(copilot, "available", lambda: True)
    seen = record(windows)
    with pytest.raises(Stop):
        copilot.Bridge().start()
    assert seen[0]["creationflags"] & NO_WINDOW and not seen[0]["creationflags"] & DETACHED
    assert "start_new_session" not in seen[0]


def test_the_bash_tools_are_hidden(windows, tmp_path):
    """The model's bash tool and the person's !command: Git Bash starts without a console window, and so does
    everything it starts (they inherit its hidden console)."""
    from freehand import inputs
    windows.setattr(osutil, "_kernel32", lambda: types.SimpleNamespace(CreateJobObjectW=lambda *a: 1, CloseHandle=lambda *a: None))
    seen = record(windows)
    with pytest.raises(Stop):
        inputs.run_shell("dir", tmp_path)
    assert seen[0]["creationflags"] & NO_WINDOW and not seen[0]["creationflags"] & DETACHED
    # The upstream primitive starts suspended until assigned to its job, not a console process group.
    assert seen[0]["creationflags"] & osutil._CREATE_SUSPENDED


def test_the_daemon_is_started_hidden(windows, tmp_path):
    from freehand import daemon
    windows.setenv("FREEHAND_HOME", str(tmp_path))
    windows.setattr(daemon, "read_state", lambda: None)
    seen = record(windows)
    with pytest.raises(Stop):
        daemon.ensure(tmp_path)
    assert seen[0]["creationflags"] == NEW_GROUP | NO_WINDOW | osutil._CREATE_BREAKAWAY_FROM_JOB


def test_an_editor_the_person_asked_for_gets_no_console_but_its_own_window(windows, tmp_path):
    from freehand import server
    seen = record(windows, "run", types.SimpleNamespace(returncode=0))
    windows.setattr(server.sys, "platform", "linux")      # the generic opener branch; this checks its flags only
    f = tmp_path / "a.py"
    f.write_text("x")
    server.run_file_command(f, "reveal")  # v0.2.1 separates reveal from protected preview actions
    assert seen[0]["creationflags"] & NO_WINDOW and "startupinfo" not in seen[0]


# ---- every launch is either hidden or on the list of what must keep its console ---------------------------------- #
# (file, function): the person works in these, in the terminal Freehand runs in.
INTERACTIVE = {
    ("ui.py", "command"),       # /context opens $EDITOR on the transcript in the terminal
    ("tui.py", "run"),                 # Ctrl-G opens $EDITOR on the message
    ("cli.py", "cmd_update"),          # `freehand update` shows the installer's output
    ("terminals.py", "__init__"),      # POSIX terminal tab on a pty (Windows uses native ConPTY in winpty.py)
}
LAUNCHERS = {"run", "Popen", "call", "check_call", "check_output"}
# Native Windows job and detached launch primitives are verified through their callers and native osutil tests.
NATIVE_HELPERS = {("osutil.py", "popen"), ("osutil.py", "popen_detached")}
POSIX_ONLY = {("inputs.py", "_image_file"), ("ui.py", "notify"), ("tui.py", "open_url")}  # Windows uses os.startfile.


def launches():
    root = Path(__file__).resolve().parents[1] / "src" / "freehand"
    for path in sorted(root.rglob("*.py")):
        text = path.read_text(encoding="utf-8")
        tree = ast.parse(text)
        parents: dict[ast.AST, ast.AST] = {}
        for node in ast.walk(tree):
            for child in ast.iter_child_nodes(node):
                parents[child] = node
        for node in ast.walk(tree):
            if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                    and isinstance(node.func.value, ast.Name)
                    and ((node.func.value.id == "subprocess" and node.func.attr in LAUNCHERS)
                         or (node.func.value.id == "osutil" and node.func.attr in {"popen", "popen_detached"}))):
                continue
            fn = node
            while fn in parents and not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                fn = parents[fn]
            yield path.name, getattr(fn, "name", "<module>"), node.lineno, ast.get_source_segment(text, node) or ""


def literal_hidden_launch(source):
    # Native Windows Job admission uses literal CREATE_SUSPENDED | CREATE_NO_WINDOW.
    # Recognize verified integer flags, not a blanket exemption for the function.
    def flags(node):
        if isinstance(node, ast.Constant) and type(node.value) is int:
            return node.value
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.BitOr):
            return flags(node.left) | flags(node.right)
        raise ValueError("not a literal flag expression")

    try:
        call = ast.parse(source, mode="eval").body
        value = next(kw.value for kw in call.keywords if kw.arg == "creationflags")
        return bool(flags(value) & NO_WINDOW)
    except (AttributeError, StopIteration, SyntaxError, ValueError):
        return False


def test_every_subprocess_launch_is_hidden_or_interactive():
    assert literal_hidden_launch("subprocess.Popen(args, creationflags=0x4 | 0x08000000)")
    assert not literal_hidden_launch("subprocess.Popen(args, creationflags=0x4)")
    assert not literal_hidden_launch("subprocess.Popen(args, creationflags=flags)")
    unhidden = [(f, fn, line) for f, fn, line, source in launches()
                if not any(x in source for x in ("oscompat", "hidden(", "CREATE_NO_WINDOW", "osutil.popen(", "osutil.popen_detached("))
                and not literal_hidden_launch(source)
                and (f, fn) not in INTERACTIVE | NATIVE_HELPERS | POSIX_ONLY]
    assert not unhidden, ("These start a child process without oscompat.hidden()/no_console()/new_group_kwargs()/"
                          f"detached_kwargs(), so Windows may open a console window for it: {unhidden}. If the person "
                          "works in it, add it to INTERACTIVE.")


def test_the_audit_sees_the_launches():
    found = {(f, fn) for f, fn, _, _ in launches()}
    assert {("daemon.py", "ensure"), ("limits.py", "_rpc"), ("inputs.py", "run_shell")} <= found
    assert INTERACTIVE <= found
    assert NATIVE_HELPERS | POSIX_ONLY <= found
