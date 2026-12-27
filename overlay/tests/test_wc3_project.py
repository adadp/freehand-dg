"""Deferred Windows Chrome race checks on the offline WC3 fixture."""
import json
import os

import pytest
from test_delivery_guard import endpoint
from test_web_e2e import CDPPage
from test_wc3_welcome import HOOK, START, SHOW, STATUS, choose_models, close_settings

CORRECTED = os.environ.get("FH_PROJECT_PHASE", "after") == "after"
EXTRA = r"""
(() => {
  const get = window.fetch;
  const h = window.wc3;
  h.state = []; h.hold = false; h.remembered = []; h.errors = new Set();
  const paths = PATH_ARGS;
  h.paths = paths;
  window.freehandDesktop = {
    platform: "win32", lastFolder: async () => paths.one,
    rememberFolder: (folder) => h.remembered.push(folder)
  };
  window.fetch = async (url, options) => {
    const u = new URL(url, location.href);
    if (u.pathname !== "/api/state") return get(url, options);
    const n = h.state.length, cwd = u.searchParams.get("cwd"), hold = h.hold;
    const gate = hold ? new Promise(resolve => {
      h.state.push({cwd, ready:false, release:resolve});
    }) : (h.state.push({cwd, ready:false}), null);
    const reply = await get(url, options);
    h.state[n].ready = true;
    if (gate) await gate;
    return h.errors.has(n) ? new Response('{"error":"Synthetic overview failure"}',
      {status:503,headers:{"content-type":"application/json"}}) : reply;
  };
})();
"""
MODEL = "$('model').title.startsWith('gpt-picked')"
READY = f"Boolean(({STATUS})?.classList.contains('ok'))"
DOS = "view.opening===null"


def j(value):
    return json.dumps(value)


def capture(p, number):
    p.wait_for(f"wc3.state[{number}]?.ready")
    return p.eval(f"wc3.state[{number}].cwd")


def release(p, number, failure=False):
    if failure:
        p.eval(f"wc3.errors.add({number}); true")
    p.eval(f"wc3.state[{number}].release(); true")


def select(p, name):
    p.eval(f"void openFolder(wc3.paths.{name}); true")


def complete(p):
    p.wait_for("!wc3.polling")


@pytest.mark.parametrize("case", ["folder-first", "signin-first", "superseding", "failed-project",
                                 "closed-settings", "failed-refresh"])
def test_project_auth_order(endpoint, chrome_binary, monkeypatch, case):
    client, _, _, provider, _, _ = endpoint
    import sys
    log_error = client.httpd.handle_error
    def handle(request, address):
        if not isinstance(sys.exc_info()[1], (ConnectionAbortedError, ConnectionResetError)):
            log_error(request, address)
    monkeypatch.setattr(client.httpd, "handle_error", handle)
    paths = {n:str(client.hub.cwd / n) for n in ("one","two","three")}
    from pathlib import Path
    for path in paths.values():
        Path(path).mkdir()
    p = CDPPage(chrome_binary)
    try:
        p.call("Page.addScriptToEvaluateOnNewDocument", {"source":HOOK+EXTRA.replace("PATH_ARGS",j(paths))})
        p.navigate(client.base + "/?token=" + client.hub.token)
        p.wait_for(START)
        p.wait_for("wc3.requests['/api/settings']>=1 && wc3.requests['/api/models']>=1")
        assert p.eval("view.cwd") == paths["one"]
        p.eval("""for (const [name, path] of Object.entries(wc3.paths)) {
          drafts['new:'+path]=name+' draft';
          draftFiles['new:'+path]=[{name:name+'.txt',text:name}];
        }
        bringDraft(); view.next={model:'gpt-picked',models_scope:'synthetic-scope'};
        window.testPick=view.next; wc3.hold=true; true""")
        if case in ("closed-settings","failed-refresh"):
            if case=="closed-settings":
                p.eval("wc3.result='pending'; true")
            choose_models(p)
            if case=="closed-settings":
                close_settings(p)
                p.wait_for("wc3.requests['/api/settings']>=3")
                p.eval("wc3.ready=true; wc3.polling=false; true")
                assert p.eval("wc3.state.length")==1
            else:
                complete(p)
                assert capture(p,1)==paths["one"]
                release(p,1,True)
                p.wait_for(READY)
                close_settings(p)
            assert p.eval(SHOW)==4
            p.eval("wc3.hold=false; loadOverview().then(()=>true)")
            assert p.eval(SHOW)==0
            wanted="one"
        else:
            select(p,"two")
            assert capture(p,1)==paths["two"]
            choose_models(p)
            complete(p)
            if CORRECTED:
                p.wait_for(READY)
                assert p.eval("wc3.state.length")==2
                if case=="superseding":
                    select(p,"three")
                    assert capture(p,2)==paths["three"]
                    # The newer choice settles and refreshes while the old response still has not been released.
                    release(p,2)
                    assert capture(p,3)==paths["three"]
                    release(p,3)
                    p.wait_for(SHOW+"===0")
                    release(p,1)
                    wanted="three"
                else:
                    if case=="signin-first":
                        # The sign-in callback has finished; its overview hasn't been dispatched under the gate.
                        assert p.eval("view.opening!==null && wc3.ready")
                    release(p,1,case=="failed-project")
                    wanted="one" if case=="failed-project" else "two"
                    assert capture(p,2)==paths[wanted]
                    release(p,2)
                    p.wait_for(SHOW+"===0")
            else:
                assert capture(p,2)==paths["one"]
                if case=="superseding":
                    select(p,"three")
                    assert capture(p,3)==paths["three"]
                    release(p,3)
                    p.wait_for("view.cwd===wc3.paths.three")
                    release(p,2)
                    release(p,1)
                    wanted="three"
                elif case=="signin-first":
                    release(p,2)
                    p.wait_for(READY)
                    release(p,1)
                    wanted="one"
                else:
                    release(p,1,case=="failed-project")
                    p.wait_for(DOS)
                    release(p,2)
                    wanted="one"
                p.wait_for(READY)
            p.wait_for(DOS)
            close_settings(p)
        assert p.eval("view.cwd") == paths[wanted]
        assert p.eval("localStorage.getItem('freehand.cwd')")==paths[wanted]
        assert p.eval("input.value") == wanted+" draft"
        assert p.eval("view.files.map(f=>f.name)") == [wanted+".txt"]
        assert p.eval("view.next===window.testPick && "+MODEL)
        assert p.eval("view.session===null && !view.sending")
        remembers=p.eval("wc3.remembered")
        if case in ("failed-project","closed-settings","failed-refresh"):
            assert remembers==[]
        else:
            assert remembers == [paths[wanted]]
        route = p.eval("wc3.requests")
        assert route["/api/login"]==1 and route.get("/api/workbench/connection-models",0) <= 1
        assert route.get("/api/workbench/limits",0) <= 1
        assert not any(k.endswith("/message") for k in route)
        assert provider.requests==[]
        labels={v:k for k,v in paths.items()}
        print(json.dumps({"case":case,"state":[labels.get(x,x) for x in p.eval("wc3.state.map(s=>s.cwd)")],
              "selected":wanted,"remembered":[labels[x] for x in remembers],
              "discovery":route.get("/api/models",0),"settings_check":route.get("/api/workbench/connection-models",0),
              "limits":route.get("/api/workbench/limits",0),"provider":len(provider.requests)}))
    finally:
        p.close()
