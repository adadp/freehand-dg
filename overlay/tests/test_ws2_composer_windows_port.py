"""Windows-port browser regressions for the WS2 local composer and naming fixes."""
import json
from urllib.parse import quote

import pytest

from fakes import FakeResponses
from freehand import session
from test_web_e2e import _press, _serve_page, chrome_page


@pytest.fixture
def ws2_page(tmp_path, chrome_page):
    workspace = tmp_path / "project"
    workspace.mkdir()
    provider = FakeResponses([])
    server = _serve_page(workspace, provider, chrome_page)
    try:
        chrome_page.wait_for("Boolean(view.overview) && !view.opening")
        yield chrome_page
        assert not provider.requests
        assert not chrome_page.exceptions
    finally:
        chrome_page.eval("view.stream?.close(); true")
        server.shutdown()
        server.server_close()
        provider.close()


@pytest.mark.parametrize("lang", ["en", "he"])
def test_reserved_slash_suggestion_is_local_and_starts_on_probe(ws2_page, lang):
    page = ws2_page
    page.eval(f"window.freehandLanguage({json.dumps(lang)}); true")
    page.wait_for("document.documentElement.lang === " + json.dumps(lang))
    # The optional command list can be empty, or contain a stale same-named record.
    for commands in ("[]", "[{name:'adadp-delivery-guard',description:'stale'}]"):
        assert page.eval(f"""(async () => {{
          view.commands={commands};
          setInput('/adadp'); await suggest();
          return view.popupItems.filter(i=>i.key==='/adadp-delivery-guard').length;
        }})()""") == 1
        _press(page, "Enter", 13)
        page.wait_for("dialog.open && dialog.classList.contains('dg-composer')")
        assert page.eval("dialog.querySelector('[aria-pressed=true]').dataset.mode") == "probe"
        assert page.eval("dialog.querySelector('.dg-example').textContent") == "/adadp-delivery-guard DG/1 probe"
        assert page.eval("!view.session && !input.value")
        page.eval("dialog.querySelector('.dg-head button').click();true")
        page.wait_for("!dialog.open")

    page.eval("""(async()=> {
      setInput('/adadp keep this draft',6); await suggest();
      view.popupPick(view.popupItems.find(i=>i.key==='/adadp-delivery-guard')); return true;
    })()""")
    assert page.eval("input.value") == "/adadp keep this draft"
    assert page.eval("dialog.querySelector('.dg-actions button:last-child').disabled")

    page.eval("dialog.querySelector('.dg-head button').click();setInput('/adadp-delivery-guard DG/1 probe');true")
    page.eval("send()")
    page.wait_for("document.querySelector('#log').textContent.includes('DG/1 0.3.0')")
    assert page.eval("Boolean(view.session)")


@pytest.mark.parametrize("entry,title", [("title", "Planning notes"), ("slash", "סיכום מקומי")])
def test_name_before_first_message_keeps_work_and_is_discoverable(ws2_page, isolated_home, entry, title):
    page = ws2_page
    page.eval("""(async()=> {
      await openFolder(null);
      return true;
    })()""")
    page.wait_for("!view.session && view.cwd===null && !view.opening")
    if entry == "title":
        page.eval("""setInput('draft text');
          view.files=[{name:'notes.txt', size:4, text:'keep'}];
          document.querySelector('#title').click(); true""")
    else:
        page.eval("setInput('/rename');true")
        page.eval("send()")
    page.wait_for("dialog.open && Boolean(dialog.querySelector('form input'))")
    page.eval("dialog.querySelector('form input').value="+json.dumps(title)+";dialog.querySelector('form').requestSubmit();true")
    page.wait_for("Boolean(view.session) && !view.sending && !dgLoadingSession")
    saved = page.eval("view.session")
    assert page.eval("document.querySelector('#title').textContent") == title
    assert not (isolated_home/"sessions"/saved/"messages.json").exists()
    assert session.info(isolated_home/"sessions"/saved)["title_kind"] == "manual"
    if entry == "title":
        assert page.eval("[input.value,view.files[0].name,view.files[0].text]") == ["draft text","notes.txt","keep"]
    page.eval("clearSession();true")
    page.wait_for("!view.session")
    hits = page.eval("api('/api/search?no_project=1&q="+quote(title)+"')")
    assert hits["hits"][0]["id"] == saved
    page.eval(f"openSession({json.dumps(saved)})")
    if entry == "title":
        assert page.eval("[input.value,view.files[0].name]") == ["draft text","notes.txt"]


def test_cancel_and_navigation_do_not_create_or_move_the_wrong_draft(ws2_page, isolated_home):
    page = ws2_page
    page.eval("setInput('keep my draft'); document.querySelector('#title').click(); true")
    page.wait_for("dialog.open")
    _press(page, "Escape", 27)
    page.wait_for("!dialog.open")
    assert page.eval("[input.value,view.session]") == ["keep my draft",None]
    assert not list((isolated_home/"sessions").glob("*/session.json"))
    # Real server creates the requested session. Delay only the browser's acknowledgement,
    # then clear the originating view, so the completed request must not reopen it.
    page.eval("""window.createRecorded=false;
      const realFetch=window.fetch;
      window.fetch=async (req, opts)=>{
        const response=await realFetch(req, opts);
        if (String(req)==='/api/sessions' && opts?.method==='POST') {
          window.createRecorded=true;
          await new Promise(resolve=>window.releaseCreate=resolve);
        }
        return response;
      };
      document.querySelector('#title').click();true""")
    page.wait_for("dialog.open")
    page.eval("""dialog.querySelector('form input').value='Origin title';
      dialog.querySelector('form').requestSubmit(); true""")
    page.wait_for("window.createRecorded")
    page.eval("clearSession(); setInput('new view draft'); window.releaseCreate(); true")
    page.wait_for("!view.sending")
    assert page.eval("[input.value,view.session]") == ["new view draft",None]
    created = list((isolated_home/"sessions").glob("*/session.json"))
    assert len(created)==1 and session.info(created[0].parent)["title"] == "Origin title"


def test_naming_does_not_start_a_selected_worktree(ws2_page, isolated_home):
    page = ws2_page
    page.eval("""setInput('keep my draft');
      window.freehandNewSession=()=>({worktree:{branch:'only-when-sending'}});
      document.querySelector('#title').click(); true""")
    assert page.eval("!dialog.open && !view.session && input.value==='keep my draft'")
    assert not list((isolated_home/"sessions").glob("*/session.json"))
