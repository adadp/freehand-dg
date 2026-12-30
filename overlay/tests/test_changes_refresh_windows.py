"""Windows browser regression for the Changes UI with the real offline snapshot collector."""
import hashlib
import json
import os
import random
import re
import threading
import time
from pathlib import Path

import pytest

from fakes import FakeResponses, say
from freehand import server, session
from freehand.snapshots import Snapshots
import test_web_e2e as e2e

chrome_page = e2e.chrome_page


@pytest.mark.skipif(os.name != "nt", reason="RC5 qualifies the Windows collector")
@pytest.mark.parametrize("source_files,assets", [(6, 0), (384, 8)], ids=["focused", "representative"])
def test_windows_changes_refresh_counts(tmp_path, chrome_page, monkeypatch, source_files, assets):
    page = chrome_page
    project = tmp_path / "project"
    project.mkdir()
    path = project / "feature.txt"
    base = b"version=baseline\n"
    edit = ("during the turn\n" * 160).encode()
    path.write_bytes(base)
    rng = random.Random(491)
    for i in range(source_files):
        p = project / f"packages/pkg_{i//24}/module_{i}.py"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("# representative fixture\n" + "\n".join(
            f"value_{k} = {rng.randrange(1_000_000)}" for k in range(260)), encoding="utf-8")
    for i in range(assets):
        (project / f"asset-{i}.bin").write_bytes(rng.randbytes(256*1024))
    # The representative fixture remains exactly 393 files; use the same second-diff path in both sizes.
    second = project / "packages/pkg_0/module_0.py"
    second_base = second.read_bytes()
    files = [p for p in project.rglob("*") if p.is_file()]
    assert len(files) == 1 + source_files + assets
    if source_files == 384:
        assert sum(p.stat().st_size for p in files) == 4049843
    print("FIXTURE", len(files), sum(p.stat().st_size for p in files))
    baseline_web = os.environ.get("FH_CHANGES_BASELINE_WEB")
    mode = "before" if baseline_web else "after"
    if baseline_web:
        for name in ("app.js", "panels.js"):
            route = "/" + name
            monkeypatch.setitem(server.STATIC, route, ((Path(baseline_web)/name).read_bytes(), server.STATIC[route][1]))
    print("UI", mode, hashlib.sha256(server.STATIC["/app.js"][0]).hexdigest())
    notes = []
    lock = threading.Lock()
    commit = Snapshots._commit
    def measured(self, subject, **kwargs):
        t = time.perf_counter()
        try:
            return commit(self, subject, **kwargs)
        finally:
            with lock:
                notes.append((subject, round((time.perf_counter()-t)*1000)))
    monkeypatch.setattr(Snapshots, "_commit", measured)
    hold_cancel = threading.Event()
    provider_entered = threading.Event()
    def slow(_):
        provider_entered.set()
        hold_cancel.wait(18)
        return [say("late offline fixture")]
    fake = FakeResponses([slow])
    session.save_setting("auth", "none")
    session.save_setting("api_base", fake.url)
    session.save_setting("model", "synthetic")
    session.set_trust(project, True)
    httpd, hub = server.make_server(project, 0)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    try:
        c = hub.create(project)
        d = hub.create(project)
        prior = c.snaps.checkpoint("previous turn stays after Undo")
        c.snaps.finish(prior, prior)
        begin = c.snaps.checkpoint("synthetic opening")
        path.write_bytes(edit)
        second.write_bytes(second_base.replace(b"value_", b"variation_"))
        end = c.snaps._commit("fixture turn end")
        c.snaps.finish(begin, end)
        page.navigate(server.address(httpd, hub))
        page.wait_for("Boolean(view.overview)")
        page.eval("""(() => {
          const f = window.fetch.bind(window), draw = drawChanges, change = setChanges;
          window.probe = {runs: [], stamps: [], plan: [], release: null};
          window.fetch = async (url, opts) => {
            if (!/^\\/api\\/sessions\\/[^/]+\\/(changes(?:\\?|$)|undo$)/.test(String(url))) return f(url, opts);
            const rec = {url: String(url), at: performance.now(), done: false};
            probe.runs.push(rec);
            const kind = rec.url.includes('/changes') ? probe.plan.shift() : null;
            try {
              if (kind === 'abort') throw new DOMException('Cancelled fixture fetch', 'AbortError');
              if (kind === 'fail') return new Response(JSON.stringify({error:'Offline fixture refused changes'}),
                {status: 503, headers:{'Content-Type':'application/json'}});
              if (kind === 'off') return new Response(JSON.stringify({files:[], off:'Tracking is off in this fixture'}),
                {status: 200, headers:{'Content-Type':'application/json'}});
              const response = await f(url, opts);
              if (kind === 'hold') await new Promise(resolve => { probe.release = resolve; });
              return response;
            } finally { rec.done = true; rec.end = performance.now(); }
          };
          drawChanges = (...args) => { draw(...args); probe.stamps.push(['drawer',performance.now()]); };
          setChanges = (...args) => { change(...args); probe.stamps.push(['overview',performance.now()]); };
          return true;
        })()""")
        page.eval(f"openSession({json.dumps(c.dir.name)})")
        page.wait_for("sessionReady === null && probe.runs.length > 0 && probe.runs.every(r => r.done)")
        page.eval("new Promise(r=>setTimeout(r,850))")
        def start(action, planned=None):
            page.eval("probe.runs=[]; probe.stamps=[]; probe.plan=" + json.dumps(planned or []) + "; true")
            with lock:
                notes.clear()
            page.eval("probe.start=performance.now(); void ("+action+"); true")
        def drain(minimum=1):
            page.wait_for(f"probe.runs.length >= {minimum} && probe.runs.every(r => r.done)", timeout=35)
            # Drain the UI's scheduled 700 ms refresh and promise continuations.
            page.eval("new Promise(r=>setTimeout(r, 850))")
            page.wait_for("probe.runs.every(r=>r.done)", timeout=35)
        def record(label, expected, stamp=None, expected_now=None):
            runs=page.eval("probe.runs")
            live=sum("/changes" in x["url"] and "?" not in x["url"] for x in runs)
            hist=sum("/changes?" in x["url"] for x in runs)
            post=sum(x["url"].endswith("/undo") for x in runs)
            with lock:
                collected=list(notes)
            n=sum(s=="now" for s, _ in collected)
            elapsed=page.eval("probe.stamps.reduce((last,s)=>s[0]==="+json.dumps(stamp)+" ? s[1]-probe.start : last,null)")
            result={"case":label,"mode":mode,"live":live,"historical":hist,"undo":post,"live_collections":n,
                    "all_collections":collected,"ui_ms": None if elapsed is None else round(elapsed)}
            print("RESULT",json.dumps(result),flush=True)
            if mode=="after":
                assert (live,hist,post)==expected, result
                if expected_now is not None: assert n==expected_now, result
            return result
        start("refreshChanged()")
        drain()
        record("closed drawer", (1,0,0), "overview", 1)
        start("showChanges()")
        drain()
        record("explicit open", (1,0,0), "drawer", 1)
        page.wait_for("document.querySelectorAll('.d-file').length === 2")
        page.eval("document.querySelector('.d-file').open=false; document.querySelector('.d-file:nth-of-type(2)')?.setAttribute('open',''); $('drawer-body').scrollTop=120; true")
        scroll=page.eval("$('drawer-body').scrollTop")
        start("refreshChanged()")
        drain()
        record("open live drawer", (1,0,0), "drawer", 1)
        assert page.eval("!document.querySelector('.d-file').open && $('drawer-body').scrollTop > 0") and scroll > 0
        start(f"showChanges('{begin}','{end}')")
        drain()
        record("explicit historical", (0,1,0), "drawer", 0)
        start("refreshChanged()")
        drain()
        record("historical drawer background", (1,0,0), "overview", 1)
        assert page.eval(f"view.drawerCommit === '{begin}' && probe.stamps.every(x=>x[0]!=='drawer')")
        start("showChanges()")
        drain()
        record("explicit fresh live", (1,0,0), "drawer", 1)
        start("refreshChanged()", ["fail"])
        drain()
        record("failed live request", (1,0,0), None, 0)
        if mode=="after":
            assert page.eval("view.changes.error.includes('Offline fixture refused') && document.querySelector('.changes-refresh-error').textContent.includes('Offline fixture refused') && document.querySelectorAll('.d-file').length === 2")
        start("refreshChanged()", ["abort"])
        drain()
        record("aborted fetch", (1,0,0), None, 0)
        if mode=="after":
            assert page.eval("Boolean(view.changes.error && document.querySelector('.changes-refresh-error'))")
        start("refreshChanged()", ["off"])
        drain()
        record("disabled live request", (1,0,0), "drawer", 0)
        if mode=="after": assert page.eval("$('drawer-body').textContent.includes('Tracking is off in this fixture')")
        start("undo()")
        page.wait_for("dialog.open && dialog.open && Boolean([...document.querySelectorAll('#dialog button')].find(b=>b.textContent==='Yes, restore these files'))", timeout=35)
        page.eval("[...document.querySelectorAll('#dialog button')].find(b=>b.textContent==='Cancel').click()")
        drain()
        record("cancel Undo confirmation", (1,0,0), None, 1)
        assert path.read_bytes()==edit
        start("undo()")
        page.wait_for("dialog.open && dialog.open && Boolean([...document.querySelectorAll('#dialog button')].find(b=>b.textContent==='Yes, restore these files'))", timeout=35)
        page.eval("probe.start=performance.now(); [...document.querySelectorAll('#dialog button')].find(b=>b.textContent==='Yes, restore these files').click()")
        drain(3)
        record("Undo with live drawer, includes precheck", (2,0,1), "drawer", 2)
        assert path.read_bytes()==base and second.read_bytes()==second_base
        start("refreshChanged()", ["hold"])
        page.wait_for("Boolean(probe.release)",timeout=35)
        page.eval(f"openSession({json.dumps(d.dir.name)})")
        page.wait_for("probe.runs.length >= 2 && probe.runs[1].done",timeout=35)
        page.eval("probe.release(); probe.release=null; true")
        drain(2)
        result=record("session switch with old response held", (2,0,0), "overview", 1)
        assert len({re.search('/sessions/([^/]+)', x["url"])[1] for x in page.eval("probe.runs")})==2, result
        assert page.eval(f"view.session==='{d.dir.name}' && view.drawer===null && view.changes.label !== 'synthetic opening'")
        if mode=="after":
            # Same session: a newer success wins over an earlier delayed response.
            start("refreshChanged()", ["hold"])
            page.wait_for("Boolean(probe.release)")
            page.eval("probe.plan=['off']; refreshChanged()")
            page.eval("probe.release(); probe.release=null; true")
            drain(2)
            record("same-session out of order responses", (2,0,0), "overview", 0)
            assert page.eval("view.changes.off === 'Tracking is off in this fixture'")
        start("setInput('synthetic ordinary turn to cancel'), send()")
        assert provider_entered.wait(28)
        page.wait_for("$('send').classList.contains('stop') && Date.now()-view.sentAt>=700")
        page.eval("$('send').click()")
        page.wait_for("view.state && !view.state.busy",timeout=30)
        drain()
        results=record("cancel active ordinary turn", (1,0,0), "overview")
        assert len(fake.requests)==1 and not page.exceptions, (results,page.exceptions)
    finally:
        hold_cancel.set()
        httpd.shutdown()
        httpd.server_close()
        fake.close()
