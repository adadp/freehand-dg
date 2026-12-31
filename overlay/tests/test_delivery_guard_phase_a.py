# SPDX-FileCopyrightText: 2026 ADADP AI LTD
# SPDX-License-Identifier: MIT
"""Phase A synthetic qualification on the real typed and drawer entry points."""
import hashlib
import json
import threading
import time

import pytest
from freehand import delivery_guard_evidence as ev, delivery_guard_web as web
from test_delivery_guard_evidence import (
    endpoint as dg_endpoint, REVIEW, all_receipts, captures, git, project, run, terminal,
)
from repl_driver import wait_until

endpoint = dg_endpoint


def actual_review(ep, command=REVIEW):
    client, sid, send, provider, _, _ = ep
    assert send(command)[0] == 200
    terminal(client, sid, "FINISHED")
    wait_until(lambda: not client.hub.controller(sid).busy, what="idle")
    review = next(r for r in reversed(all_receipts(client, sid)) if isinstance(r.get("review"), dict)
                  and not r.get("evidence"))
    assert len(provider.requests) == 1
    provider.requests.clear()
    return review


def drawer(ep, action, body):
    c, sid = ep[:2]
    status, res = c.request("/api/delivery-evidence", {"session": sid, "action": action, "body": body},
                            headers={"Origin": c.base, "Sec-Fetch-Site": "same-origin"})
    return status, res


def journal_edit(ep, run_id, change):
    c, sid = ep[:2]
    target = c.hub.controller(sid).dir / "log" / "journal.jsonl"
    rows = [json.loads(line) for line in target.read_text("utf-8").splitlines()]
    chosen = [row["receipt"] for row in rows if row.get("receipt", {}).get("run") == run_id]
    assert len(chosen) == 1
    change(chosen[0])
    target.write_text("\n".join(json.dumps(row) for row in rows) + "\n", encoding="utf-8")


@pytest.mark.parametrize("count", [10, 130, 1026])
def test_natural_first_attempt_immediate_seal_and_durable_decision(endpoint, tmp_path, count, monkeypatch):
    # This is a source pilot, not the original packaged benchmark or its result denominator.
    c, sid, _, _, _, _ = endpoint
    root = tmp_path / "workspace"
    root.mkdir()
    (root / "billing.py").write_bytes(b"def total(subtotal, tax):\n    return subtotal\n")
    (root / ".gitignore").write_bytes(b"ignored.txt\n")
    for i in range(count - 2):
        (root / f"fixture-{i:04}.txt").write_text(f"synthetic file {i}\n", encoding="utf-8")
    git(root, "init", "-q")
    git(root, "-c", "user.name=t", "-c", "user.email=t@example.com", "add", ".")
    git(root, "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", "init")
    (root / "billing.py").write_bytes(b"def total(subtotal, tax):\n    return subtotal + tax\n")
    from freehand import session
    session.set_trust(root, True)
    status, created = c.request("/api/sessions", {"cwd": str(root)})
    assert status == 200, created
    sid = created["id"]
    controller = c.hub.controller(sid)
    assert controller.cwd == root

    def send(text, **kw):
        return c.request(f"/api/sessions/{sid}/message", {"text": text, "dg_composer": text, **kw},
                         headers={"Origin": c.base, "Sec-Fetch-Site": "same-origin"})

    endpoint = (c, sid, send, *endpoint[3:])
    seen = {}
    real_save = ev.save_capture

    def observe(directory, rid, phase, snap, **kw):
        result = real_save(directory, rid, phase, snap, **kw)
        seen[phase] = {"publication": result["published_monotonic_ns"],
                       "started": snap.get("observation_start_ns"), "ended": snap.get("observation_end_ns")}
        return result

    monkeypatch.setattr(ev, "save_capture", observe)
    command = REVIEW.replace("wall=5s", "wall=10s")
    review = actual_review(endpoint, command)
    t = time.monotonic_ns()
    # No waits for sidecars, and no artificial delay to transport.
    status, result = drawer(endpoint, "seal", {"review": review["run"], "files": ["billing.py"]})
    assert status == 200, result
    seal = result["receipt"]
    seal_elapsed_ms = (time.monotonic_ns() - t) / 1_000_000
    binding = seal["evidence"]["review_binding"]
    assert binding["status"] == "matches_review", binding
    assert binding["start_capture_before_dispatch"]
    assert seal["evidence"]["review"]["outbound_user_sha256"] == hashlib.sha256(
        command.split("\n", 1)[1].encode()).hexdigest()
    assert run(endpoint, "approve", {"seal": seal["run"], "decision": "approved"})["outcome"] == "FINISHED"
    controller.closed = True
    with c.hub.lock:
        assert c.hub.controllers.pop(sid) is controller
    assert c.request(f"/api/sessions/{sid}")[0] == 200
    reopened = c.hub.controller(sid)
    assert reopened is not controller and reopened.cwd == root
    got = run(endpoint, "status", {"seal": seal["run"]})["evidence"]
    assert got["human_approval"]["state"] == "approved" and not got["incomplete"]["incomplete"]
    # Persisted journal readback through a fresh controller; no synthetic state injection.
    stored = ev.evidence_receipts(controller.dir)
    approved = [r for r in stored if r["evidence"].get("seal") == seal["run"]
                and r["evidence"].get("action") == "approve" and r["outcome"] == "FINISHED"]
    assert len(approved) == 1 and approved[0]["evidence"]["human_approval"]["state"] == "approved"
    timing = review["review"]["capture_timing"]
    assert timing["start_capture_publication_monotonic_ns"] <= timing["dispatched_monotonic_ns"]
    assert timing["dispatched_monotonic_ns"] <= timing["completed_monotonic_ns"] < timing["deadline_monotonic_ns"]
    print("PHASE_A_PILOT", json.dumps({"files": count, "review": review["run"], "seal": seal["run"],
          "opening_ms": (seen["start"]["publication"] - seen["start"]["started"]) / 1e6,
          "end_ms": (seen["end"]["publication"] - seen["end"]["started"]) / 1e6,
          "provider_ms": (timing["completed_monotonic_ns"] - timing["dispatched_monotonic_ns"]) / 1e6,
          "seal_ms": seal_elapsed_ms}), flush=True)


@pytest.mark.parametrize("mutation", ["advice", "timeout", "cancelled", "error", "zero_dispatch", "wrong_outbound",
                                       "missing_clock", "wrong_project", "missing_model_flag", "wrong_input",
                                       "wrong_binding", "duplicate_receipt"])
def test_revalidate_persisted_proof_before_positive_decision(endpoint, tmp_path, mutation):
    project(endpoint, tmp_path)
    review = actual_review(endpoint)
    seal = run(endpoint, "seal", {"review": review["run"]})
    assert seal["evidence"]["review_binding"]["status"] == "matches_review"

    def change(r):
        if mutation == "advice":
            r["mode"] = "advice"
        elif mutation in ("timeout", "cancelled", "error"):
            r["outcome"] = mutation.upper()
        elif mutation == "zero_dispatch":
            r["calls_dispatched"] = 0
        elif mutation == "wrong_outbound":
            r["review"]["capture_timing"]["outbound_user_sha256"] = "a" * 64
        elif mutation == "missing_clock":
            r["review"]["capture_timing"].pop("clock")
        elif mutation == "wrong_project":
            r["review"]["capture_timing"]["project_sha256"] = "a" * 64
        elif mutation == "wrong_input":
            r["review"]["input"] = "another review"
        elif mutation == "missing_model_flag":
            r["evidence"]["review"].pop("model_reviewed")
        elif mutation == "wrong_binding":
            r["evidence"]["review_binding"]["seal_time"]["files_sha256"] = "a" * 64

    if mutation == "duplicate_receipt":
        c, sid = endpoint[:2]
        journal = c.hub.controller(sid).dir / "log" / "journal.jsonl"
        original = journal.read_text("utf-8")
        recorded = next(line for line in original.splitlines() if json.loads(line).get("receipt", {}).get("run")
                        == review["run"])
        journal.write_text(original + recorded + "\n", encoding="utf-8")
    else:
        journal_edit(endpoint, seal["run"] if mutation in ("missing_model_flag", "wrong_binding")
                     else review["run"], change)
    status, result = drawer(endpoint, "approve", {"seal": seal["run"], "decision": "approved"})
    assert status == 200 and result["receipt"]["outcome"] == "HOLD", result
    assert result["receipt"]["evidence"]["human_approval"]["state"] == "pending"
    rejected = run(endpoint, "approve", {"seal": seal["run"], "decision": "rejected"})
    assert rejected["outcome"] == "FINISHED" and rejected["evidence"]["human_approval"]["state"] == "rejected"


def test_actual_advice_receipt_not_eligible_even_though_request_mode_review(endpoint, tmp_path):
    project(endpoint, tmp_path)
    review = actual_review(endpoint, "/adadp-delivery-guard Review this text.")
    assert review["mode"] == "advice"
    seal = run(endpoint, "seal", {"review": review["run"]})
    assert not seal["evidence"]["review"]["model_reviewed"]
    assert run(endpoint, "approve", {"seal": seal["run"], "decision": "approved"})["outcome"] == "HOLD"


@pytest.mark.parametrize("change", ["edit", "add", "delete"])
@pytest.mark.parametrize("is_git", [False, True])
def test_unlisted_postseal_change_rejected(endpoint, tmp_path, change, is_git):
    controller = endpoint[0].hub.controller(endpoint[1])
    if is_git:
        root = project(endpoint, tmp_path)
    else:
        root = tmp_path / "plain"
        root.mkdir()
        controller.cwd = root
        (root / "billing.py").write_text("def total(): return 42\n", encoding="utf-8")
    other = root / "unlisted.txt"
    other.write_text("a", encoding="utf-8")
    review = actual_review(endpoint)
    seal = run(endpoint, "seal", {"review": review["run"]})
    assert seal["evidence"]["review_binding"]["status"] == "matches_review"
    if change == "edit":
        other.write_text("b", encoding="utf-8")
    elif change == "add":
        (root / "added.txt").write_text("new", encoding="utf-8")
    else:
        other.unlink()
    refused = run(endpoint, "approve", {"seal": seal["run"], "decision": "approved"})
    assert refused["outcome"] == "HOLD" and refused["evidence"]["stale"]["stale"], refused


def test_unknown_digest_not_proven_difference():
    common = {"git_available": False, "files": {}, "root_sha256": "a" * 64}
    assert ev.compare_snapshots({**common, "files_sha256": None, "incomplete": ["unavailable"]},
                                {**common, "files_sha256": "b" * 64}) == []
    assert ev.compare_snapshots({**common, "files_sha256": "a" * 64},
                                {**common, "files_sha256": "b" * 64})


def test_non_git_walk_error_and_bounds_are_incomplete(tmp_path, monkeypatch):
    root = tmp_path / "plain"
    root.mkdir()
    (root / "f.txt").write_text("one", encoding="utf-8")
    (root / "g.txt").write_text("two", encoding="utf-8")
    real_walk = ev.os.walk

    def inaccessible(path, *args, onerror=None, **kwargs):
        assert onerror
        onerror(PermissionError("synthetic inaccessible subtree"))
        yield from real_walk(path, *args, onerror=onerror, **kwargs)

    with monkeypatch.context() as m:
        m.setattr(ev.os, "walk", inaccessible)
        snap = ev.workspace_snapshot(root)
        assert snap["files_sha256"] is None and "project directory could not be read" in snap["incomplete"]
    with monkeypatch.context() as m:
        m.setattr(ev, "MAX_SNAPSHOT_FILES", 1)
        snap = ev.workspace_snapshot(root)
        assert snap["files_sha256"] is None and snap["incomplete"]
    with monkeypatch.context() as m:
        m.setattr(ev, "MAX_SNAPSHOT_BYTES", 2)
        snap = ev.workspace_snapshot(root)
        assert snap["files_sha256"] is None and snap["incomplete"]


def test_end_wait_shared_coordinator_duplicate_stop_and_late_end(endpoint, tmp_path, monkeypatch):
    project(endpoint, tmp_path)
    c, sid, send, _, _, _ = endpoint
    controller = c.hub.controller(sid)
    end_entered, release_end = threading.Event(), threading.Event()
    real = ev.workspace_snapshot

    def stalled(cwd):
        if threading.current_thread().name == "freehand-dg-workspace-end":
            end_entered.set()
            assert release_end.wait(15)
        return real(cwd)

    monkeypatch.setattr(ev, "workspace_snapshot", stalled)
    review = actual_review(endpoint)
    assert end_entered.wait(2)
    out = []
    body = {"review": review["run"]}
    try:
        worker = threading.Thread(target=lambda: out.append(drawer(endpoint, "seal", body)), daemon=True)
        worker.start()
        wait_until(lambda: controller.dg_evidence_pending is not None, what="shared seal pending")
        # Controller lock is free and the typed route cannot enqueue a duplicate.
        acquired = controller.lock.acquire(timeout=0.25)
        assert acquired
        controller.lock.release()
        status, _ = send("/adadp-delivery-guard DG/1 evidence=seal\n" + json.dumps(body))
        assert status == 409
        controller.interrupt()
        worker.join(3)
        assert not worker.is_alive() and out[0][0] == 409
        assert not [r for r in ev.evidence_receipts(controller.dir) if r["evidence"]["action"] == "seal"]
    finally:
        release_end.set()
    wait_until(lambda: len(captures(c, sid, review["run"])) == 2, what="late end")
    # New explicit request can use the original timely opening plus verified end.
    assert run(endpoint, "seal", body)["evidence"]["review_binding"]["status"] == "matches_review"


def test_pending_end_completes_in_original_seal_request(endpoint, tmp_path, monkeypatch):
    project(endpoint, tmp_path)
    c, sid = endpoint[:2]
    controller = c.hub.controller(sid)
    gate = threading.Event()
    real = ev.workspace_snapshot

    def stalled(cwd):
        if threading.current_thread().name == "freehand-dg-workspace-end":
            assert gate.wait(10)
        return real(cwd)

    monkeypatch.setattr(ev, "workspace_snapshot", stalled)
    review = actual_review(endpoint)
    out = []
    t = threading.Thread(target=lambda: out.append(drawer(endpoint, "seal", {"review": review["run"]})), daemon=True)
    try:
        t.start()
        wait_until(lambda: controller.dg_evidence_pending is not None, what="pending end")
    finally:
        gate.set()
    t.join(8)
    assert not t.is_alive() and out[0][0] == 200
    seal = out[0][1]["receipt"]
    assert seal["evidence"]["review_binding"]["status"] == "matches_review", seal
    assert run(endpoint, "approve", {"seal": seal["run"], "decision": "approved"})["outcome"] == "FINISHED"


def test_observed_a_b_a_is_refused(endpoint, tmp_path, monkeypatch):
    root = project(endpoint, tmp_path)
    billing = root / "src" / "billing.py"
    initial = billing.read_bytes()
    real = ev.workspace_snapshot

    def capture_b(cwd):
        if threading.current_thread().name == "freehand-dg-workspace-end":
            billing.write_bytes(b"def total(): return 99\n")
            snap = real(cwd)
            billing.write_bytes(initial)
            return snap
        return real(cwd)

    monkeypatch.setattr(ev, "workspace_snapshot", capture_b)
    review = actual_review(endpoint)
    seal = run(endpoint, "seal", {"review": review["run"]})
    binding = seal["evidence"]["review_binding"]
    assert binding["status"] == "diverged_from_review", binding
    assert binding["review_time"]["files_sha256"] == binding["seal_time"]["files_sha256"]
    assert binding["review_end"]["files_sha256"] != binding["seal_time"]["files_sha256"]
    refused = run(endpoint, "approve", {"seal": seal["run"], "decision": "approved"})
    assert refused["outcome"] == "HOLD" and refused["evidence"]["stale"]["diverged_from_review"]
def test_stop_while_opening_waits_prevents_any_dispatch(endpoint, tmp_path, monkeypatch):
    project(endpoint, tmp_path)
    c, sid, send, provider, _, _ = endpoint
    controller = c.hub.controller(sid)
    opening, release = threading.Event(), threading.Event()
    real = ev.workspace_snapshot

    def stalled(cwd):
        if threading.current_thread().name == "freehand-dg-workspace-start":
            opening.set()
            assert release.wait(15)
        return real(cwd)

    monkeypatch.setattr(ev, "workspace_snapshot", stalled)
    try:
        command = REVIEW.replace("wall=5s", "wall=10s")
        assert send(command)[0] == 200
        assert opening.wait(2)
        t = time.monotonic()
        controller.interrupt()
        receipt = terminal(c, sid, "CANCELLED")
        assert time.monotonic() - t < 2
        assert receipt["calls_dispatched"] == receipt["calls_reserved"] == 0
        wait_until(lambda: not controller.busy, what="cancelled review idle")
        assert not provider.requests
    finally:
        release.set()
    def diagnostic_captures_ready():
        # Windows can briefly deny the observer's read as the atomic publish finalizes.
        # Wait for both complete JSON sidecars, without changing Stop or approval assertions.
        try:
            return len(captures(c, sid, receipt["run"])) == 2
        except PermissionError:
            return False
    wait_until(diagnostic_captures_ready, what="diagnostic captures")
    seal = run(endpoint, "seal", {"review": receipt["run"]})
    assert seal["evidence"]["review_binding"]["status"] == "unverified"
    assert run(endpoint, "approve", {"seal": seal["run"], "decision": "approved"})["outcome"] == "HOLD"


def test_end_wait_expires_and_first_seal_is_immutable(endpoint, tmp_path, monkeypatch):
    project(endpoint, tmp_path)
    c, sid = endpoint[:2]
    controller = c.hub.controller(sid)
    gate = threading.Event()
    real = ev.workspace_snapshot

    def stalled(cwd):
        if threading.current_thread().name == "freehand-dg-workspace-end":
            assert gate.wait(10)
        return real(cwd)

    monkeypatch.setattr(ev, "workspace_snapshot", stalled)
    monkeypatch.setattr(web, "SEAL_END_WAIT_S", 0.05)  # controlled expiry, not a production timing result
    review = actual_review(endpoint)
    try:
        first = run(endpoint, "seal", {"review": review["run"]})
        assert first["evidence"]["review_binding"]["status"] == "unverified"
        assert run(endpoint, "approve", {"seal": first["run"], "decision": "approved"})["outcome"] == "HOLD"
    finally:
        gate.set()
    wait_until(lambda: len(captures(c, sid, review["run"])) == 2, what="end capture eventual")
    exact = next(r for r in ev.evidence_receipts(controller.dir) if r["run"] == first["run"])
    assert exact == first
    assert run(endpoint, "approve", {"seal": first["run"], "decision": "approved"})["outcome"] == "HOLD"
    second = run(endpoint, "seal", {"review": review["run"]})
    assert second["run"] != first["run"] and second["evidence"]["review_binding"]["status"] == "matches_review"
    assert run(endpoint, "approve", {"seal": second["run"], "decision": "approved"})["outcome"] == "FINISHED"


def test_pending_seal_rejects_project_switch(endpoint, tmp_path, monkeypatch):
    root = project(endpoint, tmp_path)
    c, sid = endpoint[:2]
    controller = c.hub.controller(sid)
    gate = threading.Event()
    real = ev.workspace_snapshot

    def stalled(cwd):
        if threading.current_thread().name == "freehand-dg-workspace-end":
            assert gate.wait(10)
        return real(cwd)

    monkeypatch.setattr(ev, "workspace_snapshot", stalled)
    review = actual_review(endpoint)
    out = []
    t = threading.Thread(target=lambda: out.append(drawer(endpoint, "seal", {"review": review["run"]})), daemon=True)
    new_root = tmp_path / "other"
    new_root.mkdir()
    try:
        t.start()
        wait_until(lambda: controller.dg_evidence_pending is not None, what="pending end")
        with controller.lock:
            controller.cwd = new_root
        t.join(3)
        assert not t.is_alive() and out[0][0] == 409
        assert not ev.evidence_receipts(controller.dir)
    finally:
        with controller.lock:
            controller.cwd = root
        gate.set()


def test_failed_provider_after_dispatch_not_approvable(endpoint, tmp_path):
    project(endpoint, tmp_path)
    c, sid, send, provider, _, _ = endpoint
    provider.script = provider.script[1:]  # scripted forbidden tool yields actual host HOLD
    assert send(REVIEW)[0] == 200
    failed = terminal(c, sid, "HOLD")
    assert failed["calls_dispatched"] == 1
    wait_until(lambda: not c.hub.controller(sid).busy, what="idle")
    provider.requests.clear()
    wait_until(lambda: len(captures(c, sid, failed["run"])) == 2, what="both captures")
    seal = run(endpoint, "seal", {"review": failed["run"]})
    assert seal["evidence"]["review_binding"]["status"] == "unverified"
    assert not seal["evidence"]["review"]["model_reviewed"]
    assert run(endpoint, "approve", {"seal": seal["run"], "decision": "approved"})["outcome"] == "HOLD"

@pytest.mark.skipif(__import__("os").name != "nt", reason="Windows bounded reader optimization")
def test_parallel_reader_exact_inventory_digest_and_ignored_exclusion(tmp_path, monkeypatch):
    root = tmp_path / "parallel"
    root.mkdir()
    (root / ".gitignore").write_text("ignored.txt\n", encoding="utf-8")
    for i in range(12):
        (root / f"file-{i}.txt").write_text(f"synthetic {i}", encoding="utf-8")
    git(root, "init", "-q")
    git(root, "-c", "user.name=t", "-c", "user.email=t@example.com", "add", ".")
    git(root, "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", "init")
    (root / "file-0.txt").write_text("modified", encoding="utf-8")
    (root / "file-1.txt").unlink()
    (root / "untracked.txt").write_text("untracked", encoding="utf-8")
    (root / "ignored.txt").write_text("ignore marker", encoding="utf-8")
    monkeypatch.setattr(ev, "PARALLEL_MIN_FILES", 10000)
    serial = ev.workspace_snapshot(root)
    monkeypatch.setattr(ev, "PARALLEL_MIN_FILES", 1)
    parallel = ev.workspace_snapshot(root)
    for k in ("files", "files_sha256", "changes_sha256", "commit", "files_count"):
        assert serial[k] == parallel[k], k
    assert ev.complete_snapshot(serial) and ev.complete_snapshot(parallel)
    assert "ignored.txt" not in parallel["files"] and parallel["files"]["file-1.txt"] == "missing"


@pytest.mark.skipif(__import__("os").name != "nt", reason="Windows bounded reader optimization")
def test_parallel_snapshot_byte_budget_is_shared_and_read_failure_incomplete(tmp_path, monkeypatch):
    from pathlib import Path
    root = tmp_path / "parallel-budget"
    root.mkdir()
    for i in range(12):
        (root / f"file-{i}.txt").write_bytes(b"0123456789")
    git(root, "init", "-q")
    git(root, "-c", "user.name=t", "-c", "user.email=t@example.com", "add", ".")
    git(root, "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", "init")
    monkeypatch.setattr(ev, "PARALLEL_MIN_FILES", 1)
    real_open = Path.open
    reads = []
    lock = threading.Lock()

    def count(path, *args, **kwargs):
        if path.parent == root and path.name.startswith("file-") and args and args[0] == "rb":
            with lock:
                reads.append(path.stat().st_size)
        return real_open(path, *args, **kwargs)

    with monkeypatch.context() as m:
        m.setattr(ev, "MAX_SNAPSHOT_BYTES", 35)
        m.setattr(Path, "open", count)
        snap = ev.workspace_snapshot(root)
        assert snap["files_sha256"] is None and snap["incomplete"]
        assert sum(reads) <= 35
        assert len(reads) == 3

    def fail(path, *args, **kwargs):
        if path.parent == root and path.name == "file-0.txt" and args and args[0] == "rb":
            raise PermissionError("synthetic inaccessible leaf")
        return real_open(path, *args, **kwargs)

    with monkeypatch.context() as m:
        m.setattr(Path, "open", fail)
        snap = ev.workspace_snapshot(root)
        assert snap["files_sha256"] is None and any("file-0.txt" in reason for reason in snap["incomplete"])

@pytest.mark.skipif(__import__("os").name != "nt", reason="Windows bounded reader optimization")
def test_parallel_mixed_state_capture_cannot_be_verified(tmp_path, monkeypatch):
    from pathlib import Path
    root = tmp_path / "parallel-mixed"
    root.mkdir()
    for i in range(12):
        (root / f"file-{i}.txt").write_bytes(b"original")
    git(root, "init", "-q")
    git(root, "-c", "user.name=t", "-c", "user.email=t@example.com", "add", ".")
    git(root, "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", "init")
    baseline = ev.workspace_snapshot(root)
    monkeypatch.setattr(ev, "PARALLEL_MIN_FILES", 1)
    real_open = Path.open
    changed = threading.Event()

    def mutate(path, *args, **kwargs):
        if path == root / "file-1.txt" and args and args[0] == "rb" and not changed.is_set():
            path.write_bytes(b"changed during the read")
            changed.set()
        return real_open(path, *args, **kwargs)

    monkeypatch.setattr(Path, "open", mutate)
    snap = ev.workspace_snapshot(root)
    assert changed.is_set()
    assert snap["files_sha256"] is None and snap["incomplete"]
    assert snap["changes_sha256"] == baseline["changes_sha256"]
    assert "project Git state changed during workspace capture" in snap["incomplete"]


def test_old_selected_review_is_not_replaced_with_recent_receipt(endpoint, tmp_path):
    project(endpoint, tmp_path)
    c, sid = endpoint[:2]
    review = actual_review(endpoint)
    wait_until(lambda: len(captures(c, sid, review["run"])) == 2, what="actual end publication")
    # Synthetic historical receipts are not evidence for the original review. Give them distinct IDs.
    controller = c.hub.controller(sid)
    path = controller.dir / "log" / "journal.jsonl"
    import uuid
    with path.open("a", encoding="utf-8") as stream:
        for _ in range(21):
            fake = {**review, "mode": "advice", "run": uuid.uuid4().hex}
            stream.write(json.dumps({"kind": "delivery_guard_receipt", "source": "freehand-host",
                                     "receipt": fake}) + "\n")
    choices = run(endpoint, "status")["evidence"]["reviews"]
    assert len(choices) == 20 and review["run"] not in [r["run"] for r in choices]
    seal = run(endpoint, "seal", {"review": review["run"]})
    assert seal["evidence"]["review"]["receipt_id"] == review["run"]
    assert seal["evidence"]["review_binding"]["status"] == "matches_review"
    first = run(endpoint, "approve", {"seal": seal["run"], "decision": "approved"})
    assert first["outcome"] == "FINISHED"
    duplicate = run(endpoint, "approve", {"seal": seal["run"], "decision": "approved"})
    assert duplicate["outcome"] == "HOLD" and duplicate["evidence"]["human_approval"]["run"] == first["run"]
    accepted = [r for r in ev.evidence_receipts(controller.dir) if r["evidence"].get("action") == "approve"
                and r["outcome"] == "FINISHED" and r["evidence"].get("seal") == seal["run"]]
    assert len(accepted) == 1

def test_outbound_user_text_changed_before_transport_blocks_call(endpoint, tmp_path, monkeypatch):
    project(endpoint, tmp_path)
    c, sid, send, provider, _, _ = endpoint
    real = web.ReviewTransport.provider.body

    def wrong(agent, plan):
        body = real(agent, plan)
        user = next(item for item in body["input"] if item["role"] == "user")
        user["content"][0]["text"] = "synthetic substituted input"
        return body

    monkeypatch.setattr(web.ReviewTransport.provider, "body", wrong)
    assert send(REVIEW)[0] == 200
    refused = terminal(c, sid, "HOLD")
    assert refused["calls_dispatched"] == refused["calls_reserved"] == 0
    assert not provider.requests


def test_only_head_changes_are_revision_divergence_not_reviewed_file_change(endpoint, tmp_path):
    root = project(endpoint, tmp_path)
    review = actual_review(endpoint)
    seal = run(endpoint, "seal", {"review": review["run"]})
    assert seal["evidence"]["review_binding"]["status"] == "matches_review"
    git(root, "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "--allow-empty", "-qm", "revision")
    refused = run(endpoint, "approve", {"seal": seal["run"], "decision": "approved"})
    assert refused["outcome"] == "HOLD"
    reasons = refused["evidence"]["stale"]["reasons"]
    assert any("Git HEAD changed" in x for x in reasons) and not any("Project files differ" in x for x in reasons)

def test_export_distinguishes_actual_input_from_sealed_file_fingerprint(endpoint, tmp_path):
    project(endpoint, tmp_path)
    review = actual_review(endpoint)
    seal = run(endpoint, "seal", {"review": review["run"], "files": ["src/billing.py"]})
    assert seal["evidence"]["review_binding"]["status"] == "matches_review"
    status, report = drawer(endpoint, "export", {"seal": seal["run"], "preview": True})
    assert status == 200, report
    text = report["markdown"]
    assert "| sealed content |" in text and "| reviewed content |" not in text
    assert "File entries are host fingerprints at sealing, not proof of files inspected by the model." in text
    assert seal["evidence"]["fingerprints"]["review_binding"] in text
    assert seal["evidence"]["review"]["outbound_user_sha256"] in text
