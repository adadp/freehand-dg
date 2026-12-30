"""File-capable rewind must not cross an unrecorded boundary, even after reopening."""
import copy
import json
import threading
import time
from types import SimpleNamespace

import pytest

from freehand import export, session, snapshots, ui
from fakes import FakeResponses, call, say
from repl_driver import wait_until
from test_rewind_preview import conversation, finish, message, preview
from test_server import project as project_fixture

project = project_fixture
MARKER = b"DG_R3A_SYNTHETIC_IGNORED_NOT_REAL"


def persisted(c):
    paths = ("messages.json", "snapshots.json", "snapshot-consumption.json", "transcript.json",
             ".state/transcript.last_good.json", "log/journal.jsonl")
    return {
        "disk": {p: (c.dir / p).read_bytes() if (c.dir / p).exists() else None for p in paths},
        "messages": copy.deepcopy(c.messages()), "entries": copy.deepcopy(c.snaps.entries()),
        "items": copy.deepcopy(c.agent.items), "asked": copy.deepcopy(c.asked()),
        "workspace": {p.name: p.read_bytes() for p in c.cwd.iterdir() if p.is_file()},
        "overwritten": copy.deepcopy(c.snaps.overwritten), "recoveries": copy.deepcopy(c._file_reverts),
    }


def refuse(project, c, n, reason):
    at = f"/api/sessions/{c.dir.name}"
    before = persisted(c)
    status, data = project.request(at + f"/rewind-preview?n={n}")
    assert status == 200 and not data["files"] and reason in data["off"], data
    assert persisted(c) == before
    for what in ("code", "both"):
        for force in (False, True):
            status, data = project.request(at + "/rewind", {"n": n, "what": what, "force": force})
            assert status == 409 and data["code"] == "refused" and reason in data["error"], data
            assert persisted(c) == before


def reopen(project, c):
    saved = persisted(c)
    sid = c.dir.name
    c.closed = True
    with project.hub.lock:
        del project.hub.controllers[sid]
    fresh = project.hub.controller(sid)
    assert fresh is not c
    assert persisted(fresh) == saved
    return fresh


@pytest.mark.parametrize("retry, legacy", [(False, False), (True, False), (False, True), (True, True)])
def test_real_timeout_recovery_rewind_and_consecutive_undo(project, monkeypatch, retry, legacy):
    # The test fixture normally raises this deadline; exercise the production Windows value here.
    monkeypatch.setattr(snapshots, "TOOL_WAIT_S", snapshots.TOOL_WAIT_BY_SYSTEM[True])
    work = project.hub.cwd
    (work / ".gitignore").write_bytes(b"ignored.out\n")
    (work / "ignored.out").write_bytes(MARKER)
    (work / "tracked.txt").write_bytes(b"original\n")
    original = {p.name: p.read_bytes() for p in work.iterdir() if p.is_file()}
    srv = FakeResponses([
        [call("bash", 1, command="printf 'prior\\n' > prior.txt")], [say("Prior.")],
        [call("bash", 2, command="printf 'timeout\\n' > timeout.txt")], [say("Timed out.")],
        [call("bash", 3, command="printf 'later\\n' > later.txt")], [say("Recovered.")],
    ])
    blocked, release, unwound = threading.Event(), threading.Event(), threading.Event()
    unpublished = []
    original_commit = snapshots.Snapshots._commit
    label = "Try again" if retry else "Forced timeout"

    def barrier(snap, message, list_left_out=False, **kwargs):
        commit = original_commit(snap, message, list_left_out=list_left_out, **kwargs)
        if list_left_out and message == "before: " + label:
            unpublished.append(commit)
            blocked.set()
            if not release.wait(40):
                raise TimeoutError("Synthetic barrier not released")
            unwound.set()
        return commit

    monkeypatch.setattr(snapshots.Snapshots, "_commit", barrier)
    session.save_setting("api_base", srv.url)
    c = conversation(project)
    at = f"/api/sessions/{c.dir.name}"
    if legacy:
        # Reproduce the exact pre-receipt entry and journal shape, not merely the missing gap event.
        init = snapshots.CheckpointGate.__init__
        def legacy_gate(self, *args):
            init(self, *args)
            self.operation = None
        monkeypatch.setattr(snapshots.CheckpointGate, "__init__", legacy_gate)
        journal = c.agent.journal

        def legacy_journal(kind, **fields):
            # The frozen R2 writer did not have this event. All other product events are real.
            if kind != "snapshot_gap":
                journal(kind, **fields)

        monkeypatch.setattr(c.agent, "journal", legacy_journal)

    def send(text):
        status, result = project.request(at + "/message", {"text": text})
        assert status == 200 and result["result"] == "started", result
        wait_until(lambda: not c.busy, timeout=35, what=text)
        c._wait_snapshot()

    try:
        send("Prior checkpoint")
        prior = persisted(c)
        assert prior["workspace"] == {**original, "prior.txt": b"prior\n"}
        assert len(prior["entries"]) == 1 and prior["entries"][0].get("end")
        if retry:
            def fail():
                raise RuntimeError("Synthetic retryable failure")
            with monkeypatch.context() as patch:
                patch.setattr(c.agent, "call_model", fail)
                send("Retryable message")
            assert c.agent.meta["status"] == "error"
            retry_rows = copy.deepcopy(c.messages())
            assert len(retry_rows) == 2 and retry_rows[-1]["commit"]
            status, result = project.request(at + "/resume", {"turn": c.agent.meta["turn"]})
        else:
            status, result = project.request(at + "/message", {"text": label})
        assert status == 200 and result["result"] == "started", result
        assert blocked.wait(20), "Actual snapshot admission barrier not reached"
        wait_until(lambda: not c.busy, timeout=35, what="actual timeout")
        assert c.snaps.disabled == snapshots.SKIPPED
        assert any(e.get("snapshot_warning") == snapshots.SKIPPED for e in c.buffer)
        gap_state = persisted(c)
        assert gap_state["workspace"] == {**prior["workspace"], "timeout.txt": b"timeout\n"}
        assert len(unpublished) == 1 and not c.snaps.has_checkpoint(unpublished[0])
        if retry:
            assert gap_state["messages"] == retry_rows
            assert any(e.get("kind") == "turn_resume" for e in export.journal(c.dir))
        else:
            assert gap_state["messages"][-1]["commit"] is None
        gaps = [e for e in export.journal(c.dir) if e.get("kind") == "snapshot_gap"]
        assert (not gaps if legacy else len(gaps) == 1 and isinstance(gaps[0]["started"], float))
        release.set()
        assert unwound.wait(20)
        # Admission is rejected even when the formerly blocked worker resumes.
        wait_until(lambda: not any(t.name == "freehand-snapshot" and t.is_alive()
                                   for t in threading.enumerate()), timeout=30, what="snapshot worker exit")
        assert not c.snaps.has_checkpoint(unpublished[0])
        status, data = project.request(at + "/undo", {})
        assert status == 409 and data["code"] == "refused" and data["error"] == snapshots.SKIPPED
        assert persisted(c) == gap_state

        send("Recovered checkpoint")
        live = persisted(c)
        assert live["workspace"] == {**gap_state["workspace"], "later.txt": b"later\n"}
        assert not c.snaps.disabled and live["entries"][-1].get("end")
        # A newer healthy checkpoint must not hide an earlier missing boundary.
        c = reopen(project, c)
        refuse(project, c, 0, "later operation has no saved file checkpoint")
        refuse(project, c, 1, "later operation has no saved file checkpoint" if retry else
               "No saved file checkpoint")
        status, data = project.request(at + "/undo", {})
        assert status == 200 and data["files"] == [{"status": "A", "path": "later.txt"}], data
        assert persisted(c)["workspace"] == gap_state["workspace"]
        c = reopen(project, c)
        refuse(project, c, 0, "later operation has no saved file checkpoint")
        before = persisted(c)
        status, data = project.request(at + "/undo", {})
        assert status == 409 and data["code"] == "refused" and "later operation has no saved file checkpoint" in data["error"]
        assert persisted(c) == before
        # Deliberate conversation-only rewind remains available and cannot erase the gap,
        # including a previously unmarked legacy operation with no remaining message row.
        status, data = project.request(at + "/rewind", {"n": 1, "what": "conversation"})
        assert status == 200 and data["conversation"] and not data["files"]
        assert persisted(c)["workspace"] == gap_state["workspace"]
        c = reopen(project, c)
        refuse(project, c, 0, "later operation has no saved file checkpoint")
        assert MARKER not in json.dumps(srv.requests).encode()
    finally:
        release.set()
        srv.close()


def test_healthy_previously_undone_later_turn_is_not_a_gap(project):
    c = conversation(project)
    first = message(c, "First")
    (c.cwd / "first.txt").write_bytes(b"first\n")
    finish(c, first)
    later = message(c, "Later")
    (c.cwd / "later.txt").write_bytes(b"later\n")
    finish(c, later)
    at = f"/api/sessions/{c.dir.name}"
    assert project.request(at + "/undo", {})[0] == 200
    c = reopen(project, c)
    assert {f["path"] for f in preview(project, c)["files"]} == {"first.txt"}
    status, data = project.request(at + "/rewind", {"n": 0, "what": "both"})
    assert status == 200 and data["files"] == 1 and data["conversation"]
    assert not (c.cwd / "first.txt").exists() and not (c.cwd / "later.txt").exists()


@pytest.mark.parametrize("missing_end", [True, False])
def test_empty_diff_eligible_or_refused_without_silent_downgrade(project, missing_end):
    c = conversation(project)
    commit = message(c, "No file changes")
    at = f"/api/sessions/{c.dir.name}"
    if missing_end:
        refuse(project, c, 0, "no recorded turn end")
    else:
        finish(c, commit)
        assert preview(project, c) == {"files": []}
        status, data = project.request(at + "/rewind", {"n": 0, "what": "both"})
        assert status == 200 and data["conversation"] and data["files"] == 0


def test_terminal_rewind_options_and_undo_refuse_intervening_gap(project):
    c = conversation(project)
    commit = message(c, "First")
    # The preview helper omits a timestamp, but the terminal renders each message's recorded age.
    earlier = c.messages()
    earlier[0]["time"] = c.snaps.entries()[0]["time"]
    c.save_messages(earlier)
    (c.cwd / "first.txt").write_bytes(b"first\n")
    finish(c, commit)
    r = {"text": "Missing", "commit": None, "items": len(c.agent.items), "time": time.time()}
    c.save_messages([*c.messages(), r])
    c.agent.items.append(c.agent.provider.user([{"type": "input_text", "text": r["text"]}]))
    c.agent.journal("user", text=r["text"])
    c.agent.save_transcript()
    (c.cwd / "missing.txt").write_bytes(b"missing\n")
    c.mine()
    prompts, notices = [], []
    def select(title, rows, **kwargs):
        prompts.append((title, rows))
        return 0 if len(prompts) == 1 else None
    terminal = SimpleNamespace(
        dir=c.dir, cwd=c.cwd, snaps=c.snaps, agent=c.agent, messages=c.messages,
        cut_point=c.cut_point, _wait_snapshot=c._wait_snapshot, say=lambda *a: notices.append(a), select=select,
    )
    before = persisted(c)
    ui.Interactive.rewind(terminal)
    assert len(prompts) == 2
    assert [row[0] for row in prompts[1][1]] == ["Restore conversation", "Never mind"]
    assert any("later operation has no saved file checkpoint" in v[0] for v in notices)
    ui.Interactive.undo(terminal)
    assert "later operation has no saved file checkpoint" in notices[-1][0]
    assert persisted(c) == before


def test_legacy_healthy_consumed_turn_with_removed_message_row(project, monkeypatch):
    init = snapshots.CheckpointGate.__init__
    def legacy_gate(self, *args):
        init(self, *args)
        self.operation = None
    monkeypatch.setattr(snapshots.CheckpointGate, "__init__", legacy_gate)
    work = project.hub.cwd
    srv = FakeResponses([
        [call("bash", 11, command="printf 'prior\\n' > prior.txt")], [say("Prior.")],
        [call("bash", 12, command="printf 'later\\n' > later.txt")], [say("Later.")],
    ])
    session.save_setting("api_base", srv.url)
    c = conversation(project)
    at = f"/api/sessions/{c.dir.name}"
    try:
        for label in ("Prior checkpoint", "Later checkpoint"):
            status, data = project.request(at + "/message", {"text": label})
            assert status == 200 and data["result"] == "started", data
            wait_until(lambda: not c.busy, timeout=35, what=label)
            c._wait_snapshot()
        assert (work / "prior.txt").read_bytes() == b"prior\n"
        assert (work / "later.txt").read_bytes() == b"later\n"
        assert project.request(at + "/undo", {})[0] == 200
        assert not (work / "later.txt").exists()
        assert project.request(at + "/rewind", {"n": 1, "what": "conversation"})[0] == 200
        c = reopen(project, c)
        assert len(c.messages()) == 1
        assert {f["path"] for f in preview(project, c)["files"]} == {"prior.txt"}
        status, data = project.request(at + "/rewind", {"n": 0, "what": "both"})
        assert status == 200 and data["conversation"] and data["files"] == 1, data
        assert not (work / "prior.txt").exists()
    finally:
        srv.close()
