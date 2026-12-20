"""Offline source-shell qualification; never run against an installed profile.

Usage: python tests/delivery_guard_electron_restart.py PREPARED ELECTRON_EXE NODE_MODULES
Uses the prepared desktop code, existing Electron runtime and a real Freehand
Python daemon. Only scratch files configure test isolation, clock and crash hooks.
"""
import ctypes
from ctypes import wintypes
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
PREPARED, ELECTRON, MODULES = [Path(p).resolve(strict=True) for p in sys.argv[1:4]]
sys.path[:0] = [str(PREPARED / "src"), str(PREPARED / "tests")]
from fakes import FakeResponses, say
from freehand import daemon, delivery_guard as dg, delivery_guard_local as local, session
from repl_driver import wait_until
from test_web_e2e import CDPPage, wsclient

assert sys.platform == "win32"
root = Path(tempfile.mkdtemp(prefix="freehand-dg-gate-a-"))
home, profile, hooks, project = [root / n for n in ("home", "profile", "hooks", "project")]
for d in (home, profile, hooks, project):
    d.mkdir()
app = root / "desktop"
shutil.copytree(PREPARED / "desktop", app, ignore=shutil.ignore_patterns("node_modules"))
subprocess.run(["node", "-e", "require('node:fs').symlinkSync(process.argv[1],process.argv[2],'junction')",
                str(MODULES), str(app / "node_modules")], check=True)
for name in ("FREEHAND-MANUAL.md", "FREEHAND-MANUAL.he.md"):
    shutil.copyfile(ROOT / "docs" / name, app / "windows" / "manual" / name)
manual_vendor = app / "windows" / "manual" / "vendor"
manual_vendor.mkdir(exist_ok=True)
for vendor in (ROOT / "vendor" / "manual").glob("*.js"):
    shutil.copyfile(vendor, manual_vendor / vendor.name)
main = app / "main.js"
code = main.read_text(encoding="utf-8")
anchor = "const SMOKE = process.env.FREEHAND_DESKTOP_SMOKE"
spawn = 'spawn(bin, ["web", "--background"],'
assert code.count(anchor) == code.count(spawn) == 1
main.write_text(code.replace(anchor, """
if (!process.env.FH_TEST_ROOT || !process.env.FREEHAND_HOME || !process.env.FREEHAND_BIN)
  throw new Error("Isolated test only");
app.setPath("userData", process.env.FH_TEST_PROFILE);
app.commandLine.appendSwitch("remote-debugging-address", "127.0.0.1");
app.commandLine.appendSwitch("remote-debugging-port", "0");
app.commandLine.appendSwitch("remote-allow-origins", "*");
""" + anchor).replace(spawn, 'spawn(bin, ["-m", "freehand", "web", "--background"],')
    .replace("win.show();", "if (!process.env.FH_TEST_ROOT) win.show();"), encoding="utf-8")
(app / "windows" / "manual.js").write_text(
    (app / "windows" / "manual.js").read_text(encoding="utf-8")
    .replace("shown.show();", "if (!process.env.FH_TEST_ROOT) shown.show();"), encoding="utf-8")

(hooks / "sitecustomize.py").write_text(r"""
import os, socket, sys, threading, time
from pathlib import Path
if os.environ.get("FH_TEST_ROOT") and "--daemon" in sys.argv:
    from freehand import delivery_guard as dg, delivery_guard_local as local
    from freehand.delivery_guard_web import Review
    from freehand.runtime.agent import Agent
    root = Path(os.environ["FH_TEST_ROOT"])
    connect = socket.socket.connect
    def loopback(self, address):
        if not isinstance(address, tuple) or address[0] not in ("127.0.0.1", "::1"):
            raise OSError("Offline qualification allows loopback only")
        return connect(self, address)
    socket.socket.connect = loopback
    state = threading.local()
    start, journal, persist = dg.Run.__init__, Agent.journal, Review.persist
    # Journal writes happen on a separate worker thread, so retain the active clock
    # on Review while the worker is handling the inline operation.
    run_local = Review.run_local
    def run_inline(self):
        state.run = self.run
        return run_local(self)
    def record(self, kind, **values):
        journal(self, kind, **values)
        if kind == local.EVENT:
            if values["order"] == "crash":
                (root / "reserved").write_text(str(os.getpid()), encoding="ascii")
                while True:
                    time.sleep(0.1)
            elif (root / "charge").exists():
                state.run._test_advance(int((root / "charge").read_text()))
    def install_clock(self, limits, received_ns, **kw):
        if limits.calls == 0:
            clock = [0]
            start(self, limits, 0, lock=kw.get("lock"), clock=lambda: clock[0])
            self._test_advance = lambda ms: clock.__setitem__(0, clock[0] + ms * 1000000)
        else:
            start(self, limits, received_ns, **kw)
    def pause_cleanup(self, answer):
        if self.run.outcome == "TIMEOUT" and self.run.started["calls"]:
            end = time.monotonic() + 10
            while not (root / "cleanup").exists() and time.monotonic() < end:
                time.sleep(0.02)
        return persist(self, answer)
    dg.Run.__init__, Agent.journal, Review.persist = install_clock, record, pause_cleanup
    Review.run_local = run_inline
    (root / "hook.pid").write_text(str(os.getpid()), encoding="ascii")
""", encoding="utf-8")

release = threading.Event()
entered = threading.Event()


def slow(_):
    entered.set()
    release.wait(12)
    return [say("LATE SYNTHETIC TEXT")]


cancel_entered, cancel_release = threading.Event(), threading.Event()
def slow_cancel(_):
    cancel_entered.set()
    cancel_release.wait(12)
    return [say("LATE CANCELLED TEXT")]

def ordinary_reply(stage):
    return [say(f"Ordinary fixture: {stage}.")]

provider = FakeResponses([
    ordinary_reply("before"), ordinary_reply("after inline"), ordinary_reply("after restart"),
    [say("Synthetic bounded answer")], ordinary_reply("after review"), slow,
    ordinary_reply("after timeout"), slow_cancel, ordinary_reply("after cancel"),
    ordinary_reply("after branch"),
    [say("Manual EN example")], [say("Manual HE example")], [say("Help example")],
])
env = {k: v for k, v in os.environ.items() if k.upper() in {
    "SYSTEMROOT", "WINDIR", "COMSPEC", "PATH", "PATHEXT", "SYSTEMDRIVE", "PROGRAMFILES",
    "PROGRAMFILES(X86)", "PROGRAMDATA", "PROCESSOR_ARCHITECTURE", "NUMBER_OF_PROCESSORS"}}
env.update(FH_TEST_ROOT=str(root), FH_TEST_PROFILE=str(profile), FREEHAND_HOME=str(home),
           FREEHAND_BIN=sys.executable, PYTHONUTF8="1", PYTHONPATH=os.pathsep.join((str(hooks), str(PREPARED / "src"))),
           HOME=str(project), USERPROFILE=str(project), APPDATA=str(profile), LOCALAPPDATA=str(profile),
           TEMP=str(root), TMP=str(root), NO_PROXY="127.0.0.1,localhost", GIT_CONFIG_NOSYSTEM="1",
           GIT_CONFIG_GLOBAL=os.devnull, GIT_TERMINAL_PROMPT="0")
os.environ["FREEHAND_HOME"] = str(home)
for k, v in dict(auth="none", api_base=provider.url, model="synthetic",
                 session_titles="off", next_question=False).items():
    session.save_setting(k, v)
session.set_trust(project, True)
prefix = "/adadp-delivery-guard DG/1 "
page = state = proc = None
kernel = ctypes.WinDLL("kernel32", use_last_error=True)
kernel.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
kernel.OpenProcess.restype = wintypes.HANDLE
kernel.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
kernel.TerminateProcess.argtypes = [wintypes.HANDLE, wintypes.UINT]
kernel.CloseHandle.argtypes = [wintypes.HANDLE]
handle = None


def start():
    global page, state, proc
    (profile / "DevToolsActivePort").unlink(missing_ok=True)
    state = None
    proc = subprocess.Popen([str(ELECTRON), str(app), "--disable-background-networking",
                             "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE localhost, EXCLUDE 127.0.0.1"],
                            cwd=project, env=env, stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                            creationflags=subprocess.CREATE_NO_WINDOW)
    page = CDPPage.__new__(CDPPage)
    page.proc, page.user_dir, page.seq = proc, str(profile), 0
    page.actions, page.exceptions, page.console_errors = [], [], []
    def target():
        global state, handle
        if proc.poll() is not None:
            raise RuntimeError("Electron exited before creating the test window")
        try:
            current = daemon.read_state()
            if current and (root / "hook.pid").read_text() == str(current["pid"]) and daemon.ping(current):
                if handle is None:
                    state = current
                    handle = kernel.OpenProcess(0x00100001, False, state["pid"])
                    assert handle
            if not state:
                return None
            host_port = (profile / "DevToolsActivePort").read_text().splitlines()[0]
            with urllib.request.urlopen(f"http://127.0.0.1:{host_port}/json/list", timeout=2) as response:
                origin = state["url"].split("/?", 1)[0] + "/"
                return next((t["webSocketDebuggerUrl"] for t in json.load(response)
                             if t["type"] == "page" and t["url"].startswith(origin)), None)
        except (OSError, ValueError, IndexError):
            return None

    wait_until(target, timeout=60, what="isolated Electron composer target")
    page.ws = wsclient.WebSocket(target(), {}, timeout=25)
    page.call("Runtime.enable")
    page.wait_for("typeof send === 'function' && Boolean(view.overview)", timeout=30)
    assert page.eval("typeof window.freehandDesktop?.pickFolder") == "function"
    ids = (proc.pid, state["pid"])
    print(f"Electron PID {ids[0]}; backend PID {ids[1]}", flush=True)
    return ids


def stop(crash=False):
    global handle
    if page and hasattr(page, "ws"):
        page.ws.close()
    if proc and proc.poll() is None:
        proc.terminate()
        proc.wait(timeout=10)
    if handle:
        try:
            if crash:
                assert kernel.TerminateProcess(handle, 17)
            elif daemon.ping(state) is not None:
                daemon._call(state, "/api/shutdown", {})
            assert kernel.WaitForSingleObject(handle, 10000) == 0
            assert daemon.ping(state) is None
        finally:
            kernel.CloseHandle(handle)
            handle = None


def submit(text):
    page.eval("setInput(" + json.dumps(text) + "); send().then(() => true)")


def log_has(text):
    page.wait_for("document.getElementById('log').textContent.includes(" + json.dumps(text) + ")")


def open_session(sid):
    page.eval("openSession(" + json.dumps(sid) + ").then(() => true)")
    page.wait_for("view.session === " + json.dumps(sid) + " && Boolean(view.state) && !view.state.busy")


def receipts(sid):
    path = home / "sessions" / sid / "log" / "journal.jsonl"
    if not path.exists():
        return []
    # Ignore only a transient partial last line while the real daemon is appending.
    raw = path.read_bytes()
    return [e["receipt"] for line in raw.split(b"\n")[:-1] if line
            if (e := json.loads(line)).get("kind") == "delivery_guard_receipt"]


def command(text):
    sid = page.eval("view.session")
    old = len(receipts(sid)) if sid else 0
    submit(text)
    page.wait_for("Boolean(view.session)", timeout=15)
    sid = page.eval("view.session")
    wait_until(lambda: len(receipts(sid)) > old, what="durable host receipt")
    page.wait_for("!view.state?.busy")
    return receipts(sid)[-1]


def inline(mode, order, batch, body, allocation="1000:20:20"):
    return prefix + (f"mode={mode} order={order} batch={batch} wall=5s calls=0 tools=1 agents=0"
                     f" allocation={allocation}\n") + json.dumps(body)


def work(order, batch, replacement):
    return inline("work", order, batch, dict(baseline="base", find="base",
                                             replace=replacement, expected="right"))


def check(order, batch, replacement):
    return inline("verify", order, batch, dict(candidate=local.fingerprint(replacement)))


def manual(language, wording):
    assert page.eval("window.freehandDesktop.setLanguage(" + json.dumps(language) + ")") == language
    page.eval("void window.freehandDesktop.openManual()")
    port = (profile / "DevToolsActivePort").read_text().splitlines()[0]

    def target():
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/json/list", timeout=2) as response:
            return next((t for t in json.load(response)
                         if "viewer.html" in t["url"]), None)
    wait_until(target, what="offline manual target")
    viewer = CDPPage.__new__(CDPPage)
    viewer.seq = 0
    viewer.actions, viewer.exceptions, viewer.console_errors = [], [], []
    window = target()
    viewer.ws = wsclient.WebSocket(window["webSocketDebuggerUrl"], {}, timeout=20)
    try:
        viewer.call("Runtime.enable")
        viewer.wait_for("document.body?.textContent.includes(" + json.dumps(wording) + ")")
        viewer.wait_for("document.body?.textContent.includes('/adadp-delivery-guard DG/1 probe')")
        assert viewer.eval("document.documentElement.dir") == ("rtl" if language == "he" else "ltr")
        assert viewer.eval("document.documentElement.lang") == language
        examples = viewer.eval(r"""[...document.querySelectorAll('pre')].filter(n =>
          /^(?:\/adadp-delivery-guard|DG\/1 invoke=)/.test(n.textContent.trim()))
          .map(n => [n.textContent.trim(), getComputedStyle(n).direction])""")
        assert len(examples) == 5 and all(direction == "ltr" for _, direction in examples)
    finally:
        viewer.ws.close()
    with urllib.request.urlopen(f"http://127.0.0.1:{port}/json/close/{window['id']}", timeout=2) as response:
        assert response.status == 200
    wait_until(lambda: not target(), what="manual window closed")
    return [text for text, _ in examples]


def ordinary(stage, *, paused_frames=False):
    answer = "Ordinary fixture: " + stage + "."
    page.eval("""window.fhChatTrace = []; window.fhCurrentStream = view.stream;
      if (!window.fhChatTracing) {
        window.fhChatTracing = true;
        const original = show;
        show = function (ev) {
          window.fhChatTrace.push(ev.type);
          return original(ev);
        };
      }
      true""")
    before = len(provider.requests)
    if paused_frames:
        # Deterministic Chromium background-frame suspension during this turn.
        page.eval("""window.fhSavedFrame = window.requestAnimationFrame;
          Object.defineProperty(document, 'hidden', {configurable:true, get:() => true});
          window.requestAnimationFrame = () => 1;
          true""")
    submit("Synthetic ordinary turn " + stage + ".")
    page.wait_for("Boolean(view.session)")
    sid = page.eval("view.session")
    source = home / "sessions" / sid / "log" / "journal.jsonl"
    wait_until(lambda: source.exists() and answer.encode() in source.read_bytes(),
               what="ordinary fixture persisted", timeout=15)
    try:
        page.wait_for("Array.from(document.querySelectorAll('#log .say')).some(n => n.getClientRects().length > 0 && getComputedStyle(n).visibility === 'visible' && n.textContent.includes("
                      + json.dumps(answer) + "))", timeout=8)
    except AssertionError:
        print("RENDER MISS", stage, page.eval("""({visibility:document.visibilityState,
          reducedMotion:matchMedia('(prefers-reduced-motion: reduce)').matches,
          events:window.fhChatTrace, paced:[...view.paced].map(p=>[p.raw.length,p.shown,p.drawn,p.closed]),
          last:[...document.querySelectorAll('#log .say')].at(-1)?.textContent?.length})"""), flush=True)
        raise
    if paused_frames:
        page.eval("""window.requestAnimationFrame = window.fhSavedFrame;
          delete document.hidden;
          if (typeof pacer === 'number') { pacer = 0; pace(); }
          true""")
    page.wait_for("!view.state?.busy")
    assert page.eval("(!window.fhCurrentStream || view.stream === window.fhCurrentStream) && !window.fhChatTrace.includes('external')")
    assert len(provider.requests) == before + 1
    print("PASS: ordinary reply rendered without reopen:", stage, flush=True)


try:
    first = start()
    ordinary("before")
    probe = command(prefix + "probe")
    assert probe["outcome"] == "PROBE" and probe["package_sha256"] == dg.ZIP_SHA256
    log_has("General project Work/Verify and project-wide budgets are unsupported.")
    assert len(provider.requests) == 1
    for mode in ("work", "verify"):
        held = command(prefix + f"mode={mode} order=PROJECT batch=a wall=2s calls=1 tools=1 agents=0\nProject files")
        assert held["outcome"] == "HOLD" and held["reason_code"] == "SCOPE_UNAVAILABLE"
    print("PASS: zero-inference probe and explicit unsupported project Work/Verify", flush=True)

    sid = page.eval("view.session")
    a = command(work("reuse", "a", "right"))
    assert a["local_operation"]["candidate"] == local.fingerprint("right")
    v = command(check("reuse", "a", "right"))
    assert v["local_operation"]["passed"] and v["allocation"]["charged"] == 2

    ordinary("after inline")
    (root / "charge").write_text("700")
    a70 = command(work("budget", "a", "wrong"))
    assert a70["allocation"]["percent"] == 70 and a70["allocation"]["warning"]
    stop()
    second = start()
    assert first[0] != second[0] and first[1] != second[1]
    open_session(sid)
    reused = command(check("reuse", "a", "right"))
    assert reused["candidate_result"]["check_run"] == v["run"] and reused["tools_started"] == 0
    (root / "charge").write_text("150")
    a85 = command(work("budget", "b", "right"))
    assert a85["allocation"]["percent"] == 85 and not a85["allocation"]["warning"]
    assert a85["allocation"]["charged"] == 2
    blocked = command(work("budget", "c", "third"))
    assert blocked["outcome"] == "BUDGET_STOP" and blocked["tools_started"] == 0
    a100 = command(check("budget", "b", "right"))
    assert a100["outcome"] == "TIMEOUT" and a100["local_operation"]["action"] == "aborted"
    assert a100["allocation"]["percent"] == 100 and a100["allocation"]["charged"] == 3
    assert command(check("budget", "a", "wrong"))["outcome"] == "BUDGET_STOP"
    (root / "charge").unlink()
    print("PASS: real shell/backend restart; exact check reused free; 70% once, 85% restriction, 100% exact deadline", flush=True)

    submit(work("crash", "a", "right"))
    wait_until(lambda: (root / "reserved").exists(), what="durable reservation before crash")
    assert (root / "reserved").read_text() == str(second[1])
    stop(crash=True)
    third = start()
    assert second[0] != third[0] and second[1] != third[1]
    open_session(sid)
    crash = command(work("crash", "b", "another"))
    assert crash["outcome"] == "HOLD" and "unreconciled" in crash["reason"] and crash["tools_started"] == 0
    assert [r["phase"] for r in local.entries(home / "sessions" / sid, "crash")] == ["reserve"]
    assert command(check("reuse", "a", "right"))["candidate_result"]["check_run"] == v["run"]
    assert len(provider.requests) == 2
    ordinary("after restart")
    print("PASS: forcibly terminated actual daemon after journaled reserve; reopened HOLD, no fresh charge", flush=True)

    review = "mode=review wall=5s calls=1 tools=0 agents=0\nOnly synthetic evidence."
    finished = command(prefix + review)
    assert finished["outcome"] == "FINISHED"
    assert provider.requests[3]["tools"] == []
    assert provider.requests[3]["input"][0]["content"][0]["text"] == "Only synthetic evidence."
    assert "only if the controlling requirement remains unresolved." in provider.requests[3]["instructions"]
    ordinary("after review")
    submit(prefix + review.replace("wall=5s", "wall=1s"))
    assert entered.wait(4)
    log_has("Local cleanup: pending")
    assert page.eval("view.state.busy")
    (root / "cleanup").touch()
    release.set()
    log_has("Local cleanup: finished")
    page.wait_for("!view.state?.busy")
    assert "LATE SYNTHETIC TEXT" not in page.eval("document.getElementById('log').textContent")
    timeouts = [r for r in receipts(sid) if r.get("mode") == "review" and r["outcome"] == "TIMEOUT"]
    assert len(timeouts) == 1 and timeouts[0]["elapsed_ms"] >= 1000
    html = page.eval("fetch('/api/sessions/' + view.session + '/export', {headers:window.freehandAuthHeaders()}).then(r => r.text())")
    assert "Local cleanup: finished" in html and "Remote usage: unknown" in html
    print(f"PASS: real 1000ms review deadline ({timeouts[0]['elapsed_ms']}ms); pending then finished in Electron, HTML, no late answer", flush=True)

    ordinary("after timeout", paused_frames=True)
    submit(prefix + review)
    assert cancel_entered.wait(4)
    page.eval("api(at('interrupt'), {}).then(() => true)")
    page.wait_for("!view.state?.busy")
    wait_until(lambda: any(r["outcome"] == "CANCELLED" for r in receipts(sid)),
               what="cancelled review receipt")
    cancel_release.set()
    assert "LATE CANCELLED TEXT" not in page.eval("log.textContent")
    ordinary("after cancel")
    branch = page.eval("api('/api/sessions/' + view.session + '/branch', {n:0})")["id"]
    open_session(branch)
    forked = command(check("reuse", "a", "right"))
    assert forked["outcome"] == "HOLD" and "No exact candidate" in forked["reason"]
    assert local.entries(home / "sessions" / branch, "crash") == []
    assert b"Ordinary fixture: before." in (home / "sessions" / branch / "log" / "journal.jsonl").read_bytes()
    ordinary("after branch")
    open_session(sid)
    assert command(check("reuse", "a", "right"))["candidate_result"]["check_run"] == v["run"]
    assert len(provider.requests) == 10
    en = manual("en", "General project Work/Verify and project-wide budgets are not supported.")
    he = manual("he", "פעולות Work/Verify כלליות בפרויקט ותקציבים לכל הפרויקט אינם נתמכים.")
    page.eval("void openDeliveryGuardHelp()")
    page.wait_for("Boolean(document.querySelector('dialog.dg-help[open]'))")
    help_examples = page.eval("""[...document.querySelectorAll('.dg-help .dg-example')].map(node =>
        [node.textContent, getComputedStyle(node).direction])""")
    assert len(help_examples) == 5 and all(direction == "ltr" for _, direction in help_examples)
    page.eval("document.querySelector('.dg-help button').click(); true")
    for origin, examples in (("EN manual", en), ("HE manual", he), ("command help", [t for t, _ in help_examples])):
        fresh = page.eval("api('/api/sessions', {})")["id"]
        open_session(fresh)
        parsed = [dg.parse(text) for text in examples]
        assert [p.kind for p in parsed] == ["PROBE", "PROBE", "REVIEW", "INLINE", "INLINE"]
        prior = len(provider.requests)
        assert [command(t)["outcome"] for t in examples] == ["PROBE", "PROBE", "FINISHED", "FINISHED", "FINISHED"]
        assert len(provider.requests) == prior + 1
        assert provider.requests[-1]["input"][0]["content"][0]["text"] == parsed[2].body
        entries = local.entries(home / "sessions" / fresh, "demo")
        assert entries[-1]["passed"] is True and entries[-1]["action"] == "verify"
        print("PASS: pasted exact Probe, fallback Probe, Review, Work, Verify from", origin, flush=True)
    assert en == he and len(provider.requests) == 13
    print("PASS: EN and HE prose, native LTR/RTL manual and LTR command blocks", flush=True)
    print("PASS: branch retained ordinary history, not parent capability; 13 loopback requests, zero live calls", flush=True)

finally:
    cancel_release.set()
    release.set()
    (root / "cleanup").touch()
    stop()
    provider.close()
