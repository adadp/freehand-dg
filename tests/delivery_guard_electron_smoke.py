
"""Run offline composer checks in a separately staged, update-disabled Electron shell.

Inputs: prepared source, a test-only Electron EXE and its frozen Freehand CLI.
The test shell must honor DG020_TEST_USER_DATA and enable loopback-only CDP with
an ephemeral port. Never point this at the normal installed app or its data.
"""
import base64
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import time
import zipfile

prepared, exe, cli = map(lambda p: Path(p).resolve(strict=True), sys.argv[1:4])
sys.path[:0] = [str(prepared / "src"), str(prepared / "tests")]
from fakes import FakeResponses, say
from test_web_e2e import CDPPage, wsclient
from freehand import session

assert exe.parent.name.startswith("followup-electron-shell"), "Use the isolated test shell."
root = Path(tempfile.mkdtemp(prefix="dg-electron-offline-"))
home, profile, project = [root / n for n in ("home", "profile", "project")]
for directory in (home, profile, project):
    directory.mkdir()
release = threading.Event()
entered = threading.Event()

def delayed(_):
    entered.set()
    release.wait(10)
    return [say("LATE SYNTHETIC TEXT")]

provider = FakeResponses([[say("Bounded Electron result ![blocked](must-not-read.png)")], delayed, [say("Ordinary after cleanup")]])
env = {k: v for k, v in os.environ.items() if not k.endswith(("_TOKEN", "_API_KEY")) and not k.startswith("FREEHAND_")}
env.update(FREEHAND_HOME=str(home), DG020_TEST_USER_DATA=str(profile), FREEHAND_BIN=str(cli), PYTHONUTF8="1")
os.environ["FREEHAND_HOME"] = str(home)
for key, value in {"auth": "none", "api_base": provider.url, "model": "synthetic", "auto_title": False,
                   "next_question": False}.items():
    session.save_setting(key, value)
session.set_trust(project, True)

page = CDPPage.__new__(CDPPage)
page.user_dir = str(profile)
page.seq = 0
page.actions, page.exceptions, page.console_errors = [], [], []
page.proc = subprocess.Popen([str(exe), "--disable-background-networking",
                              "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE localhost, EXCLUDE 127.0.0.1"],
                             cwd=project, env=env, stderr=subprocess.PIPE, stdout=subprocess.DEVNULL,
                             creationflags=subprocess.CREATE_NO_WINDOW)
try:
    page.ws = wsclient.WebSocket(page._wait_ws_url(), {}, timeout=30.0)
    page.call("Runtime.enable")
    try:
        page.wait_for("typeof send === 'function' && Boolean(view.overview)", timeout=30)
    except AssertionError:
        print(page.eval("[location.origin, document.title, document.body?.innerText?.slice(0,250)]"), flush=True)
        raise
    assert page.eval("typeof window.freehandDesktop?.pickFolder") == "function"
    assert not (home / "skills").exists()

    prefix = "/adadp-delivery-guard DG/1 "
    direct = "DG/1 invoke=adadp-delivery-guard "
    def submit(text):
        page.eval("setInput(" + json.dumps(text) + "); send().then(() => true)")
    def log_has(text):
        page.wait_for("document.getElementById('log').textContent.includes(" + json.dumps(text) + ")")

    # Delay discovery in the fresh profile and submit before that command list is available.
    page.eval("""window.dgRealFetch = window.fetch;
                 window.dgDiscovery = new Promise(resolve => window.dgReleaseDiscovery = resolve);
                 window.fetch = (s, o) => String(s).startsWith('/api/commands?')
                   ? dgDiscovery.then(() => dgRealFetch(s, o)) : dgRealFetch(s, o);
                 view.commands = []; void loadCommands(); true""")
    submit(prefix + "probe")
    log_has("DG/1 0.2.0 | off")
    assert not provider.requests
    page.eval("""window.dgReleaseDiscovery();
                 window.fetch = (s, o) => String(s).startsWith('/api/commands?')
                   ? Promise.reject(new Error('synthetic discovery failure')) : dgRealFetch(s, o);
                 loadCommands().then(() => view.commands.length)""")
    assert page.eval("view.commands.length") == 0
    before = page.eval("document.querySelectorAll('[data-dg-run]').length")
    submit(prefix + "probe")
    page.wait_for(f"document.querySelectorAll('[data-dg-run]').length > {before}")
    page.eval("window.fetch = window.dgRealFetch; view.commands = [{name: 'stale-test-command'}]; true")
    before = page.eval("document.querySelectorAll('[data-dg-run]').length")
    submit(prefix + "probe")
    page.wait_for(f"document.querySelectorAll('[data-dg-run]').length > {before}")
    submit(" " + prefix + "probe")
    page.wait_for("document.getElementById('notice').textContent.includes('HOLD')")
    assert page.eval("input.value") == " " + prefix + "probe"
    submit("/unknown-dg-test-command")
    page.wait_for("document.getElementById('notice').textContent.includes('is not a command')")
    assert not provider.requests
    print("PASS: packaged Electron bridge, fresh first-use probe, pending/failed/stale discovery, draft-preserving HOLD, ordinary unknown handling", flush=True)

    review = "mode=review wall=3s calls=1 tools=0 agents=0\nOnly the synthetic body."
    page.eval("document.documentElement.dir='rtl'; true")
    submit(direct + review)
    log_has("Bounded Electron result")
    page.wait_for("!view.state?.busy")
    assert len(provider.requests) == 1 and provider.requests[0]["tools"] == []
    assert provider.requests[0]["input"][0]["content"][0]["text"] == "Only the synthetic body."
    assert page.eval("!document.querySelector('img[data-path*=must-not-read]')")
    assert "<img data-path" not in page.eval("document.getElementById('log').innerHTML")

    submit(prefix + review.replace("wall=3s", "wall=1s"))
    assert entered.wait(4)
    log_has("Delivery Guard host | TIMEOUT")
    page.wait_for("Array.from(document.querySelectorAll('[data-dg-run]')).some(n => n.textContent.includes('TIMEOUT') && n.textContent.includes('Local cleanup: finished'))")
    page.wait_for("!view.state?.busy")
    release.set()
    assert "LATE SYNTHETIC TEXT" not in page.eval("document.getElementById('log').textContent")
    result = page.eval("api('/api/sessions/' + view.session).then(r => r.history.filter(x => x.receipt?.outcome === 'TIMEOUT').map(x => x.receipt))")
    assert len(result) == 1 and result[0]["local_cleanup"] == "finished" and result[0]["remote_usage"] == "unknown"
    html_text = page.eval("fetch('/api/sessions/' + view.session + '/export', {headers:window.freehandAuthHeaders()}).then(r => r.text())")
    assert "Local cleanup: finished" in html_text and "Remote usage: unknown" in html_text
    print(f"PASS: isolated packaged Electron review; real local timeout {result[0]['elapsed_ms']} ms; reconciled live/history/HTML; late answer suppressed", flush=True)

    data = io.BytesIO()
    old = "---\nname: adadp-delivery-guard\ndescription: Disposable old skill\nversion: 0.1.1\n---\nfixture\n"
    with zipfile.ZipFile(data, "w") as z:
        z.writestr("adadp-delivery-guard/SKILL.md", old)
    preview = page.eval("api('/api/workbench/skill-preview'," + json.dumps({
        "filename": "synthetic-dg011.zip", "zip_base64": base64.b64encode(data.getvalue()).decode()}) + ")")
    page.eval("api('/api/workbench/skill-install'," + json.dumps({
        "id": preview["id"], "names": ["adadp-delivery-guard"], "confirm": True}) + ")")
    for command in (prefix, direct):
        before = page.eval("document.querySelectorAll('[data-dg-run]').length")
        submit(command + "probe")
        page.wait_for(f"document.querySelectorAll('[data-dg-run]').length > {before}")
    log_has("neither copy ran")
    assert len(provider.requests) == 2
    assert (home / "skills/adadp-delivery-guard/SKILL.md").read_bytes() == old.encode()
    print("PASS: Electron same-session 0.1.1 collision in both spellings; bytes unchanged; no extra requests", flush=True)
finally:
    release.set()
    try:
        page.eval("api('/api/shutdown', {}).catch(() => null)")
    except Exception:
        pass
    try:
        page.ws.close()
    except Exception:
        pass
    page.proc.terminate()
    page.proc.wait(timeout=10)
    provider.close()
