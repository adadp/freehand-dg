"""Local route-preview, checkpoint and receipt contract regressions."""
import json

from freehand import delivery_guard as dg, export
from test_delivery_guard import endpoint
from test_web_e2e import CDPPage

REVIEW = "/adadp-delivery-guard DG/1 mode=review wall=30s calls=1 tools=0 agents=0 require=timer,calls,tools,agents"
BODY = "Ticket IDs must remain exact strings.\n-Maya=0042\n+Maya=42\n Leo=42"

def test_read_only_route_preview(endpoint):
    client, sid, _, provider, _, _ = endpoint
    c = client.hub.controller(sid)
    before = list(export.journal(c.dir))
    def preview(text, **context):
        status, result = client.request("/api/delivery-guard-preview", {"session": sid, "text": text, **context})
        assert status == 200, result
        return result
    assert preview("Review: ordinary")["route"] == "NORMAL"
    assert preview("Review: ordinary\n" + REVIEW + "\n" + BODY) == {"route": "NORMAL", "later_header": True}
    assert preview("/adadp-delivery-guard")["route"] == "PROBE"
    assert preview(" " + REVIEW + "\n" + BODY)["route"] == "HOLD"
    assert preview(REVIEW + "\n" + BODY, attachments=True)["route"] == "HOLD"
    got = preview(REVIEW + "\n" + BODY)
    assert got["route"] == "REVIEW" and got["body"] == BODY
    assert got["limits"] == {"wall_ms": 30000, "calls": 1, "tools": 0, "agents": 0, "tokens": None}
    assert preview("/adadp-delivery-guard read only this text")["body"] == "read only this text"
    c.busy = True
    try:
        assert preview(REVIEW + "\n" + BODY)["route"] == "HOLD"
    finally:
        c.busy = False
    assert before == list(export.journal(c.dir))
    assert not c.delivery_guard and not provider.requests
    assert not list(export.journal(c.dir)) or c.agent.meta["model_calls"] == 0


def test_composer_route_and_structured_receipt(endpoint, chrome_binary):
    client, sid, _, provider, _, _ = endpoint
    page = CDPPage(chrome_binary)
    try:
        page.navigate(client.base + "/?token=" + client.hub.token)
        page.wait_for("Boolean(view.overview && !view.opening)")
        page.eval(f"openSession({json.dumps(sid)})")
        page.wait_for("Boolean(view.state && !sessionReady)")
        def fill(text):
            page.eval("input.value=" + json.dumps(text) + "; grow(); true")
        fill(REVIEW + "\n" + BODY)
        page.wait_for("document.querySelector('#dg-route').dataset.route==='REVIEW'")
        assert page.eval("document.querySelector('#dg-preview-body').textContent") == BODY
        assert not provider.requests
        fill("Review: ordinary")
        page.wait_for("document.querySelector('#dg-route').dataset.route==='NORMAL'")
        assert page.eval("document.querySelector('#dg-outgoing').hidden")
        fill(REVIEW + "\n" + BODY)
        page.wait_for("document.querySelector('#dg-route').dataset.route==='REVIEW'")
        page.eval("void send(); true")
        page.wait_for("Boolean(document.querySelector('.dg-receipt-card'))", timeout=20)
        page.wait_for("!view.state.busy")
        assert len(provider.requests) == 1
        assert page.eval("document.querySelector('.dg-receipt-card').textContent.includes('Model attempts dispatched')")
        assert page.eval("document.querySelector('.dg-receipt-card').textContent.includes('Acceptance: HOLD')")
        page.eval("freehandLanguage('he')")
        page.wait_for("document.querySelector('.dg-metrics').textContent.includes('ניסיונות מודל שנשלחו')")
        assert page.eval("getComputedStyle(document.querySelector('.dg-metrics dd')).direction") == "ltr"
        assert page.eval("document.querySelector('.dg-metrics dd').textContent.endsWith(' / 30000 ms')")
        page.eval("freehandLanguage('en')")
        page.wait_for("document.querySelector('.dg-metrics').textContent.includes('Model attempts dispatched')")
        page.wait_for("document.querySelector('#dg-route').dataset.route==='NORMAL'")
        page.eval(f"openSession({json.dumps(sid)})")
        page.wait_for("Boolean(view.state && !sessionReady && document.querySelector('.dg-receipt-card'))")
        assert page.eval("document.querySelectorAll('.dg-receipt-card').length") == 1
        assert len(provider.requests) == 1
        assert not page.exceptions
    finally:
        page.close()


def test_git_checkpoint_and_bounded_review(endpoint, chrome_binary, monkeypatch):
    from test_workbench import git
    client, sid, _, provider, _, _ = endpoint
    monkeypatch.setenv("GIT_OPTIONAL_LOCKS", "0")
    c = client.hub.controller(sid)
    cwd = c.cwd
    git(cwd, "init", "-b", "main")
    tracked = cwd / "Ticket IDs.txt"
    unrelated = cwd / "Notes.txt"
    tracked.write_text("Maya=0042\nLeo=42\n", encoding="utf-8")
    git(cwd, "add", "Ticket IDs.txt")
    git(cwd, "commit", "-m", "Synthetic baseline")
    tracked.write_text("Maya=42\nLeo=42\n", encoding="utf-8")
    unrelated.write_text("UNSELECTED_PRIVATE_FIXTURE", encoding="utf-8")
    assert c.changes()["checkpoint"] is False
    cp = c.snaps.checkpoint("synthetic checkpoint")
    assert cp and c.changes()["checkpoint"] is True and not c.changes()["files"]
    tracked.write_text("Maya=42\nLeo=42\nrequirement=exact\n", encoding="utf-8")
    assert [f["path"] for f in c.changes()["files"]] == ["Ticket IDs.txt"]
    index = (cwd / ".git" / "index").read_bytes()
    page = CDPPage(chrome_binary)
    try:
        page.navigate(client.base + "/?token=" + client.hub.token)
        page.wait_for("Boolean(view.overview && !view.opening)")
        page.eval(f"openSession({json.dumps(sid)})")
        page.wait_for("Boolean(view.state && !sessionReady && window.freehandWorkbench)")
        page.eval("showChanges(); true")
        page.wait_for("document.querySelector('#drawer-title').textContent.includes('Changes since last checkpoint')")
        page.wait_for("diffData !== null || Boolean(document.querySelector('.changes-refresh-error'))", timeout=30)
        assert page.eval("[...document.querySelectorAll('#drawer-body button')].some(b=>b.textContent==='View Git changes')"), page.eval("({drawer:view.drawer, error:view.changes?.error, text:document.querySelector('#drawer-body').innerText.slice(0,300)})")
        page.eval("[...document.querySelectorAll('#drawer-body button')].find(b=>b.textContent==='View Git changes').click()")
        page.wait_for("Boolean(document.querySelector('.git-files .wb-row.on'))")
        page.eval("document.querySelector('.git-files [data-path=\"Ticket IDs.txt\"] .file-name').click()")
        page.wait_for("Boolean(document.querySelector('.git-files [data-path=\"Ticket IDs.txt\"].on'))")
        open_review = "[...document.querySelectorAll('.wb-review button')].find(b=>b.textContent==='Review selected diff').click()"
        page.eval("input.value='preserve this draft'; grow(); " + open_review)
        page.wait_for("dialog.open && dialog.classList.contains('dg-git-review')")
        page.eval("[...dialog.querySelectorAll('button')].find(b=>b.textContent==='Cancel').click()")
        assert page.eval("input.value") == "preserve this draft"
        assert not provider.requests
        page.eval("input.value=''; grow(); " + open_review)
        page.wait_for("dialog.open && dialog.classList.contains('dg-git-review')")
        page.eval("const req=dialog.querySelector('textarea'); req.value='Ticket IDs must be exact strings.';"
                  "req.dispatchEvent(new Event('input')); true")
        page.wait_for("[...dialog.querySelectorAll('button')].some(b=>b.textContent==='Send Review'&&!b.disabled)")
        assert not provider.requests
        page.eval("[...dialog.querySelectorAll('button')].find(b=>b.textContent==='Send Review').click()")
        page.wait_for("Boolean(document.querySelector('.dg-receipt-card'))", timeout=25)
        page.wait_for("!view.state.busy")
        found, = provider.requests
        text = found["input"][0]["content"][0]["text"]
        assert "Ticket IDs must be exact strings." in text and "-Maya=0042" in text and "+Maya=42" in text
        assert "UNSELECTED_PRIVATE_FIXTURE" not in json.dumps(found)
        assert not found["tools"] and len(found["input"]) == 1
        assert (cwd / ".git" / "index").read_bytes() == index
        assert not page.exceptions
    finally:
        page.close()

def test_route_stale_response_and_locale_theme(endpoint, chrome_binary):
    client, sid, _, provider, _, _ = endpoint
    page = CDPPage(chrome_binary)
    try:
        page.navigate(client.base + "/?token=" + client.hub.token)
        page.wait_for("Boolean(view.overview && !view.opening)")
        page.eval(f"openSession({json.dumps(sid)})")
        page.wait_for("Boolean(view.state && !sessionReady)")
        page.eval("""window.delayReview = true; window.releaseRoute = null;
          const realFetch = window.fetch.bind(window);
          window.fetch = async (url, opts) => {
            const response = await realFetch(url, opts);
            if (delayReview && String(url)==='/api/delivery-guard-preview' &&
                JSON.parse(opts.body).text.startsWith('/adadp-delivery-guard')) {
              delayReview = false; await new Promise(resolve => { releaseRoute=resolve; });
            }
            return response;
          }; true""")
        page.eval("input.value="+json.dumps(REVIEW+"\n"+BODY)+"; grow(); true")
        page.wait_for("Boolean(releaseRoute)")
        page.eval("input.value='Review: regular'; grow(); true")
        page.wait_for("document.querySelector('#dg-route').dataset.route==='NORMAL'")
        page.eval("releaseRoute(); new Promise(r=>setTimeout(r,250))")
        assert page.eval("document.querySelector('#dg-route').dataset.route") == "NORMAL"
        page.eval("input.value="+json.dumps(REVIEW+"\n"+BODY)+"; grow(); true")
        page.wait_for("document.querySelector('#dg-route').dataset.route==='REVIEW'")
        for lang in ("en", "he"):
            for theme in ("light", "dark", "cab-parchment", "omarchy"):
                page.eval(f"freehandLanguage({json.dumps(lang)}); applyTheme({json.dumps(theme)}); renderRoute(routeResult); true")
                assert page.eval("document.documentElement.dir") == ("rtl" if lang == "he" else "ltr")
                assert page.eval("document.querySelector('#dg-route').dataset.route") == "REVIEW"
                assert page.eval("document.querySelector('#dg-preview-body').textContent") == BODY
                assert page.eval("getComputedStyle(document.querySelector('#dg-route')).color") != page.eval("getComputedStyle(document.querySelector('#composer')).backgroundColor")
        page.eval("view.files.push({name:'fixture',text:'synthetic'}); drawThumbs(); true")
        page.wait_for("document.querySelector('#dg-route').dataset.route==='HOLD'")
        assert not provider.requests
        assert not page.exceptions
    finally:
        page.close()

def test_new_conversation_guard_preview_binds_selected_model_and_effort(endpoint, chrome_binary):
    client, sid, _, provider, _, _ = endpoint
    page = CDPPage(chrome_binary)
    try:
        page.navigate(client.base + "/?token=" + client.hub.token)
        page.wait_for("Boolean(view.overview && !view.opening)")
        page.eval("newConversation()")
        page.wait_for("!view.session && !view.opening && Boolean(view.overview)")
        page.eval("chooseNext('model', 'synthetic-next', view.overview.models_scope); chooseNext('reasoning_effort', 'high'); true")
        page.eval("setInput(" + json.dumps(REVIEW + "\n" + BODY) + "); grow(); true")
        page.wait_for("routeResult !== null")
        selected = page.eval("({model:routeResult.model, route:routeResult.route, reason:routeResult.reason, next:view.next, input:routeInput().model})")
        assert selected["route"] == "REVIEW" and selected["model"] == "synthetic-next", selected
        assert page.eval("routeInput().reasoning_effort") == "high"
        assert page.eval("Boolean(routeResult.auth?.route)")
        assert not provider.requests
        # This is the actual composer Send path, not a direct endpoint fixture.
        page.eval("void send(); true")
        page.wait_for("Boolean(view.session && document.querySelector('.dg-receipt-card'))", timeout=25)
        page.wait_for("!view.state.busy")
        assert page.eval("document.querySelector('.dg-receipt-card').textContent.includes('FINISHED')")
        assert len(provider.requests) == 1 and provider.requests[0]["model"] == "synthetic-next"
        assert provider.requests[0]["reasoning"]["effort"] == "high"
        assert provider.requests[0]["tools"] == []
        assert not page.exceptions
    finally:
        page.close()
