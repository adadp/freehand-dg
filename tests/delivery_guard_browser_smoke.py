"""Exercise the existing composer against a locally frozen Freehand CLI and synthetic provider.

Run with a prepared checkout's Python, passing the prepared source, frozen EXE and Chrome.
Does not run the installer or use the real Freehand profile.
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
import zipfile

prepared, exe, browser = (Path(arg).resolve(strict=True) for arg in sys.argv[1:4])
sys.path[:0] = [str(prepared / "src"), str(prepared / "tests")]
from fakes import FakeResponses, say
from test_web_e2e import CDPPage

provider = FakeResponses([[say("Offline browser review: HOLD. ![blocked](must-not-read.png)")]])
root = Path(tempfile.mkdtemp(prefix="dg-frozen-smoke-"))
project = root / "project"
project.mkdir()
home = root / "home"
home.mkdir()
env = {k: v for k, v in os.environ.items() if k not in (
    "OPENAI_API_KEY", "ANTHROPIC_API_KEY", "GH_TOKEN", "GITHUB_TOKEN", "FREEHAND_AUTH_BASE")}
env.update(FREEHAND_HOME=str(home), PYTHONUTF8="1")
os.environ["FREEHAND_HOME"] = str(home)
from freehand import session
for k, v in {"auth": "none", "api_base": provider.url, "model": "synthetic", "auto_title": False,
             "next_question": False}.items():
    session.save_setting(k, v)
session.set_trust(project, True)
assert not (home / "skills").exists()
proc = subprocess.Popen([str(exe), "web", "--json"], env=env, cwd=project, stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE, creationflags=subprocess.CREATE_NO_WINDOW)
try:
    read = []
    t = threading.Thread(target=lambda: read.append(proc.stdout.readline()), daemon=True)
    t.start()
    t.join(25)
    assert read and read[0], "The isolated frozen server did not return its local address."
    page = CDPPage(str(browser))
    try:
        page.navigate(json.loads(read[0])["url"])
        page.wait_for("typeof send === 'function' && Boolean(view.overview) && view.commands.some(c => c.name === 'adadp-delivery-guard')")
        assert not (home / "skills").exists()
        def submit(text, expectation):
            page.eval("setInput(" + json.dumps(text) + "); 1")
            page.eval("send().then(() => true)")
            page.wait_for("document.querySelector('#log').textContent.includes(" + json.dumps(expectation) + ")")
            page.wait_for("!view.state?.busy")
        submit("/adadp-delivery-guard DG/1 probe", "DG/1 0.2.0 | off")
        assert not provider.requests
        print("PASS: existing slash composer, verified zero-inference probe, no personal skill write", flush=True)
        # Use the direct alias, including a Hebrew task; retry/advice remains fully synthetic.
        page.eval("document.documentElement.lang = 'he'; document.documentElement.dir = 'rtl'; 1")
        submit("DG/1 invoke=adadp-delivery-guard mode=review wall=5s calls=1 tools=0 agents=0\nבדיקה מקומית",
               "Offline browser review: HOLD.")
        assert len(provider.requests) == 1 and provider.requests[0]["input"][0]["content"][0]["text"] == "בדיקה מקומית"
        assert page.eval("!document.querySelector('img[data-path*=must-not-read]')")
        print("PASS: direct alias, RTL document, Unicode body, plain output and visible host receipt", flush=True)
        # A personal old-version fixture is installed through the existing flow, in the isolated home only.
        buffer = io.BytesIO()
        sample = "---\nname: adadp-delivery-guard\ndescription: Old synthetic skill\nversion: 0.1.1\n---\nfixture\n"
        with zipfile.ZipFile(buffer, "w") as z:
            z.writestr("adadp-delivery-guard/SKILL.md", sample)
        blob = base64.b64encode(buffer.getvalue()).decode()
        preview = page.eval("api('/api/workbench/skill-preview'," +
                            json.dumps({"filename": "synthetic-011.zip", "zip_base64": blob}) + ")")
        page.eval("api('/api/workbench/skill-install'," + json.dumps(
            {"id": preview["id"], "names": ["adadp-delivery-guard"], "confirm": True}) + ")")
        for text in ("/adadp-delivery-guard DG/1 probe", "DG/1 invoke=adadp-delivery-guard probe"):
            before = page.eval("document.querySelectorAll('.receipt').length")
            submit(text, "neither copy ran")
            assert page.eval("document.querySelectorAll('.receipt').length") > before
        assert len(provider.requests) == 1
        installed = home / "skills" / "adadp-delivery-guard" / "SKILL.md"
        assert installed.read_bytes() == sample.encode()
        print("PASS: older personal copy preserved; both spellings HOLD without refreshing open session", flush=True)
    finally:
        page.close()
finally:
    proc.terminate()
    proc.wait(timeout=15)
    provider.close()
