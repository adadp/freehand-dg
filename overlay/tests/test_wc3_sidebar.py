"""Run the actual sidebar timer in the existing Windows CDP/loopback fixture."""
import json
import os
from pathlib import Path
import sys

import pytest
from test_delivery_guard import endpoint
from test_web_e2e import CDPPage
from test_wc3_welcome import HOOK, START, SHOW, choose_models, close_settings
from test_wc3_project import EXTRA, READY, DOS, capture, release, select

AFTER = os.environ.get("FH_SIDEBAR_PHASE", "after") == "after"

TIMER = r"""
(() => {
  const h = wc3, interval = window.setInterval.bind(window);
  const now = Date.now(); h.clock = 0;
  Date.now = () => now + h.clock;
  window.setInterval = (callback, ms, ...args) => {
    if (ms === 3000) {
      if (h.tick) throw Error("Unexpected second sidebar timer");
      h.tick = callback;
      return 0;
    }
    return interval(callback, ms, ...args);
  };
})();
"""


@pytest.mark.parametrize("case", ["project-first", "timer-first", "auth", "busy", "failed", "superseded"])
def test_sidebar_project_race(endpoint, chrome_binary, monkeypatch, case):
    if not AFTER and case not in ("project-first", "timer-first"):
        pytest.skip("unchanged source: only the two competing response orders")
    client, _, _, provider, _, _ = endpoint
    log_error = client.httpd.handle_error
    def handle(request, address):
        if not isinstance(sys.exc_info()[1], (ConnectionAbortedError, ConnectionResetError)):
            log_error(request, address)
    monkeypatch.setattr(client.httpd, "handle_error", handle)
    paths = {n:str(client.hub.cwd / n) for n in ("one","two","three")}
    for path in paths.values():
        Path(path).mkdir()
    p = CDPPage(chrome_binary)
    try:
        p.call("Page.addScriptToEvaluateOnNewDocument", {
            "source":HOOK+EXTRA.replace("PATH_ARGS",json.dumps(paths))+TIMER})
        p.navigate(client.base + "/?token=" + client.hub.token)
        p.wait_for(START + " && Boolean(wc3.tick)")
        p.wait_for("wc3.requests['/api/models']===1")
        p.eval("""for (const [name,path] of Object.entries(wc3.paths)) {
          drafts['new:'+path]=name+' draft';
          draftFiles['new:'+path]=[{name:name+'.txt',text:name}];
        }
        bringDraft(); view.next={model:'gpt-picked',models_scope:'synthetic-scope'};
        window.testPick=view.next; window.initialOverview=view.overview; wc3.hold=true; true""")
        assert p.eval("view.cwd")==paths["one"]
        select(p,"two")
        assert capture(p,1)==paths["two"]
        if case=="busy":
            p.eval("""view.overview.projects.push({sessions:[{id:'synthetic-other',busy:true}]}); true""")
        else:
            p.eval("wc3.clock=21000; true")
        # Invoke the actual scheduled callback exactly at a due tick, with no other timers involved.
        p.eval("document.activeElement.blur(); wc3.tick(); true")
        if not AFTER:
            assert capture(p,2)==paths["one"]
            if case=="timer-first":
                release(p,2)
                p.wait_for("view.overview!==initialOverview && view.opening!==null")
                # Allow the released response and its body to settle on the DOM event loop.
                p.eval("new Promise(r=>setTimeout(r,0)).then(()=>true)")
                release(p,1)
            else:
                release(p,1)
                p.wait_for(DOS)
                release(p,2)
            wanted="one"
            p.wait_for(DOS)
            assert p.eval("wc3.state.length")==3
        else:
            # fetch is entered synchronously by loadOverview; a skipped poll must not dispatch at all.
            assert p.eval("wc3.state.length")==2
            wanted="two"
            if case=="auth":
                choose_models(p)
                p.wait_for(READY)
                assert p.eval("wc3.state.length")==2
                release(p,1)
                assert capture(p,2)==paths["two"]
                release(p,2)
                p.wait_for(SHOW+"===0")
                close_settings(p)
            elif case=="superseded":
                select(p,"three")
                assert capture(p,2)==paths["three"]
                p.eval("document.activeElement.blur(); wc3.tick(); true")
                assert p.eval("wc3.state.length")==3
                release(p,2)
                p.wait_for(DOS)
                assert p.eval("view.cwd")==paths["three"]
                release(p,1)
                wanted="three"
            else:
                release(p,1,case=="failed")
                if case=="failed":
                    wanted="one"
            p.wait_for(DOS)
            # Same fake-clock instant. Idle tests prove the skipped tick didn't advance last.
            # In the busy case let the ordinary 20s idle throttle apply once the busy row is gone.
            if case=="busy":
                assert p.eval("wc3.clock")==0
                p.eval("wc3.clock=21000; true")
            n=p.eval("wc3.state.length")
            p.eval("document.activeElement.blur(); wc3.tick(); true")
            assert capture(p,n)==paths[wanted]
            release(p,n)
            p.eval("document.activeElement.blur(); wc3.tick(); true")
            assert p.eval("wc3.state.length")==n+1  # clock recorded after an actual poll
        assert p.eval("view.cwd")==paths[wanted]
        assert p.eval("localStorage.getItem('freehand.cwd')")==paths[wanted]
        assert p.eval("wc3.remembered")==([] if case=="failed" else [paths[wanted]])
        assert p.eval("input.value")==wanted+" draft"
        assert p.eval("view.files.map(f=>f.name)")==[wanted+".txt"]
        assert p.eval("view.next===window.testPick && view.next.model==='gpt-picked' && view.next.models_scope==='synthetic-scope'")
        assert p.eval("view.session===null && !view.sending")
        route=p.eval("wc3.requests")
        assert route.get("/api/login",0)==int(case=="auth")
        assert route.get("/api/workbench/connection-models",0)==int(case=="auth")
        assert route.get("/api/workbench/limits",0)==0
        assert route["/api/models"]==1  # synthetic startup discovery only
        assert provider.requests==[] and not any(k.endswith("/message") for k in route)
        labels={v:k for k,v in paths.items()}
        print(json.dumps({"scenario":case,"overviews":[labels[x] for x in p.eval("wc3.state.map(s=>s.cwd)")],
          "selected":wanted,"remembered":[labels[x] for x in p.eval("wc3.remembered")],
          "draft_attachment_model":"pass","local_routes":{k:v for k,v in route.items() if k in (
          "/api/state","/api/models","/api/login","/api/workbench/connections","/api/settings",
          "/api/workbench/connection-models","/api/workbench/limits")},"provider_transport":len(provider.requests)}))
    finally:
        p.close()
