"""Offline WC3 reproduction with a scripted local provider and browser auth responses."""
import json
import os

import pytest

from test_delivery_guard import endpoint
from test_web_e2e import CDPPage

FIXED = os.environ.get("FH_WELCOME_PHASE", "after") == "after"
HOOK = r"""
(() => {
  const fetchReal = window.fetch.bind(window);
  const h = window.wc3 = {ready:false, result:"success", polling:false, requests:{}};
  const profile = (id, ready) => ({id, name:id==="chat"?"Synthetic ChatGPT":"Offline alternate",
    config:{provider:id==="chat"?"openai-responses":"anthropic",auth:id==="chat"?"chatgpt":"api_key",
      model:id==="chat"?"gpt-synthetic":"alternate"},default_model:"gpt-synthetic", credential:{ready}});
  const json = (body) => new Response(JSON.stringify(body), {headers:{"content-type":"application/json"}});
  window.fetch = async (url, options) => {
    const u = new URL(url, location.href), p = u.pathname;
    if (u.origin !== location.origin) throw Error("test blocked non-loopback fetch");
    h.requests[p] = (h.requests[p] || 0) + 1;
    if (p === "/api/login") {h.polling = true; return json({signin:{}});}
    if (p === "/api/workbench/connections") return json({active:"chat",
      items:[profile("chat",h.ready),profile("alt",true)],presets:[]});
    if (p === "/api/workbench/connection-models") return json({models:[]});
    if (p === "/api/workbench/limits") return json({items:[]});
    if (p === "/api/models") return json({models:[], models_scope:"synthetic-scope"});
    const response = await fetchReal(url, options);
    if (p === "/api/state" && response.ok) return json({...await response.json(),ready:h.ready,
      model:"gpt-synthetic", connection:"chat", service:"ChatGPT", models_scope:"synthetic-scope"});
    if (p === "/api/settings" && response.ok && h.polling) {
      if (h.result === "success") {h.ready = true; h.polling = false; return json({...await response.json(),signin:{done:true}});}
      if (h.result === "fail") {h.polling = false; return json({...await response.json(),signin:{error:"Synthetic sign-in failed"}});}
    }
    return response;
  };
})();
"""
START = "typeof view !== 'undefined' && Boolean(view.overview && document.querySelector('#log > .welcome'))"
SHOW = "document.querySelectorAll('#log > .welcome [data-service]').length"
STATUS = "document.querySelector('.models-hero .status')"
SIGN = r"""(() => {
const key = [...document.querySelectorAll(".conn-sub button")].find(b=>b.textContent.includes("ChatGPT"));
if (!key) throw Error("Missing synthetic sign-in control");
key.click(); return true;
})()"""


def choose_models(p):
    p.eval('document.querySelector("#settings").click(); true')
    p.wait_for("Boolean(document.querySelector('dialog.settings[open] .settings-select'))")
    p.eval("""const s0 = document.querySelector("dialog.settings .settings-select");
    if(s0.value!=="account") {s0.value="account"; s0.dispatchEvent(new Event("change",{bubbles:true}));} true""")
    p.wait_for("Boolean(" + STATUS + ")")
    p.wait_for("Boolean(document.querySelector('.conn-sub button'))")
    p.eval(SIGN)
    p.wait_for("wc3.requests['/api/login'] > 0")


def close_settings(p):
    p.eval("document.querySelector('dialog.settings[open] .settings-close').click(); true")
    p.wait_for("!document.querySelector('dialog.settings[open]')")


@pytest.mark.parametrize("language", ["en", "he"])
@pytest.mark.parametrize("scenario", ["success", "fail", "cancel", "active"])
def test_wc3(endpoint, chrome_binary, language, scenario, monkeypatch):
    client, sid, _, provider, _, _ = endpoint
    # Detached sockets during Chrome teardown are harmless. Retain all other server errors.
    import sys
    handle_error = client.httpd.handle_error
    def handle(request, address):
        if not isinstance(sys.exc_info()[1], (ConnectionAbortedError, ConnectionResetError)):
            handle_error(request, address)
    monkeypatch.setattr(client.httpd, "handle_error", handle)
    p = CDPPage(chrome_binary)
    try:
        p.call("Page.addScriptToEvaluateOnNewDocument", {"source": HOOK})
        p.navigate(client.base + "/?token=" + client.hub.token + ("#"+sid if scenario=="active" else ""))
        if scenario=="active":
            p.wait_for("typeof view !== 'undefined' && Boolean(view.session && view.state && !sessionReady && !view.opening)")
        else:
            p.wait_for(START)
            assert p.eval(SHOW) == 4
        p.eval('window.freehandLanguage(' + json.dumps(language) + '); true')
        p.wait_for("document.documentElement.lang === "+json.dumps(language))
        p.eval("""setInput("WC3 draft text"); input.setSelectionRange(1, 5);
        view.files.push({name:"synthetic.txt",text:"synthetic"}); drawThumbs();
        view.next={model:"gpt-picked",models_scope:"synthetic-scope"};
        window.saved={session:view.session,cwd:view.cwd,path:location.href,node:log.firstElementChild,
          state:view.state, stream:view.stream, files:view.files, pick:view.next, thumb:$("thumbs").firstElementChild};
        true""")
        if scenario == "active":
            p.eval("view.sending=true; true")  # synthetic in-flight state; no send
        p.eval("wc3.result="+json.dumps("pending" if scenario=="cancel" else "success" if scenario=="active" else scenario))
        choose_models(p)
        if scenario == "cancel":
            close_settings(p)
            p.wait_for("!document.querySelector('.signin-consent') && wc3.requests['/api/settings']>=3")
        elif scenario == "fail":
            p.wait_for("!wc3.polling")
            close_settings(p)
        else:
            p.wait_for(f"Boolean(({STATUS})?.classList.contains('ok'))")
            if scenario=="success" and FIXED:
                p.wait_for(SHOW+" === 0 && !document.querySelector('#model').hidden", timeout=4)
            close_settings(p)
        if scenario == "success":
            cards = p.eval(SHOW)
            print(language, scenario, "cards after sign-in and close:",cards)
            assert cards == (0 if FIXED else 4)
            if FIXED:
                assert p.eval("!$('model').hidden && $('model').title.startsWith('gpt-picked')")
            immediate = p.eval("wc3.requests")
            assert immediate["/api/models"] == 1
            assert immediate["/api/workbench/connection-models"] == 1
            assert immediate.get("/api/workbench/limits", 0) == 0
            assert immediate["/api/state"] == (2 if FIXED else 1)
            print(language, "immediate success: one existing model prefetch and one existing Models check;",
                  "zero limits requests; overview count", immediate["/api/state"])
            p.eval("wc3.ready=false; loadOverview().then(()=>true)")  # next ordinary local state read
            assert p.eval(SHOW)==4
            assert p.eval("$('model').hidden")

        if scenario in ("fail", "cancel"):
            assert p.eval(SHOW) == 4 and not p.eval("wc3.ready")
        preserved = p.eval("""({draft:input.value==='WC3 draft text', selection:input.selectionStart===1 && input.selectionEnd===5,
          thumbnail:$("thumbs").firstElementChild===saved.thumb, attachments:view.files===saved.files && view.files[0].name==='synthetic.txt', model:view.next===saved.pick,
          session:view.session===saved.session, location:location.href===saved.path, cwd:view.cwd===saved.cwd,
          state:view.state===saved.state, stream:view.stream===saved.stream})""")
        assert all(preserved.values()), preserved
        if scenario == "active":
            assert p.eval("view.sending && log.firstElementChild===saved.node")
        dir_ = "rtl" if language=="he" else "ltr"
        assert p.eval("document.documentElement.dir") == dir_
        if language=="he" and scenario in ("fail","cancel"):
            p.wait_for("/[\\u0590-\\u05ff]/.test(document.querySelector('.setup-lede').textContent)")
        counts = p.eval("wc3.requests")
        print(language, scenario, "local route counts:", json.dumps({k:v for k,v in counts.items()
              if k in ("/api/login","/api/state","/api/workbench/connections","/api/workbench/connection-models",
                       "/api/workbench/limits","/api/models")}, sort_keys=True))
        assert counts["/api/login"] == 1
        assert not any(k.endswith("/message") for k in counts)
        assert provider.requests == []
    finally:
        p.close()
