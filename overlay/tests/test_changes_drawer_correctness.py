"""Offline browser checks of the final Changes drawer behavior."""
import json
import threading

import pytest

from freehand import server, session
from test_web_e2e import chrome_page  # noqa: F401
from test_web_timeline import page  # noqa: F401
from test_web_ui import diff_fixture


@pytest.mark.parametrize("case", ["normal", "cancel", "before", "pending", "before-return", "pending-return"])
def test_revert_file_stays_in_origin(tmp_path, isolated_home, chrome_page, case):
    project = tmp_path / "project"
    project.mkdir()
    target, other = project / "feature.txt", project / "other.txt"
    target.write_bytes(b"original\n")
    other.write_bytes(b"other original\n")
    session.set_trust(project, True)
    httpd, hub = server.make_server(project, 0)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    browser = chrome_page
    try:
        origin, alternate = hub.create(project), hub.create(project)
        start = origin.snaps.checkpoint("synthetic opening")
        target.write_bytes(b"edited\n")
        other.write_bytes(b"other edited\n")
        origin.snaps.finish(start, origin.snaps._commit("synthetic end"))
        browser.navigate(server.address(httpd, hub))
        browser.wait_for("Boolean(view.overview)")
        browser.eval("""
            window.probe = {reverts:[], refreshes:[], toasts:[]};
            const realApi = api, realToast = toast, realRevert = revertFile;
            toast = (...args) => { probe.toasts.push(args[0]); return realToast(...args); };
            revertFile = (...args) => (probe.operation = realRevert(...args));
            api = async (url, body) => {
              if (url.endsWith('/changes')) probe.refreshes.push(url);
              if (!url.endsWith('/revert-files')) return realApi(url, body);
              probe.reverts.push([url, body]);
              if (probe.normal && url === probe.origin) return realApi(url, body);
              // Record the requested ID without mutating either session in the race cases.
              return new Promise(resolve => { probe.reply = resolve; });
            };
            true
        """)
        sid, alt = origin.dir.name, alternate.dir.name
        url = f"/api/sessions/{sid}/revert-files"
        browser.eval(f"probe.origin={json.dumps(url)}; probe.normal={json.dumps(case == 'normal')}; true")
        browser.eval(f"openSession({json.dumps(sid)})")
        browser.eval("showChanges()")
        assert browser.eval("document.querySelectorAll('.d-file .danger').length") == 2
        payload = browser.eval("({paths:['feature.txt'], commit:diffData.data.commit, to:diffData.data.to})")
        assert payload["commit"] == start and payload["to"]
        browser.eval("document.querySelector('.d-file[data-path=\"feature.txt\"] .danger').click()")
        browser.wait_for("dialog.open")
        action = ".danger" if case != "cancel" else ".row button:first-child"
        if case.startswith("pending"):
            browser.eval("dialog.querySelector('.danger').click()")
            browser.wait_for("Boolean(probe.reply)")
        if case.startswith(("before", "pending")):
            browser.eval(f"openSession({json.dumps(alt)})")
            if case.endswith("return"):
                browser.eval(f"openSession({json.dumps(sid)})")
        browser.eval("probe.refreshes=[]; probe.toasts=[]; true")
        if case.startswith("pending"):
            browser.eval("probe.reply({files:['feature.txt']}); true")
        else:
            browser.eval(f"dialog.querySelector({json.dumps(action)}).click()")
        # Let the exact operation settle before asserting the absence of side effects.
        assert browser.eval("Promise.race([probe.operation.then(()=>true), new Promise(r=>setTimeout(()=>r(false), 30000))])")
        if case == "normal":
            assert browser.eval("probe.reverts") == [[url, payload]]
            assert browser.eval("probe.refreshes") == [f"/api/sessions/{sid}/changes"]
            assert browser.eval("probe.toasts") == ['Reverted “feature.txt”']
            assert target.read_bytes() == b"original\n"
            assert browser.eval("document.querySelector('.d-file').dataset.path") == "other.txt"
        else:
            assert browser.eval("probe.reverts") == (
                [[url, payload]] if case.startswith("pending") else []
            )
            assert browser.eval("probe.refreshes") == []
            assert browser.eval("probe.toasts") == []
            assert target.read_bytes() == b"edited\n"
        assert other.read_bytes() == b"other edited\n"
        assert not browser.exceptions
    finally:
        browser.eval("stopListening()")
        httpd.shutdown()
        httpd.server_close()


@pytest.mark.parametrize("language", ["en", "he"])
@pytest.mark.parametrize("previous", ["empty", "disabled", "populated"])
def test_failed_changes_renders_only_current_assertions(page, language, previous):
    success = {
        "empty": {"files": [], "label": "Synthetic prior result", "checkpoint": True},
        "disabled": {"files": [], "label": "Synthetic prior result", "off": "Synthetic disabled reason"},
        "populated": diff_fixture(),
    }[previous]
    page.eval(f"""
        window.responses = [{json.dumps(success)}, null, {json.dumps(success)}];
        window.requests = [];
        api = async url => {{
          requests.push(url);
          const reply = responses.shift();
          if (!reply) throw new Error("Synthetic refresh failed");
          return reply;
        }};
        view.session = 'fixture';
        freehandLanguage({json.dumps(language)});
        showChanges()
    """)
    assert page.eval("getComputedStyle(document.documentElement).direction") == ("rtl" if language == "he" else "ltr")
    assert page.eval("Boolean(document.querySelector('.panel-empty'))") == (previous != "populated")
    if previous == "populated":
        page.eval("""(() => {
          const first = document.querySelector('.d-file');
          first.open = false;
          document.querySelector('.d-list button:nth-child(2)').click();
          window.anchor = () => document.querySelectorAll('.d-file')[1].getBoundingClientRect().top;
          window.before = anchor();
        })()""")
    else:
        expected = {
            ("en", "empty"): "No changes since last checkpoint", ("en", "disabled"): "Changes are not tracked here",
            ("he", "empty"): "אין שינויים מאז נקודת הבדיקה האחרונה", ("he", "disabled"): "שינויים לא נעקבים כאן",
        }[(language, previous)]
        page.wait_for(f"document.querySelector('.panel-empty h3').textContent === {json.dumps(expected)}")
    page.eval("refreshChanged()")
    assert page.eval("!document.querySelector('.panel-empty')")
    assert page.eval("!document.querySelector('.d-file .danger, .undo-these')")
    assert page.eval("view.changes.error") == "Synthetic refresh failed"
    assert page.eval("!('off' in view.changes) && !('files' in view.changes)")
    assert "Synthetic refresh failed" in page.eval("document.querySelector('.changes-refresh-error[role=alert]').textContent")
    retry = "ניסיון חוזר" if language == "he" else "Try again"
    page.wait_for(f"document.querySelector('.changes-refresh-error button').textContent === {json.dumps(retry)}")
    if previous == "populated":
        stale = ("מוצגת השוואת הקבצים האחרונה שנטענה בהצלחה. ייתכן שאינה עדכנית." if language == "he"
                 else "Showing the last successful diff. It may be out of date.")
        page.wait_for(f"document.querySelector('.changes-refresh-error').textContent.includes({json.dumps(stale)})")
        assert page.eval("document.querySelectorAll('.d-file').length") == 3
        assert page.eval("!document.querySelector('.d-file').open")
        assert abs(page.eval("anchor() - before")) < 3
    page.eval("document.querySelector('.changes-refresh-error button').click()")
    page.wait_for("!document.querySelector('.changes-refresh-error')")
    assert page.eval("requests") == ["/api/sessions/fixture/changes"] * 3
    assert page.eval("Boolean(document.querySelector('.panel-empty'))") == (previous != "populated")
    if previous == "populated":
        assert page.eval("Boolean(document.querySelector('.d-file .danger, .undo-these'))")
        assert page.eval("!document.querySelector('.d-file').open")
        assert abs(page.eval("anchor() - before")) < 3
    else:
        page.wait_for(f"document.querySelector('.panel-empty h3').textContent === {json.dumps(expected)}")
    page.eval("view.session=null")
