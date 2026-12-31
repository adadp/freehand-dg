"""Offline source regressions for the Guard composer and paged history."""
import base64
import json
import os
from pathlib import Path

import pytest

from freehand import delivery_guard as dg, export
from test_delivery_guard import endpoint
from test_web_e2e import CDPPage


def show(page, sid):
    page.eval("openSession(" + json.dumps(sid) + ").then(() => true)")
    page.wait_for("typeof view !== 'undefined' && Boolean(view.state && view.session && !sessionReady)")


def capture(page, name):
    folder = os.environ.get("FH_DG_EVIDENCE")
    if folder:
        data = page.call("Page.captureScreenshot", {"format": "png"})
        (Path(folder) / (name + ".png")).write_bytes(base64.b64decode(data["data"]))


def test_delivery_guard_composer_is_draft_only(endpoint, chrome_binary):
    client, sid, _, provider, _, _ = endpoint
    page = CDPPage(chrome_binary)
    try:
        page.navigate(client.base + "/?token=" + client.hub.token)
        page.wait_for("Boolean(view.overview && !view.opening)")
        assert page.eval("document.querySelector('#attach').nextElementSibling.id") == "dg-composer-toggle"
        page.eval("""window.dgPosts = [];
          const f = window.fetch;
          window.fetch = (url, opts) => { if (opts?.method === "POST") dgPosts.push(url); return f(url, opts); };
          document.querySelector("#dg-composer-toggle").click(); true""")
        page.wait_for("dialog.open && document.activeElement.dataset.mode === 'probe'")
        capture(page, "en-probe-panel")
        seen = {}
        for mode in ("probe", "review", "work", "verify"):
            page.eval(f'dialog.querySelector("[data-mode={mode}]").click(); true')
            seen[mode] = page.eval("dialog.querySelector('pre').textContent")
        assert [dg.parse(seen[x]).kind for x in seen] == ["PROBE", "REVIEW", "INLINE", "INLINE"]
        if fixture := os.environ.get("FH_DG_EXAMPLES"):
            expected = {e["id"]: e["command"] for e in json.loads(Path(fixture).read_text(encoding="utf-8"))["examples"]}
            assert seen == {k: expected[k] for k in seen}
            page.eval("dialog.querySelector('[data-mode=probe]').click(); true")
            assert page.eval("dialog.querySelector('details pre').textContent") == expected["probe_alternate"]
        page.eval("""Object.defineProperty(navigator, 'clipboard', {configurable:true,value:{
          writeText: v => (window.copiedGuard = v, Promise.resolve())}});
          dialog.querySelector('[data-mode=review]').click();
          dialog.querySelector('.dg-actions button').click(); true""")
        page.wait_for("dialog.querySelector('.dg-feedback').textContent.length > 0")
        assert page.eval("copiedGuard") == seen["review"]
        page.eval("""navigator.clipboard.writeText = () => Promise.reject(new Error("offline clipboard"));
          dialog.querySelector('.dg-actions button').click(); true""")
        page.wait_for("getSelection().toString().startsWith('/adadp-delivery-guard')")
        assert page.eval("getSelection().toString()") == seen["review"]
        for expr in ("input.value='  '", "view.files.push({name:'synthetic'})",
                     "attachmentReads.push({key:draftKey(), error:true})", "view.sending=true", "view.waiting.push({})"):
            setup, restore = {
                "input.value='  '": ("", "input.value=''"),
                "view.files.push({name:'synthetic'})": ("", "view.files.pop()"),
                "attachmentReads.push({key:draftKey(), error:true})": ("", "attachmentReads.pop()"),
                "view.sending=true": ("", "view.sending=false"),
                "view.waiting.push({})": ("", "view.waiting.pop()"),
            }[expr]
            page.eval(f"{setup};{expr}; dgPanelSync(); true")
            assert page.eval("dialog.querySelector('.dg-actions button:last-child').disabled")
            if expr.startswith("input"):
                capture(page, "en-protected-draft")
            page.eval(f"{restore}; dgPanelSync(); true")
        page.eval("dialog.querySelector('.dg-actions button:last-child').click(); true")
        assert not page.eval("dialog.open")
        assert page.eval("input.value") == seen["review"]
        assert page.eval("input.value.slice(input.selectionStart,input.selectionEnd)") == "Ticket IDs must remain exact and distinct. Does this diff meet that requirement?\n-Maya=0042\n+Maya=42\n Leo=42"
        capture(page, "en-inserted-review")
        assert page.eval("dgPosts.filter(x=>/\\/message(?:$|\\?)/.test(x))") == []
        assert not provider.requests
        assert not [e for e in export.journal(client.hub.controller(sid).dir)
                    if e.get("kind") == "delivery_guard_receipt"]
        page.eval("setInput(''); grow(); window.freehandLanguage('he'); $('dg-composer-toggle').click(); true")
        page.wait_for("dialog.open && document.documentElement.dir === 'rtl'")
        for palette in ("light", "dark", "cab-parchment", "omarchy"):
            page.eval(f"""document.documentElement.dataset.theme = '{'light' if palette in ('light','cab-parchment') else 'dark'}';
               document.documentElement.dataset.palette = '{palette}'; true""")
            assert page.eval("getComputedStyle(dialog.querySelector('pre')).direction") == "ltr"
        page.eval("""dialog.querySelector('[data-mode=work]').click(); true""")
        capture(page, "he-work")
        page.eval("""dialog.querySelector('[data-mode=verify]').click(); true""")
        capture(page, "he-verify")
        page.set_viewport(320, 480)
        page.wait_for("dialog.getBoundingClientRect().right <= innerWidth")
        assert page.eval("getComputedStyle($('dg-composer-toggle').querySelector('span')).display") == "none"
        capture(page, "he-narrow")
        # Emulate a 640px desktop content area at 200%: a 320 CSS-pixel layout with 2 device pixels per CSS pixel.
        page.call("Emulation.setDeviceMetricsOverride",
                  {"width": 320, "height": 400, "deviceScaleFactor": 2, "mobile": False})
        page.wait_for("dialog.getBoundingClientRect().right <= innerWidth")
        assert page.eval("dialog.getBoundingClientRect().top >= 0")
        page.eval("delete document.documentElement.dataset.theme; delete document.documentElement.dataset.palette; true")
        page.call("Emulation.setEmulatedMedia", {"features":[{"name":"prefers-color-scheme","value":"dark"}]})
        page.wait_for("getComputedStyle(document.documentElement).colorScheme === 'dark'")
        assert page.eval("dialog.open")
        page.call("Input.dispatchKeyEvent", {"type":"keyDown", "key":"Escape", "code":"Escape",
                                            "windowsVirtualKeyCode":27})
        page.call("Input.dispatchKeyEvent", {"type":"keyUp", "key":"Escape", "code":"Escape",
                                            "windowsVirtualKeyCode":27})
        page.wait_for("!dialog.open && document.activeElement.id === 'dg-composer-toggle'")
        page.eval("$('dg-composer-toggle').click(); true")
        page.wait_for("document.activeElement.dataset.mode === 'probe'")
        page.eval("dialog.querySelector('.dg-actions button:last-child').focus(); true")
        page.wait_for("document.activeElement.matches('.dg-actions button:last-child')")
        # A held Enter that inserted the example must not submit the focused composer.
        key={"key":"Enter","code":"Enter","windowsVirtualKeyCode":13}
        page.call("Input.dispatchKeyEvent", {"type":"keyDown", **key})
        page.wait_for("!dialog.open && input.value.startsWith('/adadp-delivery-guard')")
        page.call("Input.dispatchKeyEvent", {"type":"keyDown", "autoRepeat":True, **key})
        page.call("Input.dispatchKeyEvent", {"type":"keyUp", **key})
        assert page.eval("dgPosts.filter(x=>String(x).split('?')[0].endsWith('/message'))") == []
        page.eval("setInput(''); grow(); $('dg-composer-toggle').click(); true")
        show(page, sid)
        assert page.eval("!dialog.open && input.value === ''")
        page.eval("""$('dg-composer-toggle').click();
          window.staleInsert = dialog.querySelector('.dg-actions button:last-child');
          navigator.clipboard.writeText = () => new Promise(resolve => { window.finishOldCopy = resolve; });
          dialog.querySelector('.dg-actions button').click();
          true""")
        page.wait_for("Boolean(window.finishOldCopy)")
        status, created = client.request("/api/sessions", {})
        assert status == 200
        show(page, created["id"])
        show(page, sid)
        page.eval("$('dg-composer-toggle').click(); staleInsert.click(); finishOldCopy(); true")
        assert page.eval("dialog.open && input.value === '' && !dialog.querySelector('.dg-feedback').textContent")
        assert page.eval(r"""(() => {
          const b = dialog.querySelector('.dg-actions button:last-child');
          return !b.dispatchEvent(new KeyboardEvent("keydown", {key:"Enter",isComposing:true,bubbles:true,cancelable:true}));
        })()""")
        assert page.eval("dialog.open && input.value === ''")
        # Native modal backdrop consumes the whole click, not just its mouse-up.
        point = {"x": 1, "y": 1, "button": "left", "clickCount": 1}
        page.call("Input.dispatchMouseEvent", {"type":"mousePressed", **point})
        page.call("Input.dispatchMouseEvent", {"type":"mouseReleased", **point})
        page.wait_for("!dialog.open")
        assert page.eval("input.value === '' && !dgPosts.some(x=>String(x).split('?')[0].endsWith('/message'))")
        assert not provider.requests
    finally:
        page.close()


@pytest.mark.parametrize("turns,outcome,buffered", [(32,"TIMEOUT",True), (33,"TIMEOUT",True),
    (33,"CANCELLED",True), (33,"TIMEOUT",False), (33,"FINISHED",True)])
def test_guard_history_page_positions(endpoint, chrome_binary, turns, outcome, buffered):
    client, sid, _, provider, _, _ = endpoint
    c = client.hub.controller(sid)
    run = "a" * 32
    receipt = {"run":run, "outcome":outcome, "local_cleanup":"finished", "acceptance":"HOLD"}
    attrs = {"source":"freehand-host", "receipt":receipt, "summary":outcome}
    records = [dict(kind="delivery_guard_receipt", ts=1, **attrs)]
    for j in range(turns):
        records.extend([{"kind":"user","text":f"synthetic question {j+1}","ts":2+2*j},
                        {"kind":"assistant","text":f"synthetic answer {j+1}","ts":3+2*j}])
    journal = c.dir/"log"/"journal.jsonl"
    journal.parent.mkdir(exist_ok=True)
    journal.write_text("".join(json.dumps(e)+"\n" for e in records), encoding="utf-8")
    saved = journal.read_bytes()
    c.mine()  # the synthetic journal is this controller's own state, not an external turn
    if buffered:
        c.emit(dict(type="turn_end", status="dg_receipt", **attrs))
    with c.lock:
        assert any((e.get("receipt") or {}).get("run") == run for e in c.buffer) == buffered
    route = f"/api/sessions/{sid}?history=recent"
    status, recent = client.request(route)
    assert status == 200
    pos = lambda xs: [i for i, e in enumerate(xs) if (e.get("receipt") or {}).get("run")==run]
    assert len(pos(recent["history"])) == (turns == 32)
    page = CDPPage(chrome_binary)
    try:
        page.navigate(client.base + "/?token=" + client.hub.token + "#" + sid)
        page.wait_for("typeof view !== 'undefined' && Boolean(view.state && view.session && !sessionReady)")
        selector = json.dumps(f'[data-dg-run="{run}"]')
        n = f"document.querySelectorAll({selector}).length"
        def earlier():
            if turns == 33:
                assert page.eval(n)==0
                assert page.eval("document.querySelector('.earlier').loadPage()")
            assert page.eval(n)==1
            assert page.eval(f"""(() => {{
                const r=document.querySelector({selector}); const u=[...log.querySelectorAll('.user')][0];
                return u ? Boolean(r.compareDocumentPosition(u) & Node.DOCUMENT_POSITION_FOLLOWING)
                         : log.textContent.indexOf(r.textContent) < log.textContent.indexOf('synthetic question 1');
            }})()""")
        earlier()
        show(page,sid)
        earlier()
        assert journal.read_bytes()==saved and not provider.requests
        print(f"turns={turns} {outcome} buffer={buffered}: recent positions={pos(recent['history'])}; after earlier/reopen one receipt before question 1; zero sends")
    finally:
        page.close()


def assert_guard_insert_waits_for_navigation(page, a, b, c, provider):
    """Exercise the production dialog and navigation through a real renderer."""
    show(page, a)
    page.eval(r"""(() => {
      const fetchOriginal = window.fetch;
      window.guardTest = {pending: {}, posts: []};
      window.fetch = (url, options) => {
        if (options?.method === 'POST') guardTest.posts.push(String(url));
        const match = /^\/api\/sessions\/([^/?]+)\?history=recent$/.exec(String(url));
        const hold = match && guardTest.pending[match[1]];
        if (!hold) return fetchOriginal(url, options);
        return new Promise((resolve, reject) => {
          hold.finish = ok => ok ? resolve(fetchOriginal(url, options)) : reject(new Error('synthetic read failure'));
        });
      };
      guardTest.open = id => {
        const hold = guardTest.pending[id] = {};
        hold.done = openSession(id).catch(() => 'failed');
      };
      return true;
    })()""")
    q = json.dumps
    insert = "dialog.querySelector('.dg-actions button:last-child')"
    def begin(sid):
        page.eval(f"guardTest.open({q(sid)}); true")
        page.wait_for(f"Boolean(guardTest.pending[{q(sid)}].finish)")
    def finish(sid, ok):
        return page.eval(f"(() => {{const h=guardTest.pending[{q(sid)}]; delete guardTest.pending[{q(sid)}];"
                         f" h.finish({str(ok).lower()}); return h.done.then(x=>x??true);}})()")
    def panel():
        page.eval("$('dg-composer-toggle').click(); true")
        page.wait_for("dialog.open && dialog.classList.contains('dg-composer')")
    def blocked():
        assert page.eval(f"{insert}.disabled")
        page.eval(f"{insert}.click(); true")
        assert page.eval("dialog.open && input.value === ''")

    # If B fails, an A-bound panel must recover without modifying either draft.
    begin(b)
    panel()
    blocked()
    assert page.eval("!dialog.querySelector('.dg-actions button:first-child').disabled")
    assert finish(b, False) == "failed"
    assert page.eval(f"view.session === {q(a)} && dialog.open && !{insert}.disabled")

    # B's stale completion cannot release the panel opened during C's newer read.
    begin(b)
    page.wait_for("!dialog.open")
    begin(c)
    panel()
    blocked()
    assert finish(b, True) is False
    blocked()
    finish(c, True)
    page.wait_for(f"view.session === {q(c)} && !dialog.open && !sessionReady")
    assert page.eval("input.value === ''")

    # Same-session reload also blocks during the read, then allows a legitimate Insert.
    begin(c)
    panel()
    blocked()
    finish(c, True)
    page.wait_for(f"dialog.open && !{insert}.disabled")
    text = page.eval("dialog.querySelector('pre').textContent")
    page.eval(f"{insert}.click(); true")
    assert page.eval("input.value") == text

    # Returning to A (and then B) must not reveal a draft from the attempted insertions.
    show(page, a)
    assert page.eval("input.value === ''")
    show(page, b)
    assert page.eval("input.value === ''")
    show(page, c)
    assert page.eval("input.value") == text
    assert page.eval("!guardTest.posts.some(x=>x.split('?')[0].endsWith('/message'))")
    assert not provider.requests


def test_guard_insert_during_session_navigation(endpoint, chrome_binary):
    client, a, _, provider, _, _ = endpoint
    b, c = (client.request("/api/sessions", {})[1]["id"] for _ in range(2))
    page = CDPPage(chrome_binary)
    try:
        page.navigate(client.base + "/?token=" + client.hub.token)
        page.wait_for("Boolean(view.overview && !view.opening)")
        assert_guard_insert_waits_for_navigation(page, a, b, c, provider)
        for sid in (a, b, c):
            assert not list(export.journal(client.hub.controller(sid).dir))
    finally:
        page.close()


def seed_guard_cleanup(client, sid, turns, outcome):
    """Seed the state after only the cleanup write fails, without a real disk fault."""
    c = client.hub.controller(sid)
    run, other = "a" * 32, "b" * 32
    receipt = {"run":run, "outcome":outcome, "local_cleanup":"pending", "acceptance":"HOLD"}
    attrs = {"source":"freehand-host", "receipt":receipt, "summary":outcome + " Local cleanup: pending."}
    records = [dict(kind="delivery_guard_receipt", ts=1, **attrs)]
    for j in range(turns):
        records.extend([{"kind":"user","text":f"synthetic question {j+1}","ts":2+2*j},
                        {"kind":"assistant","text":f"synthetic answer {j+1}","ts":3+2*j}])
    journal = c.dir / "log" / "journal.jsonl"
    journal.parent.mkdir(exist_ok=True)
    journal.write_text("".join(json.dumps(e) + "\n" for e in records), encoding="utf-8")
    c.mine()  # the synthetic journal is this controller's own state, not an external turn
    c.emit(dict(type="turn_end", status="dg_receipt", **attrs))
    c.emit(dict(type="dg_receipt_update", status="dg_receipt", source="freehand-host",
                receipt=dict(receipt, local_cleanup="finished", persistence="failed", calls_dispatched=0),
                summary=outcome + " Local cleanup: finished. Receipt persistence failed. Acceptance: HOLD."))
    c.emit(dict(type="turn_end", status="dg_receipt", source="freehand-host",
                receipt=dict(receipt, run=other, local_cleanup="finished", persistence="failed"),
                summary="Unrelated live-only receipt"))
    return journal, run, other


def assert_guard_paged_cleanup(page, client, sid, seed, turns, provider):
    journal, run, other = seed
    saved = journal.read_bytes()
    base = f"/api/sessions/{sid}"
    def get(suffix):
        status, body = client.request(base + suffix)
        assert status == 200
        return body
    def runs(entries):
        return {e["receipt"]["run"] for e in entries if e.get("source") == "freehand-host"}
    full = get("")
    assert runs(full["history"]) == {run, other}
    recent = get("?history=recent")
    assert runs(recent["history"]) == ({run, other} if turns == 32 else {other})
    stream = []
    client.events(sid, stream)
    assert runs(stream[0]["dg_receipts"]) == runs(recent["history"])
    assert client.request(base + "?history=sent")[0] == 400
    cursor = recent["older"]
    while cursor:
        from urllib.parse import quote
        args = "&before=" + quote(cursor, safe="")
        older = get("?history=recent" + args)
        assert other not in runs(older["history"])
        sent = get("?history=sent" + args)
        assert set(sent) == {"sent", "older"} and sent["older"] == older["older"]
        assert all(s.startswith("synthetic question ") for s in sent["sent"])
        cursor = older["older"]
    for _ in range(2):
        show(page, sid)
        n = f"document.querySelectorAll('[data-dg-run={run}]').length"
        if turns > 32:
            assert page.eval(n) == 0
        while page.eval("Boolean(log.querySelector('.earlier'))"):
            assert page.eval("log.querySelector('.earlier').loadPage()")
        assert page.eval(n) == 1
        assert page.eval(f"""(() => {{
            const r=log.querySelector('[data-dg-run={run}]');
            const position = log.textContent;
            return r.dataset.dgCleanup === 'finished' && r.classList.contains('dg-error')
              && r.textContent.includes('Receipt persistence failed') && position.includes('synthetic question 1')
              && position.indexOf(r.textContent) < position.indexOf('synthetic question 1');
        }})()""")
        assert page.eval(f"document.querySelectorAll('[data-dg-run={other}]').length") == 1
    assert journal.read_bytes() == saved and not provider.requests


@pytest.mark.parametrize("turns", [32, 33, 65])
@pytest.mark.parametrize("outcome", ["TIMEOUT", "CANCELLED"])
def test_guard_paged_cleanup_write_failure(endpoint, chrome_binary, turns, outcome):
    client, sid, _, provider, _, _ = endpoint
    seed = seed_guard_cleanup(client, sid, turns, outcome)
    page = CDPPage(chrome_binary)
    try:
        page.navigate(client.base + "/?token=" + client.hub.token)
        page.wait_for("Boolean(view.overview && !view.opening)")
        assert_guard_paged_cleanup(page, client, sid, seed, turns, provider)
    finally:
        page.close()
