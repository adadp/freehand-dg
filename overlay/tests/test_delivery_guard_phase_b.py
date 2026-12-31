# SPDX-FileCopyrightText: 2026 ADADP AI LTD
# SPDX-License-Identifier: MIT
"""Isolated local decision and advisory acknowledgment contracts."""
import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from freehand import delivery_guard_evidence as ev
from test_delivery_guard_evidence import (
    endpoint, project, run, receipts, drawer_api, preview_markdown, save_export, open_page,
    all_receipts, terminal,
)
from test_delivery_guard_phase_a import actual_review
from repl_driver import wait_until


def finding_fixture(ep, tmp_path, *, n=2):
    root = project(ep, tmp_path)
    test = root / "tests" / "test_billing.py"
    test.write_text("".join(f"def test_{i}():\n    assert {i} == {i}\n\n" for i in range(n)), encoding="utf-8")
    seal = run(ep, "seal", {"requirement": "Preserve test intent.", "files": ["tests/test_billing.py"]})
    check = run(ep, "checkwash", {"seal": seal["run"]})
    assert check["evidence"]["checkwash"]["result"] == "FINDINGS"
    data = run(ep, "status", {"seal": seal["run"]})["evidence"]
    assert data["checkwash"]["acknowledgeable"]
    return root, seal, check, data["checkwash"]


def ack_body(seal, cw, index=0):
    return {"seal": seal["run"], "check": cw["run"], "finding": cw["findings"][index]["id"],
            "note": "Accepted as a finding, not fixed."}


def journal(ep, mutate):
    path = ep[0].hub.controller(ep[1]).dir / "log" / "journal.jsonl"
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    mutate(rows)
    path.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in rows), encoding="utf-8")


def selected(rows, run_id):
    return next(x for x in rows if x.get("receipt", {}).get("run") == run_id)


def rec_valid(value, schema):
    assert ev._record_valid(value, schema)
    assert value["identity_authenticated"] is False


def test_direct_decision_identity_and_exact_readback(endpoint, tmp_path):
    root = project(endpoint, tmp_path)
    seal = run(endpoint, "seal", {"requirement": "r"})
    decision = run(endpoint, "approve", {"seal": seal["run"], "decision": "approved"})
    a = decision["evidence"]["human_approval"]
    rec_valid(a, ev.DECISION_SCHEMA)
    assert a["by"] == "operator" and a["origin"] == "direct_composer"
    assert a["run"] == decision["run"] and a["reference"]["seal"] == seal["run"]
    assert a["reference"]["fingerprints"] == seal["evidence"]["fingerprints"]
    assert a["reference"]["review_receipt"] is None and a["reference"]["kind"] == "state_capture"
    assert a["stale_at_decision"] is False and a["incomplete_at_decision"] is False
    assert a["advisory"] is None and a["acknowledgments"] == []
    assert a == run(endpoint, "status", {})["evidence"]["human_approval"]
    assert "identity not independently authenticated" in preview_markdown(endpoint)
    assert a["record_sha256"] in preview_markdown(endpoint)
    (root / "src" / "billing.py").write_text("changed", encoding="utf-8")
    status = run(endpoint, "status", {})["evidence"]
    assert status["human_approval"] == a and status["stale"]["stale"]
    assert "recorded before the evidence became stale" in preview_markdown(endpoint)
    reject = drawer_api(endpoint, endpoint[1], "approve", {"decision": "rejected"})["receipt"]
    assert reject["outcome"] == "FINISHED"
    b = reject["evidence"]["human_approval"]
    rec_valid(b, ev.DECISION_SCHEMA)
    assert b["origin"] == "same_origin_drawer" and b["stale_at_decision"] is True


@pytest.mark.parametrize("mutator", ["missing_actor", "unknown_actor", "missing_stale", "wrong_seal", "wrong_run",
                                     "invalid_ack_list", "dup_run"])
def test_legacy_or_inconsistent_attribution_never_promoted(endpoint, tmp_path, mutator):
    project(endpoint, tmp_path)
    seal = run(endpoint, "seal", {"requirement": "r"})
    d = run(endpoint, "approve", {"decision": "approved"})
    def change(rows):
        row = selected(rows, d["run"])
        a = row["receipt"]["evidence"]["human_approval"]
        if mutator == "missing_actor":
            a.pop("by")
        elif mutator == "unknown_actor":
            a["by"] = "unverified-fixture"
        elif mutator == "missing_stale":
            a.pop("stale_at_decision")
        elif mutator == "wrong_seal":
            a["reference"]["seal"] = "f" * 32
        elif mutator == "wrong_run":
            a["run"] = "f" * 32
        elif mutator == "invalid_ack_list":
            a["acknowledgments"] = [{}]
        elif mutator == "dup_run":
            rows.append(row.copy())
        # A record digest alone is not sufficient proof of valid linkage.
        if mutator not in ("missing_actor", "unknown_actor", "missing_stale", "dup_run"):
            row["receipt"]["evidence"]["human_approval"] = ev._record({k:v for k,v in a.items() if k != "record_sha256"})
    journal(endpoint, change)
    before = next(r for r in receipts(endpoint[0], endpoint[1]) if r["run"] == d["run"])
    got = run(endpoint, "status", {"seal": seal["run"]})["evidence"]["human_approval"]
    assert got["state"] == "approved" and got["attribution"] == "legacy_or_unverified" and got["by"] is None
    assert got["identity_authenticated"] is False
    if mutator == "missing_stale":
        assert got["stale_at_decision"] is None
    report = preview_markdown(endpoint)
    assert "attribution unavailable or unverified" in report and "locally recorded operator decision" not in report
    assert next(r for r in receipts(endpoint[0], endpoint[1]) if r["run"] == d["run"]) == before


def test_client_cannot_assert_identity_or_origin(endpoint, tmp_path):
    project(endpoint, tmp_path)
    seal = run(endpoint, "seal", {"requirement": "r"})
    for field in ("by", "origin", "identity_authenticated", "reference", "recorded_at"):
        assert run(endpoint, "approve", {"seal": seal["run"], "decision": "approved", field: "forged"})["outcome"] == "HOLD"
    client, sid = endpoint[:2]
    status, _ = client.request("/api/delivery-evidence", {"session": sid, "action": "approve",
                              "body": {"decision": "approved"}}, headers={"Origin": "https://elsewhere.invalid", "Sec-Fetch-Site": "cross-site"})
    assert status == 403  # outer cross-origin request rejection, before routing
    assert run(endpoint, "status", {})["evidence"]["human_approval"]["state"] == "pending"


def test_bound_review_decision_reference(endpoint, tmp_path):
    # Use existing actual synthetic-provider path and no user-created evidence substitute.
    root = project(endpoint, tmp_path)
    c, sid = endpoint[:2]
    from freehand import session
    session.set_trust(root, True)
    review = actual_review(endpoint)
    seal = drawer_api(endpoint, sid, "seal", {"review": review["run"]})["receipt"]
    assert seal["evidence"]["review_binding"]["status"] == "matches_review"
    got = drawer_api(endpoint, sid, "approve", {"seal": seal["run"], "decision": "approved"})["receipt"]
    assert got["outcome"] == "FINISHED"
    a = got["evidence"]["human_approval"]
    rec_valid(a, ev.DECISION_SCHEMA)
    assert a["reference"]["review_receipt"] == review["run"]
    assert a["reference"]["review_input_sha256"] == review["review"]["input_sha256"]
    assert a["reference"]["fingerprints"]["review_binding"] == seal["evidence"]["fingerprints"]["review_binding"]
    assert drawer_api(endpoint, sid, "status", {"seal": seal["run"]})["receipt"]["evidence"]["human_approval"] == a


def test_specific_acknowledgment_is_not_resolution_or_approval(endpoint, tmp_path):
    _, seal, check, cw = finding_fixture(endpoint, tmp_path)
    assert cw["finding_count"] >= 2 and cw["recorded_finding_count"] == len(cw["findings"])
    body = ack_body(seal, cw)
    before = check["evidence"]["checkwash"]
    r = run(endpoint, "acknowledge", body)
    assert r["outcome"] == "FINISHED" and r["acceptance"] == "HOLD"
    ack = r["evidence"]["acknowledgment"]
    rec_valid(ack, ev.ACK_SCHEMA)
    assert ack["origin"] == "direct_composer" and ack["run"] == r["run"]
    assert ack["check"]["input_sha256"] == before["input_sha256"]
    assert ack["check"]["result_sha256"] == ev._digest(before) and ack["finding"] == body["finding"]
    data = run(endpoint, "status", {})["evidence"]
    assert data["human_approval"]["state"] == "pending"
    assert data["checkwash"]["result"] == "FINDINGS" and data["checkwash"]["finding_count"] == before["finding_count"]
    assert [f["id"] for f in data["checkwash"]["findings"] if f["acknowledged"]] == [body["finding"]]
    assert data["acknowledgments"][0]["current"] is True
    assert run(endpoint, "acknowledge", body)["outcome"] == "HOLD"
    assert next(x for x in receipts(endpoint[0], endpoint[1]) if x["run"] == check["run"])["evidence"]["checkwash"] == before
    approved = run(endpoint, "approve", {"decision": "approved"})
    assert approved["outcome"] == "FINISHED"
    a = approved["evidence"]["human_approval"]
    assert a["advisory"]["run"] == check["run"] and a["acknowledgments"] == [ack["run"]]
    assert run(endpoint, "status", {})["evidence"]["human_approval"] == a
    text = preview_markdown(endpoint)
    assert "Finding acknowledgment (not resolution)" in text and ack["run"] in text and body["finding"] in text
    saved = save_export(endpoint)
    assert saved["outcome"] == "FINISHED"


def test_rerun_reseals_and_unknown_ids_do_not_inherit_acknowledgments(endpoint, tmp_path):
    _, seal, _, cw = finding_fixture(endpoint, tmp_path)
    body = ack_body(seal, cw)
    assert run(endpoint, "acknowledge", body)["outcome"] == "FINISHED"
    assert run(endpoint, "acknowledge", {**body, "finding": "0" * 64})["outcome"] == "HOLD"
    assert run(endpoint, "acknowledge", {**body, "check": "0" * 32})["outcome"] == "HOLD"
    assert run(endpoint, "acknowledge", {**body, "by": "operator"})["outcome"] == "HOLD"
    new = run(endpoint, "checkwash", {})
    data = run(endpoint, "status", {})["evidence"]
    assert data["checkwash"]["run"] == new["run"] and data["checkwash"]["acknowledged_count"] == 0
    assert data["acknowledgments"][0]["current"] is False
    assert run(endpoint, "acknowledge", body)["outcome"] == "HOLD"
    second = run(endpoint, "seal", {"requirement": "r", "files": ["tests/test_billing.py"]})
    assert run(endpoint, "acknowledge", {**body, "seal": second["run"]})["outcome"] == "HOLD"
    assert run(endpoint, "status", {"seal": second["run"]})["evidence"]["human_approval"]["state"] == "pending"
    # Findings may exist without acknowledgment; this is intentionally an advisory policy.
    run(endpoint, "checkwash", {"seal": second["run"]})
    assert run(endpoint, "approve", {"seal": second["run"], "decision": "approved"})["outcome"] == "FINISHED"


def test_stale_check_and_restored_workspace_do_not_requalify_stale_check(endpoint, tmp_path):
    root, seal, _, cw = finding_fixture(endpoint, tmp_path)
    f = root / "src" / "billing.py"
    original = f.read_bytes()
    f.write_bytes(b"changed")
    assert run(endpoint, "acknowledge", ack_body(seal, cw))["outcome"] == "HOLD"
    during = run(endpoint, "checkwash", {})
    assert during["evidence"]["check_record"]["stale_at_check"] is True
    f.write_bytes(original)
    data = run(endpoint, "status", {})["evidence"]
    assert not data["stale"]["stale"] and data["checkwash"]["stale"]
    assert not data["checkwash"]["acknowledgeable"]
    assert run(endpoint, "acknowledge", ack_body(seal, data["checkwash"]))["outcome"] == "HOLD"


def test_incomplete_latest_check_refuses_acknowledgment_and_approval(endpoint, tmp_path):
    root, seal, _, cw = finding_fixture(endpoint, tmp_path)
    # Seal a state with an invalid UTF-8 test, then run the check. No stale-seal shortcut.
    (root / "tests" / "test_bad.py").write_bytes(b"assert '\xff'\n")
    bad_seal = run(endpoint, "seal", {"requirement": "r"})
    check = run(endpoint, "checkwash", {"seal": bad_seal["run"]})
    assert check["evidence"]["checkwash"]["result"] == "INCOMPLETE"
    data = run(endpoint, "status", {"seal": bad_seal["run"]})["evidence"]
    assert data["incomplete"]["incomplete"] and not data["checkwash"]["acknowledgeable"]
    body = {"seal": bad_seal["run"], "check": check["run"], "finding": cw["findings"][0]["id"]}
    assert run(endpoint, "acknowledge", body)["outcome"] == "HOLD"
    assert run(endpoint, "approve", {"seal": bad_seal["run"], "decision": "approved"})["outcome"] == "HOLD"


def test_concurrent_drawer_and_direct_acknowledgment_one_record(endpoint, tmp_path):
    _, seal, _, cw = finding_fixture(endpoint, tmp_path)
    body = ack_body(seal, cw)
    client, sid, send = endpoint[:3]
    with ThreadPoolExecutor(2) as pool:
        tasks = [pool.submit(send, "/adadp-delivery-guard DG/1 evidence=acknowledge\n" + json.dumps(body)),
                 pool.submit(client.request, "/api/delivery-evidence", {"session": sid, "action": "acknowledge", "body": body},
                             {"Origin": client.base, "Sec-Fetch-Site": "same-origin"})]
        outcomes = [f.result() for f in tasks]
    assert all(status in (200, 409) for status, _ in outcomes)
    accepted = [r for r in receipts(client, sid) if r["evidence"]["action"] == "acknowledge" and r["outcome"] == "FINISHED"]
    assert len(accepted) == 1
    assert run(endpoint, "status", {})["evidence"]["checkwash"]["acknowledged_count"] == 1


def test_different_session_cannot_acknowledge_or_approve_seal(endpoint, tmp_path):
    _, seal, _, cw = finding_fixture(endpoint, tmp_path)
    client = endpoint[0]
    status, made = client.request("/api/sessions", {})
    assert status == 200
    foreign = made["id"]
    assert drawer_api(endpoint, foreign, "acknowledge", ack_body(seal, cw))["receipt"]["outcome"] == "HOLD"
    assert drawer_api(endpoint, foreign, "approve", {"seal": seal["run"], "decision": "approved"})["receipt"]["outcome"] == "HOLD"
    assert run(endpoint, "status", {})["evidence"]["checkwash"]["acknowledged_count"] == 0


def test_changed_export_preview_refused(endpoint, tmp_path):
    _, seal, _, cw = finding_fixture(endpoint, tmp_path)
    digest = run(endpoint, "export", {"preview": True})["evidence"]["export"]["sha256"]
    assert run(endpoint, "acknowledge", ack_body(seal, cw))["outcome"] == "FINISHED"
    assert run(endpoint, "export", {"expected_digest": digest})["outcome"] == "HOLD"


def test_actor_and_acknowledgment_after_controller_reopen(endpoint, tmp_path):
    root, seal, _, cw = finding_fixture(endpoint, tmp_path)
    a = run(endpoint, "acknowledge", ack_body(seal, cw))["evidence"]["acknowledgment"]
    d = run(endpoint, "approve", {"decision": "approved"})["evidence"]["human_approval"]
    client, sid = endpoint[:2]
    controller = client.hub.controller(sid)
    controller.closed = True
    with client.hub.lock:
        assert client.hub.controllers.pop(sid) is controller
    assert client.request(f"/api/sessions/{sid}")[0] == 200
    reopened = client.hub.controller(sid)
    assert reopened is not controller
    # Existing fixture sets cwd directly; the reopened fixture selects the same disposable workspace.
    reopened.cwd = root
    after = run(endpoint, "status", {"seal": seal["run"]})["evidence"]
    assert after["human_approval"] == d
    assert after["acknowledgments"][0]["record_sha256"] == a["record_sha256"]
    assert after["acknowledgments"][0]["current"]


def test_forged_or_duplicate_ack_does_not_mark_finding(endpoint, tmp_path):
    _, seal, _, cw = finding_fixture(endpoint, tmp_path)
    r = run(endpoint, "acknowledge", ack_body(seal, cw))
    def change(rows):
        row = selected(rows, r["run"])
        a = row["receipt"]["evidence"]["acknowledgment"]
        a["finding"] = "0" * 64
        row["receipt"]["evidence"]["acknowledgment"] = ev._record({k:v for k,v in a.items() if k != "record_sha256"})
    journal(endpoint, change)
    after = run(endpoint, "status", {})["evidence"]
    assert after["checkwash"]["acknowledged_count"] == 0 and not after["acknowledgments"]


def test_browser_acknowledgment_and_local_attribution(endpoint, chrome_binary, tmp_path):
    _, seal, _, cw = finding_fixture(endpoint, tmp_path)
    page = open_page(endpoint, chrome_binary, endpoint[1])
    try:
        page.eval("document.getElementById('dg-evidence-open').click(); true")
        page.wait_for("[...document.querySelectorAll('#dg-evidence-panel button')].some(b => b.textContent === 'Acknowledge finding')")
        page.eval("[...document.querySelectorAll('#dg-evidence-panel button')].find(b=>b.textContent==='Acknowledge finding').click(); true")
        page.wait_for("Boolean(document.querySelector('.dg-ev-dialog[open] #dg-ev-f-finding[readonly]'))")
        assert page.eval("document.querySelector('#dg-ev-f-finding').value") == cw["findings"][0]["id"]
        page.eval("document.querySelector('.dg-ev-dialog button[value=confirm]').click(); true")
        page.wait_for("document.getElementById('dg-evidence-panel').textContent.includes('Acknowledged (not resolved)')")
        wait_until(lambda: any(r["evidence"]["action"] == "acknowledge" and r["outcome"] == "FINISHED"
                              for r in receipts(endpoint[0], endpoint[1])), what="acknowledgment persisted")
        a = next(r["evidence"]["acknowledgment"] for r in receipts(endpoint[0], endpoint[1])
                 if r["evidence"]["action"] == "acknowledge" and r["outcome"] == "FINISHED")
        assert a["origin"] == "same_origin_drawer"
        assert drawer_api(endpoint, endpoint[1], "approve", {"decision": "approved"})["receipt"]["outcome"] == "FINISHED"
        page.eval("[...document.querySelectorAll('#dg-evidence-panel button')].find(b=>b.textContent.includes('Check current state')).click(); true")
        page.wait_for("document.getElementById('dg-evidence-panel').textContent.includes('identity not independently authenticated')")
        assert "Acknowledged (not resolved)" in page.eval("document.getElementById('dg-evidence-panel').textContent")
    finally:
        page.close()

def test_original_legacy_record_remains_unverified_and_explicit_new_decision_allowed(endpoint, tmp_path):
    project(endpoint, tmp_path)
    seal = run(endpoint, "seal", {"requirement": "r"})
    old = run(endpoint, "approve", {"decision": "approved", "note": "legacy"})
    def change(rows):
        selected(rows, old["run"])["receipt"]["evidence"]["human_approval"] = {
            "state": "approved", "by": "operator", "note": "legacy", "stale_at_decision": False}
    journal(endpoint, change)
    a = run(endpoint, "status", {})["evidence"]["human_approval"]
    assert a["state"] == "approved" and a["by"] is None
    assert a["stale_at_decision"] is None and a["incomplete_at_decision"] is None
    assert a["attribution"] == "legacy_or_unverified"
    fresh = run(endpoint, "approve", {"decision": "approved", "note": "legacy"})
    assert fresh["outcome"] == "FINISHED" and fresh["run"] != old["run"]
    assert run(endpoint, "status", {})["evidence"]["human_approval"]["run"] == fresh["run"]


@pytest.mark.parametrize("mutation", ["duplicate_check", "duplicate_ack", "damaged_check_digest"])
def test_ambiguous_receipt_identity_does_not_qualify_ack(endpoint, tmp_path, mutation):
    _, seal, check, cw = finding_fixture(endpoint, tmp_path)
    ack = run(endpoint, "acknowledge", ack_body(seal, cw))
    def change(rows):
        if mutation == "duplicate_check":
            rows.append(selected(rows, check["run"]).copy())
        elif mutation == "duplicate_ack":
            rows.append(selected(rows, ack["run"]).copy())
        else:
            selected(rows, check["run"])["receipt"]["evidence"]["checkwash"]["input_sha256"] = "f" * 64
    journal(endpoint, change)
    # The latest recorded check cannot be trusted if its identity or digest is ambiguous.
    result = run(endpoint, "status", {})["evidence"]
    assert result["checkwash"]["acknowledged_count"] == 0 and not result["acknowledgments"]
    if mutation != "duplicate_ack":
        assert not result["checkwash"]["acknowledgeable"]
        assert run(endpoint, "acknowledge", ack_body(seal, cw))["outcome"] == "HOLD"


def test_retained_finding_limit_is_explicit(endpoint, tmp_path):
    _, seal, _, cw = finding_fixture(endpoint, tmp_path, n=205)
    assert cw["finding_count"] > 200 and cw["recorded_finding_count"] == 200
    assert len({f["id"] for f in cw["findings"]}) == 200
    assert run(endpoint, "acknowledge", {**ack_body(seal, cw), "finding": "0" * 64})["outcome"] == "HOLD"
    assert run(endpoint, "acknowledge", ack_body(seal, cw, index=199))["outcome"] == "FINISHED"
    data = run(endpoint, "status", {})["evidence"]
    assert data["checkwash"]["finding_count"] == cw["finding_count"]
    assert data["checkwash"]["acknowledged_count"] == 1
    assert "first 50 recorded findings" in preview_markdown(endpoint)


def test_nongit_check_input_changes_refuse_ack(endpoint, tmp_path):
    root = tmp_path / "nongit"
    root.mkdir()
    target = root / "test_demo.py"
    target.write_text("def test_it():\n    assert True\n", encoding="utf-8")
    endpoint[0].hub.controller(endpoint[1]).cwd = root
    seal = run(endpoint, "seal", {"requirement": "r", "files": ["test_demo.py"]})
    check = run(endpoint, "checkwash", {})
    assert check["evidence"]["checkwash"]["result"] == "FINDINGS"
    cw = run(endpoint, "status", {})["evidence"]["checkwash"]
    assert cw["acknowledgeable"]
    target.write_text("def test_it():\n    assert 1\n", encoding="utf-8")
    assert run(endpoint, "acknowledge", ack_body(seal, cw))["outcome"] == "HOLD"


def test_browser_all_18_locales_finding_controls_and_rtl_hashes(endpoint, chrome_binary, tmp_path):
    _, seal, _, cw = finding_fixture(endpoint, tmp_path)
    page = open_page(endpoint, chrome_binary, endpoint[1])
    try:
        page.eval("document.getElementById('dg-evidence-open').click(); true")
        page.wait_for("[...document.querySelectorAll('#dg-evidence-panel button')].some(b=>b.textContent==='Acknowledge finding')")
        for loc in ["en", "he", "zh", "zh-TW", "fr", "de", "it", "ja", "ru", "es", "ko", "pt", "pl", "nl", "id", "tr", "uk", "vi", "ar", "hi"]:
            encoded = json.dumps(loc)
            page.eval("window.freehandLanguage("+encoded+");true")
            page.wait_for("document.documentElement.lang===window.freehandLocales.resolve("+encoded+").tag")
            expected = page.eval("window.freehandI18n.translate('Acknowledge finding',"+encoded+") || 'Acknowledge finding'")
            if loc != "en":
                assert expected != "Acknowledge finding", loc
            page.wait_for("[...document.querySelectorAll('#dg-evidence-panel button')].some(b=>b.textContent==="+json.dumps(expected)+")")
            assert page.eval("document.documentElement.dir") == ("rtl" if loc in ("he","ar") else "ltr")
            assert page.eval("[...document.querySelectorAll('#dg-evidence-panel bdi')].some(x=>x.textContent==="+json.dumps(cw["findings"][0]["id"])+")")
            control = page.eval("[...document.querySelectorAll('#dg-evidence-panel button')].find(b=>b.textContent==="+json.dumps(expected)+").disabled")
            assert control is False, loc
    finally:
        page.close()
