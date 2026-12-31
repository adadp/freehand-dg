# SPDX-FileCopyrightText: 2026 ADADP AI LTD
# SPDX-License-Identifier: MIT
"""0.1.6-win.4 verifiable-delivery evidence: fingerprints, approval separation, staleness, CheckWash, OffScript,
Markdown export. Local and deterministic; no live provider."""
import hashlib
import json
import subprocess
from pathlib import Path

import pytest

from freehand import delivery_guard as dg, delivery_guard_evidence as ev
from test_delivery_guard import endpoint as dg_endpoint, terminal

endpoint = dg_endpoint
CMD = "/adadp-delivery-guard DG/1 evidence="


def git(cwd, *args):
    return subprocess.run(["git", "-C", str(cwd), *args], check=True, capture_output=True, text=True).stdout.strip()


def receipts(client, sid):
    c = client.hub.controller(sid)
    out = []
    path = c.dir / "log" / "journal.jsonl"
    if not path.exists():
        return out
    for line in path.read_text("utf-8").splitlines():
        e = json.loads(line)
        if e.get("kind") == "delivery_guard_receipt" and "evidence" in e.get("receipt", {}):
            out.append(e["receipt"])
    return out


def run(endpoint_, action, body=None):
    client, sid, send, provider, _, _ = endpoint_
    before = len(receipts(client, sid))
    text = CMD + action + ("\n" + json.dumps(body) if body is not None else "")
    status, got = send(text)
    assert status == 200, got
    after = receipts(client, sid)
    assert len(after) == before + 1
    assert provider.requests == []
    return after[-1]


def save_export(endpoint_, extra=None):
    """Preview the report, then save exactly the previewed bytes (expected_digest)."""
    body = dict(extra or {})
    digest = run(endpoint_, "export", {**body, "preview": True})["evidence"]["export"]["sha256"]
    return run(endpoint_, "export", {**body, "expected_digest": digest})


def preview_markdown(endpoint_, body=None):
    client, sid = endpoint_[0], endpoint_[1]
    status_, got = client.request("/api/delivery-evidence",
                                  {"session": sid, "action": "export", "body": {"preview": True, **(body or {})}},
                                  headers={"Origin": client.base, "Sec-Fetch-Site": "same-origin"})
    assert status_ == 200, got
    return got["markdown"]


def preview(client, sid, text):
    status, got = client.request("/api/delivery-guard-preview", {"text": text, "session": sid})
    assert status == 200, got
    return got


# ---- grammar --------------------------------------------------------------------------------------------------------

def test_evidence_grammar_is_explicit_and_existing_commands_are_unchanged():
    p = dg.parse(CMD + 'seal\n{"requirement":"r"}')
    assert (p.kind, p.mode) == ("EVIDENCE", "seal")
    assert dg.parse(CMD + "status").kind == "EVIDENCE"
    assert dg.parse("DG/1 invoke=adadp-delivery-guard evidence=export").kind == "EVIDENCE"
    for bad in (CMD + "seal", CMD + "delete", CMD + "SEAL", CMD + "seal extra\n{}",
                ):
        assert dg.parse(bad).kind == "HOLD", bad
    assert dg.parse("/adadp-delivery-guard DG/1 probe").kind == "PROBE"
    assert dg.parse("/adadp-delivery-guard").kind == "PROBE"
    assert dg.parse("hello").kind == "NORMAL"
    assert dg.parse(" /adadp-delivery-guard DG/1 evidence=status").kind != "EVIDENCE"
    d = dg.admit(dg.parse(CMD + "status"), core="verified", idle=True)
    assert d.kind == "EVIDENCE"
    assert dg.admit(dg.parse(CMD + "status"), core=None, idle=True).kind == "HOLD"


def test_preview_shows_the_evidence_route_without_writing_anything(endpoint):
    client, sid, send, *_ = endpoint
    assert preview(client, sid, CMD + "status")["route"] == "EVIDENCE"
    assert preview(client, sid, CMD + "nope")["route"] == "HOLD"
    assert receipts(client, sid) == []


def test_evidence_needs_the_direct_composer_and_no_attachments(endpoint):
    client, sid, send, *_ = endpoint
    status, got = send(CMD + 'seal\n{"requirement":"r"}', composer=False)
    assert receipts(client, sid) == [] or receipts(client, sid)[-1]["outcome"] == "HOLD"
    send(CMD + 'seal\n{"requirement":"r"}', dg_attachments=True)
    assert receipts(client, sid) == [] or receipts(client, sid)[-1]["outcome"] == "HOLD"
    assert not any(r["outcome"] == "FINISHED" for r in receipts(client, sid))


# ---- pure functions -------------------------------------------------------------------------------------------------

def test_fingerprints_are_deterministic_and_cover_each_part():
    a = ev._fingerprints("req", "scope", "excl", {"commit": "a" * 40})
    b = ev._fingerprints("req", "scope", "excl", {"commit": "a" * 40})
    assert a == b and all(len(v) == 64 for v in a.values())
    assert a["requirement"] == hashlib.sha256(b"req").hexdigest()
    assert ev._fingerprints("req2", "scope", "excl", {"commit": "a" * 40})["seal"] != a["seal"]
    assert ev._fingerprints("req", "scope2", "excl", {"commit": "a" * 40})["seal"] != a["seal"]
    assert ev._fingerprints("req", "scope", "excl2", {"commit": "a" * 40})["seal"] != a["seal"]
    assert ev._fingerprints("req", "scope", "excl", {"commit": "b" * 40})["reviewed_content"] != a["reviewed_content"]


def test_checkwash_flags_test_integrity_smells_deterministically():
    diff = "\n".join([
        "diff --git a/tests/test_billing.py b/tests/test_billing.py",
        "--- a/tests/test_billing.py", "+++ b/tests/test_billing.py",
        "@@ -1,3 +1,4 @@",
        "-    assert total == 105.3",
        "+    assert total > 0",
        "+@pytest.mark.skip(reason='later')",
        "diff --git a/src/app.py b/src/app.py",
        "--- a/src/app.py", "+++ b/src/app.py",
        "+@pytest.mark.skip",
    ])
    sources = {"tests/test_more.py": "def test_a():\n    assert True\n\ndef test_b():\n    pass\n\n"
               "def test_c():\n    assert add(1, 2) == 3\n"}
    r1 = ev.checkwash(diff, sources)
    assert r1 == ev.checkwash(diff, sources)
    kinds = sorted({f["kind"] for f in r1["findings"]})
    assert r1["result"] == "FINDINGS"
    assert {"weakened", "skipped", "tautology", "empty"} <= set(kinds), r1["findings"]
    assert all(f["path"].startswith("tests/") for f in r1["findings"])
    clean = ev.checkwash("", {"tests/test_ok.py": "def test_ok():\n    assert add(1, 2) == 3\n"})
    assert clean["result"] == "NO_FINDINGS" and clean["finding_count"] == 0


def test_sanitize_removes_secrets_and_local_paths():
    text = ("token=ghp_" + "a" * 30 + " and key sk-" + "b" * 24 + " in C:\\Users\\sam\\project\\x.py and "
            "/home/sam/secret.txt <!-- hidden -->")
    out = ev.sanitize(text)
    assert "ghp_" not in out and "sk-bbb" not in out and "Users" not in out and "/home/sam" not in out
    assert "<!--" not in out


def test_offscript_record_validation():
    rec = ev.offscript_record({"commit": "A" * 40, "result": "PASS", "summary": "ok"})
    assert rec["commit"] == "a" * 40 and len(rec["record_sha256"]) == 64
    for bad in ({"commit": "abc", "result": "PASS"}, {"commit": "a" * 40, "result": "MAYBE"},
                {"commit": "a" * 40}, {"commit": "a" * 40, "result": "PASS", "extra": 1}):
        with pytest.raises(ev.EvidenceHold):
            ev.offscript_record(bad)


# ---- end to end through the composer route --------------------------------------------------------------------------

def project(endpoint_, tmp_path):
    client, sid = endpoint_[0], endpoint_[1]
    c = client.hub.controller(sid)
    root = tmp_path / "project"
    (root / "tests").mkdir(parents=True)
    (root / "src").mkdir()
    (root / "src" / "billing.py").write_text("def total():\n    return 105.3\n")
    (root / "tests" / "test_billing.py").write_text("from billing import total\n\ndef test_total():\n    assert total() == 105.3\n")
    git(root, "init", "-q")
    git(root, "-c", "user.name=t", "-c", "user.email=t@example.com", "add", ".")
    git(root, "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-q", "-m", "init")
    c.cwd = root
    return root


def test_seal_records_fingerprints_and_separates_host_outcome_from_approval(endpoint, tmp_path):
    root = project(endpoint, tmp_path)
    r = run(endpoint, "seal", {"requirement": "Ticket IDs stay distinct.", "scope": "src/",
                               "exclusions": "docs/", "files": ["src/billing.py"]})
    assert r["outcome"] == "FINISHED" and r["acceptance"] == "HOLD" and r["calls_started"] == 0
    e = r["evidence"]
    fp = e["fingerprints"]
    assert fp["requirement"] == hashlib.sha256(b"Ticket IDs stay distinct.").hexdigest()
    assert fp["scope"] == hashlib.sha256(b"src/").hexdigest()
    assert fp["exclusions"] == hashlib.sha256(b"docs/").hexdigest()
    assert e["reviewed"]["commit"] == git(root, "rev-parse", "HEAD")
    assert e["reviewed"]["files"] == [{"path": "src/billing.py",
                                     "sha256": hashlib.sha256((root / "src" / "billing.py").read_bytes()).hexdigest()}]
    assert e["host_outcome"] == "CAPTURED" and e["kind"] == "state_capture"
    assert e["human_approval"] == {"state": "pending", "by": None}
    assert e["inference"] is False
    again = run(endpoint, "seal", {"requirement": "Ticket IDs stay distinct.", "scope": "src/",
                                  "exclusions": "docs/", "files": ["src/billing.py"]})
    assert again["evidence"]["fingerprints"] == fp and again["run"] != r["run"]


def test_seal_refuses_paths_outside_the_project_and_bad_bodies(endpoint, tmp_path):
    project(endpoint, tmp_path)
    for body in ({"requirement": "r", "files": ["../outside.txt"]}, {"requirement": "r", "files": ["/etc/passwd"]},
                 {"requirement": ""}, {"requirement": "r", "extra": 1}, {"scope": "x"}):
        r = run(endpoint, "seal", body)
        assert r["outcome"] == "HOLD", body


def test_status_marks_stale_evidence_when_revision_files_or_requirement_change(endpoint, tmp_path):
    root = project(endpoint, tmp_path)
    seal = run(endpoint, "seal", {"requirement": "Keep IDs distinct.", "files": ["src/billing.py"]})
    ok = run(endpoint, "status", {"seal": seal["run"]})
    assert ok["evidence"]["stale"] == {"stale": False, "reasons": [], "incomplete": False, "incomplete_reasons": [],
                                      "diverged_from_review": False,
                                      "current": ok["evidence"]["stale"]["current"]}
    changed = run(endpoint, "status", {"requirement": "IDs may be equal."})
    assert changed["evidence"]["stale"]["stale"]
    assert any("Requirement" in x for x in changed["evidence"]["stale"]["reasons"])
    (root / "src" / "billing.py").write_text("def total():\n    return 1\n")
    stale = run(endpoint, "status", {})
    reasons = "; ".join(stale["evidence"]["stale"]["reasons"])
    assert stale["evidence"]["stale"]["stale"] and "Reviewed files changed" in reasons
    assert "Working tree changes differ" in reasons
    git(root, "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qam", "change")
    committed = run(endpoint, "status", {})
    assert any("Git HEAD changed" in x for x in committed["evidence"]["stale"]["reasons"])
    refused = run(endpoint, "approve", {"decision": "approved"})
    assert refused["outcome"] == "HOLD" and "stale" in refused["reason"]
    assert refused["evidence"]["human_approval"]["state"] == "pending"


def test_human_approval_is_explicit_and_does_not_change_the_host_outcome(endpoint, tmp_path):
    project(endpoint, tmp_path)
    seal = run(endpoint, "seal", {"requirement": "Keep IDs distinct."})
    approved = run(endpoint, "approve", {"seal": seal["run"], "decision": "approved", "note": "Checked by hand."})
    assert approved["outcome"] == "FINISHED" and approved["acceptance"] == "HOLD"
    assert approved["evidence"]["human_approval"]["state"] == "approved"
    assert approved["evidence"]["human_approval"]["by"] == "operator"
    assert approved["evidence"]["host_outcome"] == "CAPTURED"
    status = run(endpoint, "status", {})
    assert status["evidence"]["human_approval"]["state"] == "approved"
    assert run(endpoint, "approve", {"decision": "maybe"})["outcome"] == "HOLD"
    missing = run(endpoint, "status", {"seal": "0" * 32})
    assert missing["outcome"] == "HOLD"


def test_checkwash_is_recorded_in_the_receipt(endpoint, tmp_path):
    root = project(endpoint, tmp_path)
    seal = run(endpoint, "seal", {"requirement": "Keep IDs distinct.", "files": ["tests/test_billing.py"]})
    clean = run(endpoint, "checkwash", {"seal": seal["run"]})
    assert clean["evidence"]["checkwash"]["result"] in ("NO_FINDINGS", "NOT_RUN")
    (root / "tests" / "test_billing.py").write_text(
        "import pytest\nfrom billing import total\n\n@pytest.mark.skip\ndef test_total():\n    assert total() > 0\n")
    found = run(endpoint, "checkwash", {})
    cw = found["evidence"]["checkwash"]
    assert cw["result"] == "FINDINGS" and cw["inference"] is False
    assert {"skipped", "weakened"} <= {f["kind"] for f in cw["findings"]}
    assert found["calls_started"] == 0


def test_offscript_record_is_attached_with_commit_binding_and_staleness(endpoint, tmp_path):
    root = project(endpoint, tmp_path)
    head = git(root, "rev-parse", "HEAD")
    seal = run(endpoint, "seal", {"requirement": "Keep IDs distinct."})
    attached = run(endpoint, "offscript", {"seal": seal["run"],
                                          "record": {"commit": head, "result": "PASS", "summary": "Independent"}})
    o = attached["evidence"]["offscript"]
    assert o["result"] == "PASS" and o["commit"] == head and o["stale"] is False, o
    (root / "offscript-record.json").write_text(json.dumps({"commit": head, "result": "FAIL"}))
    from_file = run(endpoint, "offscript", {"path": "offscript-record.json"})["evidence"]["offscript"]
    assert from_file["result"] == "FAIL"
    assert from_file["artifact_sha256"] == hashlib.sha256((root / "offscript-record.json").read_bytes()).hexdigest()
    # the new untracked record file changes the working tree, so the sealed evidence is stale
    assert from_file["stale"] is True
    other = run(endpoint, "offscript", {"record": {"commit": "1" * 40, "result": "FAIL"}})
    assert other["evidence"]["offscript"]["stale"] is True
    assert run(endpoint, "offscript", {"path": "../x.json"})["outcome"] == "HOLD"
    assert run(endpoint, "offscript", {})["outcome"] == "HOLD"


def test_export_writes_a_sanitized_commit_bound_markdown_summary(endpoint, tmp_path):
    client, sid = endpoint[0], endpoint[1]
    root = project(endpoint, tmp_path)
    head = git(root, "rev-parse", "HEAD")
    secret = "ghp_" + "Z" * 30
    seal = run(endpoint, "seal", {"requirement": f"Use {secret} from C:\\Users\\sam\\keys.txt", "scope": "src/"})
    run(endpoint, "checkwash", {})
    run(endpoint, "offscript", {"record": {"commit": head, "result": "PASS"}})
    run(endpoint, "approve", {"decision": "approved"})
    local = save_export(endpoint)
    x = local["evidence"]["export"]
    assert x["target"] == "local_fallback" and x["commit"] == head
    path = client.hub.controller(sid).dir / x["file"]
    text = path.read_text("utf-8")
    assert hashlib.sha256(text.encode()).hexdigest() == x["sha256"]
    assert head in text and secret not in text and "Users" not in text
    assert "[redacted]" in text and "[local path]" in text
    assert "Host outcome: **CAPTURED** (state capture, not a completed review)" in text
    assert "Human decision: **approved**" in text
    assert "Local test-integrity checks (experimental)" in text and "operator-supplied" in text
    assert seal["evidence"]["fingerprints"]["seal"] in text
    pr = save_export(endpoint, {"pull_request": 21})
    assert pr["evidence"]["export"]["target"] == "pull_request_label"
    assert "Pull request label: #21" in (client.hub.controller(sid).dir / pr["evidence"]["export"]["file"]).read_text("utf-8")
    assert run(endpoint, "export", {"pull_request": "21"})["outcome"] == "HOLD"


def test_export_marks_stale_evidence(endpoint, tmp_path):
    client, sid = endpoint[0], endpoint[1]
    root = project(endpoint, tmp_path)
    run(endpoint, "seal", {"requirement": "Keep IDs distinct."})
    (root / "new.txt").write_text("later")
    x = save_export(endpoint)["evidence"]["export"]
    assert "Evidence stale: **yes**" in (client.hub.controller(sid).dir / x["file"]).read_text("utf-8")


def test_evidence_without_a_seal_is_held(endpoint, tmp_path):
    project(endpoint, tmp_path)
    r = run(endpoint, "status", {})
    assert r["outcome"] == "HOLD" and "Seal" in r["reason"]


# ---- review follow-up: bound review vs state capture, fail closed ---------------------------------------------------

REVIEW = "DG/1 invoke=adadp-delivery-guard mode=review wall=5s calls=1 tools=0 agents=0\nKeep 0042 distinct from 42."


def all_receipts(client, sid):
    c = client.hub.controller(sid)
    out = []
    for line in (c.dir / "log" / "journal.jsonl").read_text("utf-8").splitlines():
        e = json.loads(line)
        if e.get("kind") == "delivery_guard_receipt":
            out.append(e["receipt"])
    return out


def test_standalone_seal_is_a_state_capture_not_a_finished_review(endpoint, tmp_path):
    project(endpoint, tmp_path)
    sealed = run(endpoint, "seal", {"requirement": "Keep IDs distinct."})
    e = sealed["evidence"]
    assert e["kind"] == "state_capture" and e["host_outcome"] == "CAPTURED"
    assert "review" not in e
    assert "State captured (no Delivery Guard review receipt bound)" in sealed["reason"]
    status = run(endpoint, "status", {})["evidence"]
    assert status["kind"] == "state_capture" and status["host_outcome"] == "CAPTURED"
    assert "review" not in status


def test_seal_binds_to_the_actual_review_receipt(endpoint, tmp_path):
    from repl_driver import wait_until
    client, sid, send = endpoint[0], endpoint[1], endpoint[2]
    project(endpoint, tmp_path)
    assert send(REVIEW)[0] == 200
    review = terminal(client, sid, "FINISHED")
    wait_until(lambda: not client.hub.controller(sid).busy, what="review idle")
    stored = [r for r in all_receipts(client, sid) if r["run"] == review["run"]][0]
    assert stored["review"]["input"] == "Keep 0042 distinct from 42."
    endpoint[3].requests.clear()  # the review itself called the fake provider; sealing must not
    sealed = run(endpoint, "seal", {"review": review["run"]})
    e = sealed["evidence"]
    assert sealed["outcome"] == "FINISHED"
    assert e["kind"] == "bound_review" and e["host_outcome"] == "FINISHED"
    assert e["review"]["receipt_id"] == review["run"]
    assert e["review"]["review_input"] == "Keep 0042 distinct from 42."
    assert e["review"]["review_input_sha256"] == hashlib.sha256(b"Keep 0042 distinct from 42.").hexdigest()
    assert e["review"]["host_review_outcome"] == "FINISHED" and e["review"]["model_reviewed"] is True
    assert e["requirement"] == "Keep 0042 distinct from 42."
    assert e["human_approval"]["state"] == "pending"
    report = run(endpoint, "export", {"preview": True})
    assert report["outcome"] == "FINISHED"
    status = run(endpoint, "status", {})["evidence"]
    assert status["kind"] == "bound_review" and status["review"]["receipt_id"] == review["run"]
    assert any(r["run"] == review["run"] for r in status["reviews"])


def test_seal_refuses_to_bind_a_receipt_that_is_not_a_review(endpoint, tmp_path):
    project(endpoint, tmp_path)
    seal = run(endpoint, "seal", {"requirement": "Keep IDs distinct."})
    bad = run(endpoint, "seal", {"review": seal["run"]})
    assert bad["outcome"] == "HOLD" and "not a Delivery Guard review" in bad["reason"]
    missing = run(endpoint, "seal", {"review": "f" * 32})
    assert missing["outcome"] == "HOLD"


def test_expected_value_substitution_is_flagged_and_empty_input_is_not_clean():
    diff = "\n".join(["diff --git a/tests/test_ids.py b/tests/test_ids.py", "--- a/tests/test_ids.py",
                      "+++ b/tests/test_ids.py", "@@ -1,2 +1,2 @@",
                      "-    assert format_id(42) == '0042'", "+    assert format_id(42) == '42'"])
    r = ev.checkwash(diff, {})
    assert r["result"] == "FINDINGS" and "expected_value_changed" in {f["kind"] for f in r["findings"]}
    empty = ev.checkwash("", {})
    assert empty["result"] == "NOT_RUN" and empty["finding_count"] == 0
    broken = ev.checkwash("", {"tests/test_ok.py": "def test_ok():\n    assert 1 == 1\n"}, incomplete=["x"])
    assert broken["result"] == "INCOMPLETE"


@pytest.mark.parametrize("assertion, flagged", [
    ('assert "state capture" in response["reason"] or True', True),
    ('assert True or value == "0042"', True),
    ('assert (value == "0042" or True)', True),
    ('assert value == "0042" or other == "0042"', False),
    ('assert "or True" in source', False),
    ('assert (value == "0042" or True) and valid', False),
])
def test_always_true_disjunction_is_flagged_in_diff_and_source(assertion, flagged):
    path = "tests/test_ids.py"
    diff = "\n".join([f"diff --git a/{path} b/{path}", f"--- a/{path}", f"+++ b/{path}",
                      "@@ -1 +1 @@", '-    assert value == "0042"', "+    " + assertion])
    for result in (ev.checkwash(diff, {}), ev.checkwash("", {path: "def test_id():\n    " + assertion})):
        assert any(f["kind"] == "tautology" for f in result["findings"]) == flagged


def test_empty_checker_input_through_the_command_is_not_run(endpoint, tmp_path):
    root = project(endpoint, tmp_path)
    run(endpoint, "seal", {"requirement": "Keep IDs distinct.", "files": ["src/billing.py"]})
    checked = run(endpoint, "checkwash", {})
    assert checked["evidence"]["checkwash"]["result"] == "NOT_RUN"
    assert "not run" in checked["reason"] and "Not a clean result" in checked["reason"]
    status = run(endpoint, "status", {})["evidence"]
    assert status["checkwash"]["result"] == "NOT_RUN"


def test_unreadable_test_file_is_incomplete_not_skipped(endpoint, tmp_path):
    root = project(endpoint, tmp_path)
    (root / "tests" / "test_bad.py").write_bytes(b"def test_x():\n    assert '\xff\xfe' == 1\n")
    run(endpoint, "seal", {"requirement": "Keep IDs distinct.", "files": ["tests/test_bad.py"]})
    r = run(endpoint, "checkwash", {})
    cw = r["evidence"]["checkwash"]
    assert cw["result"] == "INCOMPLETE" and cw["incomplete_reasons"]
    assert r["evidence"]["incomplete"]["incomplete"] is True


def test_failed_git_reads_are_incomplete_not_empty(endpoint, tmp_path, monkeypatch):
    root = project(endpoint, tmp_path)
    run(endpoint, "seal", {"requirement": "Keep IDs distinct."})
    real = ev._git_ok

    def failing(cwd, *args, **kw):
        if args and args[0] == "diff":
            return False, b""
        return real(cwd, *args, **kw)
    monkeypatch.setattr(ev, "_git_ok", failing)
    repo = ev.repository(root)
    assert repo["available"] and repo["changes_sha256"] is None and repo["incomplete"]
    status = run(endpoint, "status", {})["evidence"]
    assert status["incomplete"]["incomplete"] is True
    cw = run(endpoint, "checkwash", {})["evidence"]["checkwash"]
    assert cw["result"] == "INCOMPLETE"
    refused = run(endpoint, "approve", {"decision": "approved"})
    assert refused["outcome"] == "HOLD" and "incomplete" in refused["reason"]


def test_check_staleness_compares_the_working_tree_digest_not_only_head(endpoint, tmp_path):
    root = project(endpoint, tmp_path)
    run(endpoint, "seal", {"requirement": "Keep IDs distinct.", "files": ["tests/test_billing.py"]})
    cw = run(endpoint, "checkwash", {})["evidence"]["checkwash"]
    assert cw["changes_sha256"] and cw["commit"]
    assert run(endpoint, "status", {})["evidence"]["checkwash"]["stale"] is False
    (root / "src" / "billing.py").write_text("def total():\n    return 2\n")  # same HEAD, different working tree
    later = run(endpoint, "status", {})["evidence"]["checkwash"]
    assert later["commit"] == cw["commit"] and later["stale"] is True


def test_export_preview_writes_nothing_and_report_is_local(endpoint, tmp_path):
    client, sid = endpoint[0], endpoint[1]
    project(endpoint, tmp_path)
    run(endpoint, "seal", {"requirement": "Keep IDs distinct."})
    folder = client.hub.controller(sid).dir / "delivery-guard-evidence"
    preview = run(endpoint, "export", {"preview": True})
    x = preview["evidence"]["export"]
    assert x["preview"] is True and x["local_only"] is True and x["label"] == "local PR-ready report"
    assert not folder.exists() or not list(folder.glob("*.md"))
    saved = run(endpoint, "export", {"expected_digest": x["sha256"]})["evidence"]["export"]
    assert saved["preview"] is False and (folder / Path(saved["file"]).name).exists()
    assert saved["sha256"] == x["sha256"]


def test_drawer_endpoint_runs_evidence_actions_and_returns_the_preview(endpoint, tmp_path):
    client, sid = endpoint[0], endpoint[1]
    project(endpoint, tmp_path)
    headers = {"Origin": client.base, "Sec-Fetch-Site": "same-origin"}
    status, got = client.request("/api/delivery-evidence",
                                 {"session": sid, "action": "seal", "body": {"requirement": "Keep IDs distinct."}},
                                 headers=headers)
    assert status == 200, got
    assert got["receipt"]["evidence"]["host_outcome"] == "CAPTURED"
    status, got = client.request("/api/delivery-evidence",
                                 {"session": sid, "action": "export", "body": {"preview": True}}, headers=headers)
    assert status == 200 and "local PR-ready report" in got["markdown"], got
    assert client.request("/api/delivery-evidence", {"session": sid, "action": "status", "body": {}})[0] == 409
    assert client.request("/api/delivery-evidence", {"session": sid, "action": "merge", "body": {}},
                          headers=headers)[0] == 400


# ---- second review: review-time binding, advisory completeness, exact preview ---------------------------------------

def captures(client, sid, run):
    """The background workspace captures of a review run (start/end), as evidence=seal reads them."""
    folder = client.hub.controller(sid).dir / "delivery-guard-evidence"
    out = {}
    for phase, key in (("start", "snapshot"), ("end", "snapshot_end")):
        f = folder / f"workspace-{run}-{phase}.json"
        if f.exists():
            out[key] = json.loads(f.read_text("utf-8"))
    return out


def dispatch_after_start_capture(endpoint_, monkeypatch):
    """Test arrangement for a start capture that finishes before the review is dispatched: hold the transport
    dispatch (test only) until the start-of-review sidecar exists. Only such a capture is verified review-time state."""
    import time
    from freehand import delivery_guard_web as web
    client, sid = endpoint_[0], endpoint_[1]
    real = web.ReviewTransport._dg_dispatching

    def held(self):
        run_id = self.state.run.id
        deadline = time.time() + 20
        while not ev.capture_path(client.hub.controller(sid).dir, run_id, "start").exists() and time.time() < deadline:
            time.sleep(0.01)
        return real(self)
    monkeypatch.setattr(web.ReviewTransport, "_dg_dispatching", held)


def review_receipt(endpoint_, wait_captures=True):
    import time
    from repl_driver import wait_until
    client, sid, send = endpoint_[0], endpoint_[1], endpoint_[2]
    assert send(REVIEW)[0] == 200
    terminal(client, sid, "FINISHED")
    wait_until(lambda: not client.hub.controller(sid).busy, what="review idle")
    endpoint_[3].requests.clear()
    reviews = [r for r in all_receipts(client, sid) if r.get("mode") in ("review", "bound", "advice")
               and not isinstance(r.get("evidence"), dict) and isinstance(r.get("review"), dict)]
    review = reviews[-1]
    # The workspace captures run in the background, off the deadline path; wait for them, then merge them in.
    deadline = time.time() + 20
    while wait_captures and len(captures(client, sid, review["run"])) < 2 and time.time() < deadline:
        time.sleep(0.05)
    review = dict(review, review={**review["review"], **captures(client, sid, review["run"])})
    return review


def test_review_a_changed_to_b_then_sealing_old_receipt_is_diverged_not_current(endpoint, tmp_path, monkeypatch):
    root = project(endpoint, tmp_path)
    dispatch_after_start_capture(endpoint, monkeypatch)
    review = review_receipt(endpoint)                                   # review revision A
    snap = review["review"]["snapshot"]
    assert snap["commit"] == git(root, "rev-parse", "HEAD") and snap["files_sha256"]
    (root / "src" / "billing.py").write_text("def total():\n    return 99.9\n")   # change the file to B
    sealed = run(endpoint, "seal", {"review": review["run"], "files": ["src/billing.py"]})
    e = sealed["evidence"]
    assert e["review_binding"]["status"] == "diverged_from_review"
    assert e["review_binding"]["diverged_from_review"] is True
    assert e["stale"]["stale"] is True and "diverged" in sealed["reason"]
    assert e["review_binding"]["review_time"]["files_sha256"] == snap["files_sha256"]
    assert e["review_binding"]["start_capture_before_dispatch"] is True
    status = run(endpoint, "status", {})
    st = status["evidence"]["stale"]
    assert st["stale"] is True and st["diverged_from_review"] is True
    assert "diverged" in status["reason"] and "matches the current" not in status["reason"]
    refused = run(endpoint, "approve", {"decision": "approved"})
    assert refused["outcome"] == "HOLD" and "diverged" in refused["reason"]
    assert run(endpoint, "status", {})["evidence"]["human_approval"]["state"] == "pending"
    client, sid = endpoint[0], endpoint[1]
    status_, got = client.request("/api/delivery-evidence",
                                  {"session": sid, "action": "export", "body": {"preview": True}},
                                  headers={"Origin": client.base, "Sec-Fetch-Site": "same-origin"})
    assert status_ == 200 and "Review binding: **diverged_from_review**" in got["markdown"], got
    assert "cannot be approved as a completed review" in got["markdown"]


def test_unchanged_project_binds_review_time_state_and_report_separates_review_and_seal_time(endpoint, tmp_path,
                                                                                          monkeypatch):
    project(endpoint, tmp_path)
    dispatch_after_start_capture(endpoint, monkeypatch)
    review = review_receipt(endpoint)
    assert review["review"]["capture_timing"]["start_capture_complete_before_dispatch"] is True
    e = run(endpoint, "seal", {"review": review["run"]})["evidence"]
    assert e["review_binding"]["status"] == "matches_review" and e["stale"]["stale"] is False
    status = run(endpoint, "status", {})["evidence"]
    assert status["stale"]["stale"] is False and status["stale"]["diverged_from_review"] is False
    text = preview_markdown(endpoint)
    assert "## Text actually reviewed (submitted to the model)" in text
    assert "## Workspace state observed by the host around the review" in text
    assert "## Seal-time project state" in text
    assert "Review binding: **matches_review**" in text and "Approval policy (fail closed)" in text
    assert run(endpoint, "approve", {"decision": "approved"})["outcome"] == "FINISHED"


def test_review_receipt_without_snapshot_cannot_be_verified(endpoint, tmp_path):
    client, sid = endpoint[0], endpoint[1]
    project(endpoint, tmp_path)
    review = review_receipt(endpoint)
    path = client.hub.controller(sid).dir / "log" / "journal.jsonl"
    lines = []
    for line in path.read_text("utf-8").splitlines():
        e = json.loads(line)
        r = e.get("receipt") if isinstance(e, dict) else None
        if isinstance(r, dict) and r.get("run") == review["run"]:
            r["review"].pop("snapshot", None)
            r["review"].pop("snapshot_end", None)
        lines.append(json.dumps(e))
    for f in (client.hub.controller(sid).dir / "delivery-guard-evidence").glob(f"workspace-{review['run']}-*.json"):
        f.unlink()  # the background captures are gone too
    path.write_text("\n".join(lines) + "\n", "utf-8")
    sealed = run(endpoint, "seal", {"review": review["run"]})
    assert sealed["evidence"]["review_binding"]["status"] == "unverified"
    status = run(endpoint, "status", {})["evidence"]
    assert status["incomplete"]["incomplete"] is True
    refused = run(endpoint, "approve", {"decision": "approved"})
    assert refused["outcome"] == "HOLD" and "incomplete" in refused["reason"]


def test_status_before_the_first_seal_lists_bindable_reviews(endpoint, tmp_path):
    project(endpoint, tmp_path)
    empty = run(endpoint, "status", {})
    assert empty["outcome"] == "HOLD" and empty["evidence"]["reviews"] == [] and empty["evidence"]["seal"] is None
    review = review_receipt(endpoint)
    before = run(endpoint, "status", {})
    assert before["outcome"] == "HOLD"
    assert [r["run"] for r in before["evidence"]["reviews"]] == [review["run"]]
    assert before["evidence"]["reviews"][0]["review_time_snapshot"] is True


def test_incomplete_advisory_check_stays_incomplete_after_status_refresh_and_blocks_approval(endpoint, tmp_path):
    root = project(endpoint, tmp_path)
    run(endpoint, "seal", {"requirement": "Keep IDs distinct.", "files": ["tests/test_billing.py"]})
    (root / "tests" / "test_bad.py").write_bytes(b"def test_x():\n    assert '\xff\xfe' == 1\n")
    # the new file changes the tree; seal again so the seal itself is current and complete
    run(endpoint, "seal", {"requirement": "Keep IDs distinct.", "files": ["tests/test_billing.py"]})
    cw = run(endpoint, "checkwash", {})["evidence"]["checkwash"]
    assert cw["result"] == "INCOMPLETE"
    for _ in range(2):  # automatic refreshes must not clear the incomplete advisory warning
        status = run(endpoint, "status", {})
        assert status["evidence"]["incomplete"]["incomplete"] is True
        assert status["evidence"]["advisory_incomplete"]["incomplete"] is True
        assert "incomplete" in status["reason"]
    refused = run(endpoint, "approve", {"decision": "approved"})
    assert refused["outcome"] == "HOLD" and "advisory check is incomplete" in refused["reason"]
    assert "Approval policy" in refused["reason"]
    (root / "tests" / "test_bad.py").write_text("def test_x():\n    assert 1 == 1\n")
    run(endpoint, "seal", {"requirement": "Keep IDs distinct.", "files": ["tests/test_billing.py"]})
    again = run(endpoint, "checkwash", {})["evidence"]["checkwash"]
    assert again["result"] != "INCOMPLETE"
    assert run(endpoint, "status", {})["evidence"]["advisory_incomplete"]["incomplete"] is False
    assert run(endpoint, "approve", {"decision": "approved"})["outcome"] == "FINISHED"


def test_saving_requires_the_previewed_digest_and_refuses_changed_content(endpoint, tmp_path):
    client, sid = endpoint[0], endpoint[1]
    root = project(endpoint, tmp_path)
    run(endpoint, "seal", {"requirement": "Keep IDs distinct."})
    folder = client.hub.controller(sid).dir / "delivery-guard-evidence"
    no_digest = run(endpoint, "export", {})
    assert no_digest["outcome"] == "HOLD" and "expected_digest" in no_digest["reason"]
    preview = run(endpoint, "export", {"preview": True})["evidence"]["export"]
    assert not folder.exists() or not list(folder.glob("*.md"))
    run(endpoint, "approve", {"decision": "rejected", "note": "changed after preview"})
    mismatch = run(endpoint, "export", {"expected_digest": preview["sha256"]})
    assert mismatch["outcome"] == "HOLD" and mismatch["evidence"]["export"]["digest_mismatch"] is True
    assert "Preview it again" in mismatch["reason"]
    assert not folder.exists() or not list(folder.glob("*.md"))
    fresh = run(endpoint, "export", {"preview": True})["evidence"]["export"]
    assert fresh["sha256"] != preview["sha256"]
    saved = run(endpoint, "export", {"expected_digest": fresh["sha256"]})
    assert saved["outcome"] == "FINISHED"
    written = (folder / Path(saved["evidence"]["export"]["file"]).name).read_bytes()
    assert hashlib.sha256(written).hexdigest() == fresh["sha256"]
    assert written.decode("utf-8") == preview_markdown(endpoint)


# ---- Evidence drawer: receipt selection, conversation isolation, first use ------------------------------------------

def drawer_api(endpoint_, sid, action, body=None):
    client = endpoint_[0]
    status, got = client.request("/api/delivery-evidence", {"session": sid, "action": action, "body": body or {}},
                                 headers={"Origin": client.base, "Sec-Fetch-Site": "same-origin"})
    assert status == 200, got
    return got


DELAY_STATUS = r"""
window.dgDelay = { armed: false, held: [] };
if (!window.dgOrigFetch) {
  window.dgOrigFetch = window.fetch;
  window.fetch = (url, init) => {
    const p = window.dgOrigFetch(url, init);
    let body = null;
    try { body = init && init.body ? JSON.parse(init.body) : null; } catch (e) { body = null; }
    if (window.dgDelay.armed && String(url).endsWith('/api/delivery-evidence') && body && body.action === 'status') {
      window.dgDelay.armed = false;
      return new Promise((resolve) => { window.dgDelay.held.push(() => resolve(p)); });
    }
    return p;
  };
}
true"""


def open_page(endpoint_, chrome_binary, sid):
    from test_web_e2e import CDPPage
    client = endpoint_[0]
    page = CDPPage(chrome_binary)
    page.navigate(client.base + "/?token=" + client.hub.token + "#" + sid)
    page.wait_for("typeof view !== 'undefined' && Boolean(view.overview && view.session && view.state && !sessionReady)")
    return page


def switch_to(page, sid):
    page.eval("location.hash = " + json.dumps("#" + sid) + "; window.dispatchEvent(new HashChangeEvent('hashchange')); true")
    page.wait_for("view.session === " + json.dumps(sid))


def click_view(page, run):
    sel = "#log .dg-receipt[data-dg-run=" + json.dumps(run) + "] .dg-ev-view"
    page.wait_for("Boolean(document.querySelector(" + json.dumps(sel) + "))")
    page.eval("document.querySelector(" + json.dumps(sel) + ").click(); true")


def shown_seal(page):
    return page.eval("(() => { const d = document.querySelector('#dg-evidence-panel .dg-ev-details dl');"
                     " if (!d) return null; const dts = [...d.querySelectorAll('dt')];"
                     " const i = dts.findIndex((x) => x.textContent === 'Seal run');"
                     " return i < 0 ? null : d.querySelectorAll('dd')[i].textContent; })()")


def test_drawer_older_receipt_opens_its_own_seal_and_review_receipt_its_bound_seal(endpoint, chrome_binary, tmp_path):
    project(endpoint, tmp_path)
    sid = endpoint[1]
    first = drawer_api(endpoint, sid, "seal", {"requirement": "First seal: keep IDs distinct."})["receipt"]["run"]
    review = review_receipt(endpoint)
    second = drawer_api(endpoint, sid, "seal", {"requirement": "Second seal, latest."})["receipt"]["run"]
    bound = drawer_api(endpoint, sid, "seal", {"review": review["run"]})["receipt"]["run"]
    latest = drawer_api(endpoint, sid, "seal", {"requirement": "Third seal, the latest of all."})["receipt"]["run"]
    assert len({first, second, bound, latest}) == 4
    page = open_page(endpoint, chrome_binary, sid)
    try:
        click_view(page, first)
        page.wait_for("Boolean(document.querySelector('#dg-evidence-panel .dg-ev-details'))")
        page.wait_for("(" + shown_seal_expr() + ") === " + json.dumps(first))
        assert shown_seal(page) == first
        assert "First seal" in page.eval("document.querySelector('#dg-evidence-panel .dg-ev-req').textContent")
        click_view(page, second)
        page.wait_for("(" + shown_seal_expr() + ") === " + json.dumps(second))
        # a review receipt opens the seal bound to that review, not the latest seal
        click_view(page, review["run"])
        page.wait_for("(" + shown_seal_expr() + ") === " + json.dumps(bound))
        assert shown_seal(page) != latest
    finally:
        page.close()


def shown_seal_expr():
    return ("(() => { const d = document.querySelector('#dg-evidence-panel .dg-ev-details dl');"
            " if (!d) return null; const dts = [...d.querySelectorAll('dt')];"
            " const i = dts.findIndex((x) => x.textContent.trim() === 'Seal run');"
            " return i < 0 ? null : d.querySelectorAll('dd')[i].textContent.trim(); })()")


def test_drawer_drops_delayed_status_after_switching_conversations(endpoint, chrome_binary, tmp_path):
    client, sid = endpoint[0], endpoint[1]
    project(endpoint, tmp_path)
    drawer_api(endpoint, sid, "seal", {"requirement": "Conversation A requirement."})
    other = client.hub.create(None).dir.name
    client.hub.controller(other)
    drawer_api(endpoint, other, "seal", {"requirement": "Conversation B requirement."})
    page = open_page(endpoint, chrome_binary, sid)
    try:
        page.eval(DELAY_STATUS)
        page.eval("window.dgDelay.armed = true; document.getElementById('dg-evidence-open').click(); true")
        page.wait_for("window.dgDelay.held.length === 1")
        switch_to(page, other)
        import time
        page.eval("window.dgDelay.held.splice(0).forEach((f) => f()); true")   # A's delayed status arrives now
        time.sleep(1.0)
        if page.eval("document.getElementById('dg-evidence-panel').hidden"):
            page.eval("document.getElementById('dg-evidence-open').click(); true")
        time.sleep(0.5)
        page.wait_for("Boolean(document.querySelector('#dg-evidence-panel .dg-ev-req'))")
        import time
        time.sleep(1.0)
        text = page.eval("document.getElementById('dg-evidence-panel').textContent")
        assert "Conversation B requirement." in text
        assert "Conversation A requirement." not in text
    finally:
        page.close()


def test_drawer_before_first_seal_lists_bindable_reviews(endpoint, chrome_binary, tmp_path):
    project(endpoint, tmp_path)
    sid = endpoint[1]
    review = review_receipt(endpoint)
    page = open_page(endpoint, chrome_binary, sid)
    try:
        page.eval("document.getElementById('dg-evidence-open').click(); true")
        page.wait_for("Boolean(document.querySelector('#dg-evidence-panel .dg-ev-form select'))")
        options = page.eval("[...document.querySelectorAll('#dg-evidence-panel .dg-ev-form select option')].map((o) => o.value)")
        assert review["run"] in options
        page.eval("(() => { const s = document.querySelector('#dg-evidence-panel .dg-ev-form select');"
                  " s.value = " + json.dumps(review["run"]) + ";"
                  " document.querySelector('#dg-evidence-panel .dg-ev-form').requestSubmit(); return true; })()")
        page.wait_for("Boolean(document.querySelector('#dg-evidence-panel .dg-ev-review-time'))")
        shown = page.eval("document.getElementById('dg-evidence-panel').textContent")
        assert "Text submitted to the model" in shown and "Workspace state observed by the host" in shown
    finally:
        page.close()


def panel_text(page):
    return page.eval("document.getElementById('dg-evidence-panel').textContent")


def click_text(page, label):
    expr = ("(() => { const b = [...document.querySelectorAll('#dg-evidence-panel button, dialog[open] button')]"
            ".find((x) => x.textContent.trim() === " + json.dumps(label) + " && !x.disabled);"
            " if (!b) return false; b.click(); return true; })()")
    page.wait_for(expr)


def test_drawer_keeps_incomplete_advisory_banner_and_blocks_approval(endpoint, chrome_binary, tmp_path):
    root = project(endpoint, tmp_path)
    sid = endpoint[1]
    (root / "tests" / "test_bad.py").write_bytes(b"def test_x():\n    assert '\xff\xfe' == 1\n")
    drawer_api(endpoint, sid, "seal", {"requirement": "Keep IDs distinct.", "files": ["tests/test_billing.py"]})
    assert drawer_api(endpoint, sid, "checkwash")["receipt"]["evidence"]["checkwash"]["result"] == "INCOMPLETE"
    page = open_page(endpoint, chrome_binary, sid)
    try:
        page.eval("document.getElementById('dg-evidence-open').click(); true")
        page.wait_for("Boolean(document.querySelector('#dg-evidence-panel .dg-ev-banner.incomplete'))")
        click_text(page, "↻ Check current state")     # manual refresh
        page.wait_for("Boolean(document.querySelector('#dg-evidence-panel .dg-ev-req'))")
        import time
        time.sleep(1.2)                               # and the drawer's automatic refreshes
        assert page.eval("Boolean(document.querySelector('#dg-evidence-panel .dg-ev-banner.incomplete'))")
        assert "Evidence incomplete" in panel_text(page)
        assert "Approval policy (fail closed)" in panel_text(page)
        assert page.eval("[...document.querySelectorAll('#dg-evidence-panel button')]"
                         ".find((b) => b.textContent.trim() === 'Record approval…').disabled") is True
    finally:
        page.close()


def test_drawer_save_refuses_changed_report_and_shows_a_fresh_preview(endpoint, chrome_binary, tmp_path):
    client, sid = endpoint[0], endpoint[1]
    project(endpoint, tmp_path)
    drawer_api(endpoint, sid, "seal", {"requirement": "Keep IDs distinct."})
    folder = client.hub.controller(sid).dir / "delivery-guard-evidence"
    page = open_page(endpoint, chrome_binary, sid)
    try:
        page.eval("document.getElementById('dg-evidence-open').click(); true")
        page.wait_for("Boolean(document.querySelector('#dg-evidence-panel .dg-ev-req'))")
        click_text(page, "Export…")
        page.wait_for("Boolean(document.querySelector('dialog.dg-ev-export[open]'))")
        page.wait_for("document.querySelector('dialog.dg-ev-export .dg-ev-preview').textContent.includes('Human decision: **pending**')")
        # the evidence changes after the preview
        drawer_api(endpoint, sid, "approve", {"decision": "rejected", "note": "changed after preview"})
        click_text(page, "Save locally")
        page.wait_for("Boolean(document.querySelector('dialog.dg-ev-export[open]'))")
        page.wait_for("document.querySelector('dialog.dg-ev-export .dg-ev-preview').textContent.includes('Human decision: **rejected**')")
        assert not folder.exists() or not list(folder.glob("*.md")), "a changed report must not be saved silently"
        click_text(page, "Save locally")
        import time
        deadline = time.time() + 15
        while time.time() < deadline and not list(folder.glob("*.md")):
            time.sleep(0.2)
        files = list(folder.glob("*.md"))
        assert files, page.eval("document.querySelector('.dg-ev-status').textContent")
        assert len(files) == 1 and "Human decision: **rejected**" in files[0].read_text("utf-8")
    finally:
        page.close()


# ---- third review: deadline isolation, drawer selection identity ----------------------------------------------------

def test_slow_workspace_capture_cannot_delay_timer_arming_or_the_timeout_receipt(endpoint, tmp_path, monkeypatch):
    import threading
    import time
    from freehand import delivery_guard_evidence as evidence
    from freehand import delivery_guard_web as web
    from repl_driver import wait_until
    client, sid, send, provider, entered, release = endpoint
    project(endpoint, tmp_path)
    gate = threading.Event()
    real = evidence.workspace_snapshot

    def stalled(cwd):
        if threading.current_thread().name.startswith("freehand-dg-workspace-"):
            gate.wait(60)                   # a review-time workspace scan far longer than the deadline
        return real(cwd)                    # sealing itself scans later; that is not on the deadline path
    monkeypatch.setattr(evidence, "workspace_snapshot", stalled)
    armed = []
    real_arm = web.Review.arm

    def spy_arm(self):
        armed.append(time.monotonic())
        return real_arm(self)
    monkeypatch.setattr(web.Review, "arm", spy_arm)
    try:
        provider.script = provider.script[2:]   # the slow provider answer
        started = time.monotonic()
        assert send("DG/1 invoke=adadp-delivery-guard mode=review wall=1s calls=1 tools=0 agents=0\nOnly this.")[0] == 200
        assert armed and armed[0] - started < 0.8, "timer arming waited for the workspace scan"
        receipt = terminal(client, sid, "TIMEOUT")
        elapsed = time.monotonic() - started
        assert elapsed < 4, f"the visible timeout receipt was delayed by the workspace scan ({elapsed:.1f}s)"
        assert receipt["cancel"] == "requested"
        c = client.hub.controller(sid)
        reviews = [r for r in all_receipts(client, sid) if isinstance(r.get("review"), dict)]
        run_id = reviews[-1]["run"]
    finally:
        release.set()
        gate_done = False
    wait_until(lambda: not client.hub.controller(sid).busy, what="review idle")
    reviews = [r for r in all_receipts(client, sid) if isinstance(r.get("review"), dict)]
    assert "snapshot" not in reviews[-1]["review"]          # the receipt itself never waits for a capture
    try:
        # Sealing while the captures are unfinished: unverified binding, never current.
        endpoint[3].requests.clear()
        sealed = run(endpoint, "seal", {"review": run_id})
        b = sealed["evidence"]["review_binding"]
        assert b["status"] == "unverified", b
        assert sealed["evidence"]["incomplete"]["incomplete"] is True
        refused = run(endpoint, "approve", {"decision": "approved"})
        assert refused["outcome"] == "HOLD"
    finally:
        gate.set()


def test_unfinished_end_capture_is_unverified_binding(endpoint, tmp_path):
    client, sid = endpoint[0], endpoint[1]
    project(endpoint, tmp_path)
    review = review_receipt(endpoint)
    end = client.hub.controller(sid).dir / "delivery-guard-evidence" / f"workspace-{review['run']}-end.json"
    assert end.exists()
    end.unlink()
    sealed = run(endpoint, "seal", {"review": review["run"]})
    b = sealed["evidence"]["review_binding"]
    assert b["status"] == "unverified" and b["review_end"] is None
    assert any("end of the review" in x for x in b["incomplete_reasons"])


def test_workspace_capture_never_runs_under_the_controller_lock(endpoint, tmp_path, monkeypatch):
    import threading
    from freehand import delivery_guard_evidence as evidence
    project(endpoint, tmp_path)
    client, sid = endpoint[0], endpoint[1]
    c = client.hub.controller(sid)
    seen = []
    real = evidence.workspace_snapshot

    def check(cwd):
        owned = getattr(c.lock, "_is_owned", lambda: False)()
        seen.append((threading.current_thread().name, owned))
        return real(cwd)
    monkeypatch.setattr(evidence, "workspace_snapshot", check)
    review_receipt(endpoint)
    assert seen, "no background capture ran"
    assert all(name.startswith("freehand-dg-workspace-") and not owned for name, owned in seen), seen


DELAY_STATUS_FOR_SEAL = r"""
window.dgHoldSeal = null; window.dgHeld = [];
if (!window.dgOrigFetch2) {
  window.dgOrigFetch2 = window.fetch;
  window.fetch = (url, init) => {
    const p = window.dgOrigFetch2(url, init);
    let body = null;
    try { body = init && init.body ? JSON.parse(init.body) : null; } catch (e) { body = null; }
    if (window.dgHoldSeal && String(url).endsWith('/api/delivery-evidence') && body && body.action === 'status'
        && body.body && body.body.seal === window.dgHoldSeal) {
      window.dgHoldSeal = null;
      return new Promise((resolve) => { window.dgHeld.push(() => resolve(p)); });
    }
    return p;
  };
}
true"""


def test_drawer_overlapping_status_after_switching_seals_cannot_replace_the_selection(endpoint, chrome_binary, tmp_path):
    import time
    project(endpoint, tmp_path)
    sid = endpoint[1]
    first = drawer_api(endpoint, sid, "seal", {"requirement": "Seal A requirement."})["receipt"]["run"]
    second = drawer_api(endpoint, sid, "seal", {"requirement": "Seal B requirement."})["receipt"]["run"]
    page = open_page(endpoint, chrome_binary, sid)
    try:
        click_view(page, first)
        page.wait_for("(" + shown_seal_expr() + ") === " + json.dumps(first))
        page.eval(DELAY_STATUS_FOR_SEAL)
        # a status refresh for seal A is held back
        page.eval("window.dgHoldSeal = " + json.dumps(first) + "; true")
        click_text(page, "↻ Check current state")
        page.wait_for("window.dgHeld.length === 1")
        # meanwhile the user selects seal B in the same conversation
        click_view(page, second)
        page.wait_for("(" + shown_seal_expr() + ") === " + json.dumps(second))
        page.eval("window.dgHeld.splice(0).forEach((f) => f()); true")   # A's delayed status arrives now
        time.sleep(1.5)
        assert shown_seal(page) == second, "a delayed status for the previously selected seal replaced the selection"
        assert "Seal B requirement." in panel_text(page) and "Seal A requirement." not in panel_text(page)
    finally:
        page.close()


def test_drawer_unsealed_older_review_shows_no_seal_and_preselects_that_review(endpoint, chrome_binary, tmp_path):
    project(endpoint, tmp_path)
    sid = endpoint[1]
    older = review_receipt(endpoint)
    later = drawer_api(endpoint, sid, "seal", {"requirement": "Later unrelated seal."})["receipt"]["run"]
    page = open_page(endpoint, chrome_binary, sid)
    try:
        click_view(page, older["run"])
        page.wait_for("Boolean(document.querySelector('#dg-evidence-panel .dg-ev-no-seal'))")
        text = panel_text(page)
        assert "No seal for this review" in text
        assert "Later unrelated seal." not in text
        assert shown_seal(page) is None and later
        selected = page.eval("document.querySelector('#dg-evidence-panel .dg-ev-form select')?.value")
        assert selected == older["run"], selected
    finally:
        page.close()


# ---- fourth review: a delayed capture is never verified review-time state -------------------------------------------

def test_deferred_captures_observing_b_after_review_a_completed_are_unverified(endpoint, tmp_path, monkeypatch):
    """Review A completes while both background captures are still waiting; the project changes to B; both captures
    are then released and observe B. Sealing the old Review A must not bind B as review-time state."""
    import threading
    import time
    from freehand import delivery_guard_evidence as evidence
    from repl_driver import wait_until
    client, sid, send = endpoint[0], endpoint[1], endpoint[2]
    root = project(endpoint, tmp_path)
    gate = threading.Event()
    real = evidence.workspace_snapshot

    def deferred(cwd):
        if threading.current_thread().name.startswith("freehand-dg-workspace-"):
            gate.wait(60)                   # both background captures wait until the test releases them
        return real(cwd)
    monkeypatch.setattr(evidence, "workspace_snapshot", deferred)
    try:
        assert send(REVIEW)[0] == 200
        receipt = terminal(client, sid, "FINISHED")          # Review A completes
        wait_until(lambda: not client.hub.controller(sid).busy, what="review idle")
        endpoint[3].requests.clear()
        reviews = [r for r in all_receipts(client, sid) if isinstance(r.get("review"), dict)
                   and not isinstance(r.get("evidence"), dict)]
        review = reviews[-1]
        folder = client.hub.controller(sid).dir / "delivery-guard-evidence"
        assert not list(folder.glob(f"workspace-{review['run']}-*.json")) if folder.exists() else True
        timing = review["review"]["capture_timing"]
        assert timing["start_capture_complete_before_dispatch"] is False, timing
        assert isinstance(timing["dispatched_monotonic_ns"], int)
        assert timing["completed_monotonic_ns"] >= timing["dispatched_monotonic_ns"]
        assert review["review"]["input_sha256"] == hashlib.sha256(
            REVIEW.split("\n", 1)[1].encode("utf-8")).hexdigest()

        (root / "src" / "billing.py").write_text("def total():\n    return 99.9\n")   # A -> B
        gate.set()                                          # both captures now observe B
        deadline = time.time() + 20
        while len(captures(client, sid, review["run"])) < 2 and time.time() < deadline:
            time.sleep(0.05)
        got = captures(client, sid, review["run"])
        assert set(got) == {"snapshot", "snapshot_end"}, got
        b_files = got["snapshot"]["files_sha256"]
        assert b_files and got["snapshot_end"]["files_sha256"] == b_files

        sealed = run(endpoint, "seal", {"review": review["run"], "files": ["src/billing.py"]})
        e = sealed["evidence"]
        b = e["review_binding"]
        assert b["status"] == "unverified", b
        assert b["status"] != "matches_review"
        assert b["start_capture_before_dispatch"] is False
        assert e["incomplete"]["incomplete"] is True
        assert any("before the review was dispatched" in x for x in b["incomplete_reasons"]), b
        # The exact submitted text stays independently bound.
        assert e["review"]["review_input_sha256"] == review["review"]["input_sha256"]
        status = run(endpoint, "status", {})
        assert status["evidence"]["incomplete"]["incomplete"] is True
        assert "matches the current" not in status["reason"]
        refused = run(endpoint, "approve", {"decision": "approved"})
        assert refused["outcome"] == "HOLD" and "incomplete" in refused["reason"], refused
        assert run(endpoint, "status", {})["evidence"]["human_approval"]["state"] == "pending"
        text = preview_markdown(endpoint)
        assert "Review binding: **unverified**" in text and "Review binding: **matches_review**" not in text
    finally:
        gate.set()


def test_workspace_capture_rejects_mixed_git_and_file_state(endpoint, tmp_path, monkeypatch):
    """A post-Git-read edit must invalidate the capture; never seal it as a coherent observation."""
    root = project(endpoint, tmp_path)
    billing = root / "src" / "billing.py"
    billing.write_text("def total():\n    return 105.3 + 42\n", encoding="utf-8")
    baseline = ev.workspace_snapshot(root)
    assert not baseline.get("incomplete") and baseline["files_sha256"]
    repository = ev.repository
    invoked = False

    def changed_after_read(cwd):
        nonlocal invoked
        result = repository(cwd)
        if not invoked:
            invoked = True
            billing.write_text("def total():\n    return 105.3\n", encoding="utf-8")
        return result

    monkeypatch.setattr(ev, "repository", changed_after_read)
    mixed = ev.workspace_snapshot(root)
    assert invoked and mixed["changes_sha256"] == baseline["changes_sha256"]
    assert mixed["files_sha256"] is None
    assert "project Git state changed during workspace capture" in mixed["incomplete"]
