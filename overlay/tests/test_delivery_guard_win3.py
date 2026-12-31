# SPDX-FileCopyrightText: 2026 ADADP AI LTD
# SPDX-License-Identifier: MIT
"""Win.3 renderer contract: keep review context on failed seal, not a new capture."""
import json

from test_delivery_guard_evidence import endpoint, project, all_receipts, open_page, click_view, drawer_api
from test_delivery_guard_phase_a import actual_review
from repl_driver import wait_until


FORM = "#dg-evidence-panel .dg-ev-form"
FIELDS = {"requirement": "Keep tax at 17%.", "scope": "billing",
          "exclusions": "shipping", "files": "src/billing.py\nsrc/billing.py"}


def snapshot(page):
    return page.eval("""(() => {
      const f=document.querySelector('#dg-evidence-panel .dg-ev-form');
      if(!f) return null;
      return Object.fromEntries([...f.querySelectorAll('input,textarea,select')].map(e=>[e.name||'review',e.value]));
    })()""")


def fill(page, name, value):
    page.eval("(() => { const e=document.querySelector(" + json.dumps(FORM + " [name=" + name + "]") + ");"
              "e.value=" + json.dumps(value) + ";e.dispatchEvent(new Event('input',{bubbles:true}));return true;})()")


def seals(ep):
    return [r for r in all_receipts(ep[0],ep[1])
            if (r.get("evidence") or {}).get("action") == "seal" and r.get("outcome") == "FINISHED"]


def test_failed_bound_seal_preserves_exact_input_then_corrects_without_standalone(endpoint, chrome_binary, tmp_path):
    project(endpoint, tmp_path)
    review = actual_review(endpoint)
    page = open_page(endpoint, chrome_binary, endpoint[1])
    try:
        click_view(page, review["run"])
        page.wait_for("document.querySelector('#dg-evidence-panel .dg-ev-form select')?.value === " + json.dumps(review["run"]))
        for name, value in FIELDS.items():
            fill(page, name, value)
        before = snapshot(page)
        assert before == {**FIELDS, "review": review["run"]}
        count = len(all_receipts(endpoint[0], endpoint[1]))
        page.eval("document.querySelector('#dg-evidence-panel .dg-ev-form').requestSubmit(); true")
        wait_until(lambda: any(r["outcome"] == "HOLD" for r in all_receipts(endpoint[0], endpoint[1])[count:]), what="seal refusal")
        page.wait_for("Boolean(document.querySelector('#dg-evidence-panel .dg-ev-form button[type=submit]:not(:disabled)'))")
        assert not seals(endpoint)
        assert snapshot(page) == before
        fill(page, "files", "src/billing.py")
        page.eval("document.querySelector('#dg-evidence-panel .dg-ev-form').requestSubmit(); true")
        wait_until(lambda: len(seals(endpoint)) == 1, what="bound seal after correction")
        assert seals(endpoint)[0]["evidence"]["kind"] == "bound_review"
        assert seals(endpoint)[0]["evidence"]["review"]["receipt_id"] == review["run"]
        assert seals(endpoint)[0]["evidence"]["requirement"] == FIELDS["requirement"]
        assert not endpoint[3].requests
    finally:
        page.close()



def test_bound_form_draft_clears_only_on_real_selection_change(endpoint, chrome_binary, tmp_path):
    project(endpoint, tmp_path)
    first = actual_review(endpoint)
    second = actual_review(endpoint)
    page = open_page(endpoint, chrome_binary, endpoint[1])
    try:
        click_view(page, first["run"])
        page.wait_for("document.querySelector('#dg-evidence-panel .dg-ev-form select')?.value === " + json.dumps(first["run"]))
        for name, value in FIELDS.items():
            fill(page, name, value)
        before = snapshot(page)
        # Close and reopen the same selection, which causes an actual host status refresh.
        page.eval("window.__oldSealForm=document.querySelector('#dg-evidence-panel .dg-ev-form'); true")
        page.eval("document.getElementById('dg-evidence-open').click(); true")
        page.eval("document.getElementById('dg-evidence-open').click(); true")
        page.wait_for("document.querySelector('#dg-evidence-panel .dg-ev-form select')?.value === " + json.dumps(first["run"]))
        page.wait_for("document.querySelector('#dg-evidence-panel .dg-ev-form') !== window.__oldSealForm")
        assert snapshot(page) == before
        click_view(page, second["run"])
        page.wait_for("document.querySelector('#dg-evidence-panel .dg-ev-form select')?.value === " + json.dumps(second["run"]))
        after = snapshot(page)
        assert after == {"review": second["run"], "requirement": "", "scope": "", "exclusions": "", "files": ""}
        assert not seals(endpoint)
    finally:
        page.close()


def test_new_seal_from_bound_evidence_preserves_binding(endpoint, chrome_binary, tmp_path):
    root = project(endpoint, tmp_path)
    review = actual_review(endpoint)
    old = drawer_api(endpoint, endpoint[1], "seal", {"review": review["run"], **{k:v for k,v in FIELDS.items() if k != "files"}, "files": ["src/billing.py"]})["receipt"]
    assert old["outcome"] == "FINISHED"
    page = open_page(endpoint, chrome_binary, endpoint[1])
    try:
        click_view(page, old["run"])
        page.wait_for("Boolean(document.querySelector('#dg-evidence-panel .dg-ev-banner.current'))")
        page.eval("[...document.querySelectorAll('#dg-evidence-panel button')].find(b=>b.textContent.startsWith('New seal')).click(); true")
        page.wait_for("document.querySelector('#dg-evidence-panel .dg-ev-form select')?.value === " + json.dumps(review["run"]))
        assert snapshot(page)["review"] == review["run"]
        assert snapshot(page)["requirement"] == FIELDS["requirement"]
        assert len(seals(endpoint)) == 1
    finally:
        page.close()


def test_stale_bound_seal_requires_new_review_instead_of_standalone(endpoint, chrome_binary, tmp_path):
    root = project(endpoint, tmp_path)
    review = actual_review(endpoint)
    seal = drawer_api(endpoint, endpoint[1], "seal", {"review": review["run"], "files": ["src/billing.py"]})["receipt"]
    assert seal["outcome"] == "FINISHED"
    (root / "src" / "billing.py").write_text("def total():\n    return 18\n", encoding="utf-8")
    page = open_page(endpoint, chrome_binary, endpoint[1])
    try:
        click_view(page, seal["run"])
        page.wait_for("Boolean(document.querySelector('#dg-evidence-panel .dg-ev-banner.stale'))")
        assert page.eval("[...document.querySelectorAll('#dg-evidence-panel button')].some(b=>b.textContent==='Review changes again')")
        assert not page.eval("[...document.querySelectorAll('#dg-evidence-panel button')].some(b=>b.textContent.startsWith('New seal'))")
        assert page.eval("[...document.querySelectorAll('#dg-evidence-panel button')].find(b=>b.textContent.startsWith('Record approval')).disabled")
        assert len(seals(endpoint)) == 1
        assert not endpoint[3].requests
    finally:
        page.close()



def test_git_and_evidence_share_one_visible_side_slot(endpoint, chrome_binary, tmp_path):
    root = project(endpoint, tmp_path)
    from freehand import session
    session.set_trust(root, True)
    client = endpoint[0]
    status, created = client.request("/api/sessions", {"cwd": str(root)})
    assert status == 200, created
    sid = created["id"]
    assert drawer_api(endpoint, sid, "seal", {"requirement": "Keep tax at 17%."})["receipt"]["outcome"] == "FINISHED"
    page = open_page(endpoint, chrome_binary, sid)
    try:
        page.eval("window.freehandPanels.openPanel('git'); true")
        page.wait_for("Boolean(document.querySelector('#drawer .git-content'))")
        page.eval("window.__gitPanel=document.querySelector('#drawer .git-content'); true")
        page.eval("document.getElementById('dg-evidence-open').click(); true")
        page.wait_for("Boolean(document.querySelector('#dg-evidence-panel .dg-ev-req'))")
        for w,h in [(1920,1080),(1440,900),(1366,768),(1280,800),(1024,768),(768,900),(720,960)]:
            page.call("Emulation.setDeviceMetricsOverride", {"width":w,"height":h,"deviceScaleFactor":1,"mobile":False})
            state=page.eval("""(() => {
                const g=document.querySelector('#drawer'),e=document.querySelector('#dg-evidence-panel'),
                  rect=e.getBoundingClientRect();
                return {git:g.getClientRects().length>0, evidence:e.getClientRects().length>0,
                  bounds:rect.top>=-1&&rect.left>=-1&&rect.bottom<=innerHeight+1&&rect.right<=innerWidth+1};
            })()""")
            assert state == {"git": False, "evidence": True, "bounds": True}, (w,h,state)
        # Returning to the existing panel preserves its actual DOM state, not a freshly loaded Git panel.
        page.eval("window.freehandPanels.togglePanel(); true")
        page.wait_for("document.getElementById('dg-evidence-panel').hidden && !document.getElementById('drawer').hidden")
        assert page.eval("document.querySelector('#drawer .git-content')===window.__gitPanel")
        assert page.eval("document.getElementById('drawer').getClientRects().length>0")
    finally:
        page.close()



def test_automatic_empty_drawer_read_is_audited_without_chat_noise(endpoint, chrome_binary, tmp_path):
    project(endpoint, tmp_path)
    page = open_page(endpoint, chrome_binary, endpoint[1])
    def observations():
        try:
            return [r for r in all_receipts(endpoint[0], endpoint[1]) if r.get("passive_status")]
        except FileNotFoundError:
            return []  # No audit journal exists before the first action.
    try:
        for _ in range(3):
            count = len(observations())
            page.eval("document.getElementById('dg-evidence-open').click(); true")
            wait_until(lambda: len(observations()) > count,
                       what="passive audited observation")
            page.wait_for("document.getElementById('dg-evidence-panel').textContent.includes('No sealed evidence')")
            page.eval("document.getElementById('dg-evidence-open').click(); true")
        rows = [r for r in all_receipts(endpoint[0], endpoint[1]) if r.get("passive_status")]
        assert len(rows) >= 3 and all(r["evidence"]["action"] == "status" and r["outcome"] == "HOLD" for r in rows)
        assert page.eval("document.querySelectorAll('#log .dg-receipt').length") == 0
        # An explicit status is not a passive read and remains a real visible receipt.
        explicit = drawer_api(endpoint, endpoint[1], "status")["receipt"]
        assert not explicit.get("passive_status")
        page.wait_for("Boolean(document.querySelector('#log [data-dg-run=" + json.dumps(explicit["run"]) + "]'))")
        page.navigate(endpoint[0].base + "/?token=" + endpoint[0].hub.token + "#" + endpoint[1])
        page.wait_for("typeof view !== 'undefined' && Boolean(view.overview && view.session && view.state && !sessionReady)")
        page.wait_for("Boolean(document.querySelector('#log [data-dg-run=" + json.dumps(explicit["run"]) + "]'))")
        assert page.eval("document.querySelectorAll('#log .dg-receipt').length") == 1
    finally:
        page.close()


def test_focus_refresh_detects_external_change_and_keeps_historical_decision(endpoint, chrome_binary, tmp_path):
    root = project(endpoint, tmp_path)
    review = actual_review(endpoint)
    seal = drawer_api(endpoint, endpoint[1], "seal", {"review": review["run"], "files": ["src/billing.py"]})["receipt"]
    decision = drawer_api(endpoint, endpoint[1], "approve", {"seal": seal["run"], "decision": "approved"})["receipt"]
    assert decision["outcome"] == "FINISHED"
    page = open_page(endpoint, chrome_binary, endpoint[1])
    try:
        click_view(page, seal["run"])
        page.wait_for("document.querySelector('.dg-ev-banner.current')?.textContent.includes('Last checked (UTC)')")
        (root / "src" / "billing.py").write_text("def total():\n    return 18\n", encoding="utf8")
        page.eval("window.dispatchEvent(new Event('focus')); true")
        page.wait_for("Boolean(document.querySelector('.dg-ev-banner.stale'))")
        assert "Historical decision (not current evidence)." in page.eval("document.getElementById('dg-evidence-panel').textContent")
        assert page.eval("[...document.querySelectorAll('#dg-evidence-panel button')].find(b=>b.textContent.startsWith('Record approval')).disabled")
        approvals = [r for r in all_receipts(endpoint[0],endpoint[1]) if r.get("evidence",{}).get("action") == "approve" and r["outcome"]=="FINISHED"]
        assert len(approvals) == 1 and approvals[0]["run"] == decision["run"]
    finally:
        page.close()



def test_manual_and_review_bound_decisions_have_distinct_primary_labels(endpoint, chrome_binary, tmp_path):
    project(endpoint, tmp_path)
    manual = drawer_api(endpoint, endpoint[1], "seal", {"requirement": "Local capture"})["receipt"]
    assert drawer_api(endpoint, endpoint[1], "approve", {"seal": manual["run"], "decision": "approved"})["receipt"]["outcome"] == "FINISHED"
    review = actual_review(endpoint)
    bound = drawer_api(endpoint, endpoint[1], "seal", {"review": review["run"]})["receipt"]
    assert drawer_api(endpoint, endpoint[1], "approve", {"seal": bound["run"], "decision": "approved"})["receipt"]["outcome"] == "FINISHED"
    page = open_page(endpoint, chrome_binary, endpoint[1])
    try:
        click_view(page, manual["run"])
        page.wait_for("document.querySelector('.dg-ev-decision-dock')?.textContent.includes('Manual approval recorded')")
        assert "no linked review" in page.eval("document.querySelector('.dg-ev-decision-dock').textContent")
        click_view(page, bound["run"])
        page.wait_for("document.querySelector('.dg-ev-decision-dock')?.textContent.includes('Approval recorded against review')")
        assert "Manual approval recorded" not in page.eval("document.querySelector('.dg-ev-decision-dock').textContent")
        assert page.eval("document.querySelector('.dg-ev-decision-dock .dg-ev-footer')?.parentElement === document.querySelector('.dg-ev-decision-dock')")
    finally:
        page.close()


def test_real_local_verify_receipts_distinguish_mismatch_reuse_and_missing_candidate(endpoint, chrome_binary):
    from test_delivery_guard_local import Composer, message, change
    ui = Composer(endpoint, chrome_binary)
    try:
        work = ui.send(message("work", "a", change("correct")))
        fingerprint = work["local_operation"]["candidate"]
        good = ui.send(message("verify", "a", {"candidate": fingerprint}))
        wrong = fingerprint[:-1] + ("0" if fingerprint[-1] != "0" else "1")
        missing = ui.send(message("verify", "a", {"candidate": wrong}))
        reused = ui.send(message("verify", "a", {"candidate": fingerprint}))
        assert good["local_operation"]["passed"] is True and missing["outcome"]=="HOLD"
        assert reused["candidate_result"]["check_run"] == good["run"] and reused["tools_started"]==0
        for r, label in [(good,"Text verified"),(missing,"Verification stopped"),(reused,"Previous check reused")]:
            sel = "#log [data-dg-run=" + json.dumps(r["run"]) + "]"
            ui.page.wait_for("Boolean(document.querySelector(" + json.dumps(sel) + "))")
            read=ui.page.eval("(() => {const c=document.querySelector("+json.dumps(sel)+");return {title:c.querySelector('.dg-plain-title').textContent, text:c.textContent, open:c.querySelector('details').open};})()")
            assert read["title"] == label
            assert "Text check only" in read["text"] and "No model call" in read["text"]
            assert "Token total" not in read["text"] and "Acceptance: HOLD" in read["text"]
            assert not read["open"]
        assert not ui.provider.requests
    finally:
        ui.close()



import pytest

@pytest.mark.parametrize("scenario", ["ordinary", "bound_partial", "stale_bound"])
def test_commit_advisory_is_informational_and_preserves_ordinary_git(endpoint, chrome_binary, tmp_path, scenario):
    from freehand import session
    from test_delivery_guard_evidence import git, REVIEW
    # A fresh project with exactly one associated session; do not reassign the original endpoint controller.
    root = tmp_path / "git-advisory-project"
    (root / "src").mkdir(parents=True)
    git(root,"init","-q")
    for key, value in [("user.name","Win3 fixture"),("user.email","win3@example.invalid"),("commit.gpgsign","false")]:
        git(root,"config",key,value)
    (root/"src"/"billing.py").write_text("def total():\n    return 16\n",encoding="utf8")
    git(root,"add",".")
    git(root,"commit","-qm","init")
    (root/"src"/"billing.py").write_text("def total():\n    return 17\n",encoding="utf8")
    (root/"src"/"shipping.py").write_text("fee=6.25\n",encoding="utf8")
    git(root,"add","src/billing.py","src/shipping.py")
    session.set_trust(root, True)
    client=endpoint[0]
    status, created=client.request("/api/sessions", {"cwd":str(root)})
    assert status==200
    sid=created["id"]
    def send(text, **kw):
        return client.request(f"/api/sessions/{sid}/message", {"text":text,"dg_composer":text,**kw},
                      headers={"Origin":client.base,"Sec-Fetch-Site":"same-origin"})
    ep=(client,sid,send,*endpoint[3:])
    if scenario!="ordinary":
        review=actual_review(ep, REVIEW.split("\n",1)[0]+"\nReview only src/billing.py. The tax must stay at 17%.")
        seal=drawer_api(ep,sid,"seal",{"review":review["run"],"files":["src/billing.py"]})["receipt"]
        approval=drawer_api(ep,sid,"approve",{"seal":seal["run"],"decision":"approved"})["receipt"]
        assert approval["outcome"]=="FINISHED"
        if scenario=="stale_bound":
            (root/"src"/"billing.py").write_text("def total():\n    return 18\n",encoding="utf8")
            git(root,"add","src/billing.py")
            status=drawer_api(ep,sid,"status",{"seal":seal["run"]})["receipt"]
            assert status["evidence"]["stale"]["stale"] is True
    client.hub.workbench.idle_folder(root)  # verify existing guard before any advisory or commit.
    from test_web_e2e import CDPPage
    page=CDPPage(chrome_binary)
    try:
        page.navigate(client.base + "/?token=" + client.hub.token + "#" + sid)
        page.wait_for("typeof view !== 'undefined' && Boolean(view.overview && view.session && view.state && !sessionReady)",timeout=30)
        page.eval("window.freehandPanels.openPanel('git'); true")
        page.wait_for("Boolean(document.querySelector('.git-commit'))")
        client.hub.workbench.idle_folder(root)
        page.eval("""(() => {const i=document.querySelector('.git-commit input,.git-commit textarea');
          i.value='Win3 fixture commit';i.dispatchEvent(new Event('input'));return true;})()""")
        page.eval("[...document.querySelectorAll('.git-commit button')].find(b=>b.textContent==='Commit staged').click(); true")
        page.wait_for("document.querySelector('#dialog')?.open")
        advisory=page.eval("document.querySelector('#dialog .dg-commit-advisory')?.textContent || ''")
        if scenario=="ordinary":
            assert not advisory
        else:
            assert "Could not verify which changes in this commit were submitted for review." in advisory
            if scenario=="stale_bound": assert "Last recorded evidence was stale." in advisory
            assert "does not authorize or block delivery" in advisory
            assert "Current state was not rechecked for this commit." in advisory
        assert page.eval("[...document.querySelectorAll('#dialog button')].find(b=>b.textContent==='Commit'&&!b.disabled)!==undefined")
        page.eval("[...document.querySelectorAll('#dialog button')].find(b=>b.textContent==='Commit').click(); true")
        try:
            wait_until(lambda: git(root,"log","-1","--format=%s").strip()=="Win3 fixture commit",what="local fixture commit")
        except AssertionError:
            raise AssertionError(page.eval("({session:view.session, drawer:view.drawer, notice:document.getElementById('notice')?.textContent, dialog:dialog.open, message:document.querySelector('.git-commit input,.git-commit textarea')?.value})"))
        assert "fee=6.25" in git(root,"show","HEAD:src/shipping.py")
        assert "return "+("18" if scenario=="stale_bound" else "17") in git(root,"show","HEAD:src/billing.py")
        if scenario=="ordinary":
            assert not (client.hub.controller(sid).dir/"log"/"journal.jsonl").exists() or not all_receipts(client,sid)
        else:
            assert len([r for r in all_receipts(client,sid) if r.get("evidence",{}).get("action")=="approve" and r["outcome"]=="FINISHED"])==1
    finally:
        page.close()



def test_guided_examples_are_modal_local_and_preserve_draft(endpoint, chrome_binary, tmp_path):
    root=project(endpoint,tmp_path)
    from test_delivery_guard_evidence import git
    initial=git(root,"status","--porcelain")
    page=open_page(endpoint,chrome_binary,endpoint[1])
    try:
        page.eval("setInput('keep this draft'); grow(); true")
        page.eval("document.getElementById('dg-composer-toggle').click();true")
        page.wait_for("dialog.open && !!dialog.querySelector('.dg-shortcuts')")
        assert page.eval("dialog.querySelector('[aria-pressed=true]').dataset.mode") == "probe"
        page.eval("[...dialog.querySelectorAll('.dg-shortcuts button')].find(b=>b.textContent==='Try Delivery Guard').click();true")
        page.wait_for("dialog.open && dialog.classList.contains('dg-demo')")
        def press(label):
            page.wait_for("(() => {const b=[...dialog.querySelectorAll('button')].find(x=>(x.querySelector('.dg-card-title')?.textContent||x.textContent).trim()==="+json.dumps(label)+");if(!b)return false;b.click();return true})()")
        assert "Simulation only" in page.eval("dialog.textContent")
        assert page.eval("dialog.querySelectorAll('.dg-example-card').length") == 3
        assert page.eval("[...dialog.querySelectorAll('.dg-example-card')].every(b=>document.getElementById(b.getAttribute('aria-labelledby'))&&document.getElementById(b.getAttribute('aria-describedby')))")
        assert page.eval("Number.parseFloat(getComputedStyle(dialog).paddingInlineStart)") >= 24
        press("Did the code change after review?")
        assert "Approval unavailable" in page.eval("dialog.textContent")
        press("Simulate review")
        assert "fails the stated requirement" in page.eval("dialog.textContent")
        press("Simulate sealing")
        assert "Awaiting your decision" in page.eval("dialog.textContent")
        press("Reject in demo")
        assert "Simulated decision. Nothing was saved." in page.eval("dialog.textContent")
        press("Back to examples")
        press("Did the test change too?")
        assert "PASS" in page.eval("dialog.textContent")
        assert "leading zeros" in page.eval("dialog.textContent")
        press("Acknowledge in demo")
        assert "Acknowledged (not resolved)" in page.eval("dialog.textContent")
        press("Back to examples")
        press("What text is submitted to the model?")
        assert "Scripted reply" in page.eval("dialog.textContent")
        press("Open Review")
        page.wait_for("dialog.open && dialog.classList.contains('dg-composer')")
        assert page.eval("dialog.querySelector('[aria-pressed=true]').dataset.mode") == "review"
        assert "Maya=0042" in page.eval("dialog.querySelector('pre').textContent")
        assert page.eval("dialog.querySelector('.dg-actions button:last-child').disabled")
        page.eval("dialog.close();true")
        assert page.eval("input.value")=="keep this draft"
        assert not endpoint[3].requests
        assert git(root,"status","--porcelain")==initial
        assert not (endpoint[0].hub.controller(endpoint[1]).dir/"log"/"journal.jsonl").exists() or not all_receipts(endpoint[0],endpoint[1])
    finally:
        page.close()



def test_stage_only_difference_does_not_claim_code_changed(endpoint, chrome_binary, tmp_path):
    from test_delivery_guard_evidence import git
    import hashlib
    root = project(endpoint,tmp_path)
    f=root/"src"/"billing.py"
    f.write_text("def total():\n    return 17\n",encoding="utf8")
    review=actual_review(endpoint)
    seal=drawer_api(endpoint,endpoint[1],"seal",{"review":review["run"],"files":["src/billing.py"]})["receipt"]
    decision=drawer_api(endpoint,endpoint[1],"approve",{"seal":seal["run"],"decision":"approved"})["receipt"]
    assert decision["outcome"]=="FINISHED"
    before=hashlib.sha256(f.read_bytes()).hexdigest()
    git(root,"add","src/billing.py")
    assert hashlib.sha256(f.read_bytes()).hexdigest()==before
    page=open_page(endpoint,chrome_binary,endpoint[1])
    try:
        click_view(page,seal["run"])
        page.wait_for("Boolean(document.querySelector('.dg-ev-banner.stale'))")
        assert "Git state changed; observed project file contents match. Staging can invalidate a seal." in page.eval("document.querySelector('.dg-ev-banner').textContent")
        assert page.eval("[...document.querySelectorAll('#dg-evidence-panel button')].find(b=>b.textContent.startsWith('Record approval')).disabled")
        assert "Historical approval" in page.eval("document.querySelector('.dg-ev-grid').textContent")
    finally:
        page.close()

def test_win3_all_locales_guided(endpoint, chrome_binary, tmp_path):
    page = open_page(endpoint, chrome_binary, endpoint[1])
    try:
        page.set_viewport(850, 650)
        locales = ["en","he","fr","de","it","ja","ru","es","zh","ko","pt","pl","nl","zh-TW","id","tr","uk","vi", "ar", "hi"]
        for index, locale in enumerate(locales):
            page.eval("dialog.close();true")
            page.eval("freehandLanguage(" + json.dumps(locale) + ").then(()=>true)")
            page.eval("applyTheme(" + json.dumps(["dark","light","cab-parchment","omarchy"][index%4]) + ");true")
            page.eval("openDeliveryGuardExamples();true")
            page.wait_for("dialog.open && dialog.classList.contains('dg-demo')")
            title = page.eval("freehandI18n.translate('Try Delivery Guard')")
            assert (title == "Try Delivery Guard") == (locale == "en"), (locale, title)
            page.wait_for("document.getElementById('dg-demo-title').textContent === " + json.dumps(title))
            assert page.eval("document.documentElement.dir") == ("rtl" if locale in ("he","ar") else "ltr")
            keys = ["Did the code change after review?", "Did the test change too?", "What text is submitted to the model?"]
            details = ["Compare the reviewed code with the state captured at sealing.", "See how a weakened test can still pass.", "Inspect the exact sample review input."]
            page.wait_for("[...dialog.querySelectorAll('.dg-card-title')].map(e=>e.textContent).join('|') === "+json.dumps("|".join(page.eval("freehandI18n.translate("+json.dumps(k)+")") for k in keys)))
            page.wait_for("[...dialog.querySelectorAll('.dg-card-detail')].map(e=>e.textContent).join('|') === "+json.dumps("|".join(page.eval("freehandI18n.translate("+json.dumps(k)+")") for k in details)))
            if locale != "en":
                assert all(page.eval("freehandI18n.translate("+json.dumps(k)+")") != k for k in details+keys)
            for width,height in ((850,650),(420,480)):
                page.set_viewport(width,height)
                assert page.eval("dialog.scrollWidth <= dialog.clientWidth + 1")
                assert page.eval("[...dialog.querySelectorAll('.dg-example-card')].every(b=>b.getBoundingClientRect().width <= dialog.clientWidth && b.scrollWidth <= b.clientWidth+1)")
                assert page.eval("dialog.getBoundingClientRect().right <= innerWidth && dialog.getBoundingClientRect().left >= 0")
                page.eval("dialog.querySelector('.dg-demo-actions button').scrollIntoView({block:'nearest'});true")
                assert page.eval("dialog.querySelector('.dg-demo-actions button').getBoundingClientRect().bottom <= dialog.getBoundingClientRect().bottom")
            page.set_viewport(850,650)
            page.eval("dialog.querySelectorAll('.dg-demo-content > button')[1].click();true")
            note = page.eval("freehandI18n.translate('Ticket IDs must remain exact and distinct.')")
            page.wait_for("dialog.querySelector('.dg-demo-content > p').textContent === " + json.dumps(note))
            assert page.eval("dialog.querySelector('pre').textContent") == '- assert ticket_id == "0042"\n+ assert ticket_id == "42"'
            assert page.eval("dialog.querySelector('pre').dir") == "ltr"
            assert page.eval("dialog.getBoundingClientRect().right <= innerWidth && dialog.getBoundingClientRect().left >= 0")
        page.eval("dialog.close();true")
        assert not endpoint[3].requests
    finally:
        page.close()
