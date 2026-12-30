"""R3 healthy Undo, exact consumption and interrupted publication."""
from __future__ import annotations
import copy
import errno
import json
import time
from pathlib import Path

import pytest
from freehand import export, session, snapshots
from freehand.runtime import osutil
from fakes import FakeResponses, call, say
from repl_driver import wait_until
from test_server import project as project_fixture
from test_rewind_preview import conversation, message, finish
from test_r3_rewind_coverage import persisted, reopen
from test_r3_restore_content import git, mutations, route

project = project_fixture
MARKER = b"R3-HEALTHY-SYNTHETIC-IGNORED\n"


def setup(project, monkeypatch, variants=("read", "edit")):
    monkeypatch.setattr(snapshots, "TOOL_WAIT_S", 10)
    work = project.hub.cwd
    git(work, "init", "-q", "--object-format=sha1", "-b", "main")
    for name, data in ((".gitignore", b"ignored.out\n"), ("alpha.txt", b"alpha original\n"),
                       ("beta.txt", b"beta original\n"), ("ignored.out", MARKER)):
        (work / name).write_bytes(data)
    git(work, "add", ".gitignore", "alpha.txt", "beta.txt")
    git(work, "commit", "-qm", "baseline")
    replies = [[call("bash", 1, command="printf 'alpha edited\\n' > alpha.txt")], [say("A.")]]
    if variants[0] == "read":
        replies += [[call("bash", 2, command="cat alpha.txt")], [say("B.")]]
    elif variants[0] == "text":
        replies += [[say("B text only.")]]
    else:
        raise AssertionError(variants)
    if variants[1] == "edit":
        replies += [[call("bash", 3, command="printf 'beta edited\\n' > beta.txt")], [say("C.")]]
    srv = FakeResponses(replies)
    session.save_setting("api_base", srv.url)
    c = conversation(project)
    return c, srv, persisted(c)["workspace"]


def send(project, c, label):
    status, data = route(c, project, "message", {"text": label})
    assert status == 200 and data["result"] == "started", data
    wait_until(lambda: not c.busy, timeout=35, what=label)
    c._wait_snapshot()
    assert not c.snaps.disabled
    last = c.snaps.entries()[-1]
    assert last.get("end") and last.get("operation")
    return last


@pytest.mark.parametrize("action", ["undo", "both"])
@pytest.mark.parametrize("reopened", [False, True])
@pytest.mark.parametrize("bkind", ["read", "text"])
def test_exact_healthy_abc(project, monkeypatch, action, reopened, bkind):
    c, srv, original = setup(project, monkeypatch, (bkind, "edit"))
    try:
        entries = [send(project, c, "Same label") for _ in range(3)]
        assert len({e["operation"] for e in entries}) == 3
        journal = list(export.journal(c.dir))
        assert len([e for e in journal if e["kind"] == "snapshot_closed"]) == 3
        assert {e["snapshot_operation"] for e in journal if e.get("snapshot_operation")} == {
            e["operation"] for e in entries}
        status, data = route(c, project, "rewind", {"n": 1, "what": "both"})
        assert status == 200 and data["conversation"] and data["files"] == 1, data
        assert persisted(c)["workspace"] == {**original, "alpha.txt": b"alpha edited\n"}
        state = c.snaps._consumption_state()
        assert state["pending"] is None
        assert [(e["operation"], e["commit"], e["end"]) for e in state["consumed"]] == [
            (e["operation"], e["commit"], e["end"]) for e in entries[1:]]
        assert len({e["restore"] for e in state["consumed"]}) == 1
        if reopened:
            c = reopen(project, c)
        if action == "both":
            status, data = route(c, project, "rewind", {"n": 0, "what": "both"})
            assert status == 200 and data["conversation"] and data["files"] == 1, data
        else:
            status, data = route(c, project, "undo")
            assert status == 200 and data["files"] == [{"status": "M", "path": "alpha.txt"}], data
        assert persisted(c)["workspace"] == original and not c.snaps.entries()
        c = reopen(project, c)
        assert persisted(c)["workspace"] == original
        assert MARKER not in json.dumps(srv.requests).encode()
        print("Exact A/B/C:", action, reopened, bkind, status, data)
    finally:
        srv.close()


@pytest.mark.parametrize("fault", ["missing", "mismatch", "duplicate", "discarded", "unfinished", "conversation", "missing-start"])
def test_exact_proof_failure_never_falls_back(project, monkeypatch, fault):
    c, srv, original = setup(project, monkeypatch)
    try:
        a, b, d = [send(project, c, "Repeated label") for _ in range(3)]
        if fault == "missing-start":
            journal = c.dir / "log" / "journal.jsonl"
            events = list(export.journal(c.dir))
            hits = [e for e in events if e.get("snapshot_operation") == b["operation"]]
            assert len(hits) == 1
            hits[0].pop("snapshot_operation")
            hits[0].pop("snapshot_owner")
            journal.write_text("".join(json.dumps(e) + "\n" for e in events), encoding="utf-8")
        elif fault in ("discarded", "unfinished", "conversation"):
            if fault == "discarded":
                assert c.snaps.drop(b["commit"])
            elif fault == "unfinished":
                rows = c.snaps.entries()
                rows[1].pop("end")
                c.snaps._save(rows)
            else:
                status, data = route(c, project, "rewind", {"n": 1, "what": "conversation"})
                assert status == 200 and data["conversation"] and not data["files"]
                assert not c.snaps._consumption_state()["consumed"]
                assert c.snaps.has_checkpoint(b["commit"])
                # Removing an unconsumed checkpoint later cannot masquerade as a successful restore.
                assert c.snaps.drop(b["commit"])
        else:
            assert route(c, project, "rewind", {"n": 1, "what": "both"})[0] == 200
            state = c.snaps._consumption_state()
            if fault == "missing":
                state["consumed"].pop(0)
            elif fault == "mismatch":
                state["consumed"][0]["end"] = d["end"]
            else:
                state["consumed"].append(copy.deepcopy(state["consumed"][0]))
            c.snaps._publish_consumption(state)
        c = reopen(project, c)
        before = persisted(c)
        events = mutations(monkeypatch, c)
        for force in (False, True):
            status, data = route(c, project, "rewind", {"n": 0, "what": "both", "force": force})
            assert status == 409 and data["code"] == "refused", data
            assert "later operation has no saved file checkpoint" in data["error"] or (
                fault == "unfinished" and "no recorded turn end" in data["error"]), data
            assert persisted(c) == before and not events
        assert persisted(reopen(project, c)) == before
    finally:
        srv.close()


@pytest.mark.parametrize("fault", ["before-intent", "index-before", "index-after", "transcript", "final-state"])
def test_restore_publication_faults(project, monkeypatch, fault):
    c, srv, original = setup(project, monkeypatch)
    try:
        for _ in range(3):
            send(project, c, "Same")
        before = persisted(c)
        events = mutations(monkeypatch, c)
        original_replace = osutil.replace
        failures = []
        def replace(src, dst):
            target = Path(dst)
            if target == c.snaps.consumption:
                state = json.loads(Path(src).read_text(encoding="utf-8"))
                pending = state["pending"]
                if ((fault == "before-intent" and pending and pending["stage"] == "prepared")
                        or (fault == "final-state" and pending is None)):
                    failures.append(str(target.name))
                    raise OSError("synthetic publication failure")
            if target == c.snaps.index and fault in ("index-before", "index-after"):
                failures.append("index")
                if fault == "index-after":
                    original_replace(src, dst)
                raise OSError("synthetic index replacement failure")
            return original_replace(src, dst)
        with monkeypatch.context() as patch:
            patch.setattr(osutil, "replace", replace)
            if fault == "transcript":
                def fail():
                    failures.append("transcript")
                    raise OSError("synthetic transcript failure")
                patch.setattr(c.agent, "save_transcript", fail)
            status, data = route(c, project, "rewind", {"n": 1, "what": "both"})
        assert failures, fault
        print("Publication:", fault, status, data, failures, events)
        if fault == "before-intent":
            assert status == 409 and "No files were restored" in data["error"], data
            assert not events and persisted(c) == before
            assert c.snaps._consumption_state()["pending"] is None
            assert persisted(reopen(project, c)) == before
            return
        assert events and persisted(c)["workspace"] == {**original, "alpha.txt": b"alpha edited\n"}
        if fault == "index-after":
            assert status == 200 and data["conversation"], data
            assert c.snaps._consumption_state()["pending"] is None
            c = reopen(project, c)
            assert route(c, project, "undo")[0] == 200
            assert persisted(c)["workspace"] == original
            return
        assert status == 409 and "Files were restored" in data["error"], data
        assert c.snaps._consumption_state()["pending"] is not None
        assert not c.snaps._consumption_state()["consumed"]
        # A failed conversation save can have changed in-memory items; reopen from actual persisted state.
        sid = c.dir.name
        c.closed = True
        with project.hub.lock:
            del project.hub.controllers[sid]
        c = project.hub.controller(sid)
        saved = persisted(c)
        events.clear()
        status, data = route(c, project, "undo")
        assert status == 409 and "prior file restore could not be finalized" in data["error"], data
        assert not events and persisted(c) == saved
        assert persisted(reopen(project, c)) == saved
    finally:
        srv.close()


def test_b4_later_scratch_write_failure(project, monkeypatch):
    c = conversation(project)
    (c.cwd / "a.txt").write_bytes(b"first original\n")
    (c.cwd / "z.txt").write_bytes(b"second original\n")
    at = message(c, "Change two files")
    (c.cwd / "a.txt").write_bytes(b"first changed\n")
    (c.cwd / "z.txt").write_bytes(b"second changed\n")
    finish(c, at)
    real_open = Path.open
    written = []
    peak = 0
    def fail_second(path, mode="r", *args, **kwargs):
        nonlocal peak
        if path.name.startswith("blob-") and path.parent.name.startswith("fh-restore-") and mode == "xb":
            assert path.is_relative_to(c.snaps.git_dir)
            if written:
                assert written[0].is_file() and written[0].stat().st_size
                peak = sum(f.stat().st_size for f in c.snaps.git_dir.glob("fh-*/*") if f.is_file())
                # Simulate failure during the later payload write, not capacity checking.
                with real_open(path, mode, *args, **kwargs) as f:
                    f.write(b"x")
                peak += 1
                written.append(path)
                raise OSError(errno.ENOSPC, "synthetic staging failure")
            written.append(path)
        return real_open(path, mode, *args, **kwargs)
    events = mutations(monkeypatch, c)
    before = persisted(c)
    t0 = time.monotonic()
    monkeypatch.setattr(Path, "open", fail_second)
    status, data = route(c, project, "rewind", {"n": 0, "what": "both", "force": True})
    elapsed = time.monotonic() - t0
    assert status == 409 and "saved content" in data["error"] and "No files were restored" in data["error"], data
    assert len(written) == 2 and peak > 1 and not any(p.exists() for p in written)
    assert not list(c.snaps.git_dir.glob("fh-restore-*")) and not list(c.snaps.git_dir.glob("fh-index-*"))
    assert not events and persisted(c) == before and persisted(reopen(project, c)) == before
    print("B4:", {"scratch_bytes_at_failure": peak, "elapsed_s": elapsed, "staged_paths": len(written),
                  "attempted_mutations": events, "cleanup": True, "response": data})




@pytest.mark.parametrize("invalid_closure", [False, True])
def test_actual_retry_consumes_exact_read_only_checkpoint(project, monkeypatch, invalid_closure):
    c, srv, original = setup(project, monkeypatch, ("read", "none"))
    try:
        a = send(project, c, "First operation")
        def failure():
            raise RuntimeError("Synthetic retryable model error")
        with monkeypatch.context() as patch:
            patch.setattr(c.agent, "call_model", failure)
            b = send(project, c, "Retryable operation")
        assert c.agent.meta["status"] == "error"
        status, data = route(c, project, "resume", {"turn": c.agent.meta["turn"]})
        assert status == 200 and data["result"] == "started", data
        wait_until(lambda: not c.busy, timeout=35, what="real retry")
        c._wait_snapshot()
        retry = c.snaps.entries()[-1]
        assert retry["label"] == "Try again" and retry["end"]
        assert len({a["operation"], b["operation"], retry["operation"]}) == 3
        ev = list(export.journal(c.dir))
        assert any(e["kind"] == "turn_resume" and e["snapshot_operation"] == retry["operation"] for e in ev)
        assert len(c.messages()) == 2 and len(c.snaps.entries()) == 3
        assert c.snaps.require_coverage(retry["commit"], c.messages()) == retry["commit"]
        if invalid_closure:
            events = list(export.journal(c.dir))
            hit = [e for e in events if e["kind"] == "snapshot_closed" and e["operation"] == retry["operation"]]
            assert len(hit) == 1
            hit[0]["end"] = a["end"]
            journal = c.dir / "log" / "journal.jsonl"
            journal.write_text("".join(json.dumps(e) + "\n" for e in events), encoding="utf-8")
            c = reopen(project, c)
            before = persisted(c)
            attempts = mutations(monkeypatch, c)
            status, data = route(c, project, "undo")
            assert status == 409 and "later operation has no saved file checkpoint" in data["error"], data
            assert not attempts and persisted(c) == before and persisted(reopen(project, c)) == before
            return
        status, data = route(c, project, "rewind", {"n": 1, "what": "both"})
        assert status == 200 and data["conversation"] and not data["files"], data
        state = c.snaps._consumption_state()
        assert state["pending"] is None and {e["operation"] for e in state["consumed"]} == {
            b["operation"], retry["operation"]}
        c = reopen(project, c)
        status, data = route(c, project, "undo")
        assert status == 200 and persisted(c)["workspace"] == original, data
    finally:
        srv.close()


def test_terminal_real_read_only_then_combined_and_undo(tmp_path, monkeypatch):
    from prompt_toolkit.keys import Keys
    from prompt_toolkit.key_binding.key_processor import KeyPress
    from repl_driver import Driver
    monkeypatch.setattr(snapshots, "TOOL_WAIT_S", 10)
    work = tmp_path / "terminal"
    work.mkdir()
    (work / "alpha.txt").write_bytes(b"original\n")
    (work / ".gitignore").write_bytes(b"ignored.out\n")
    (work / "ignored.out").write_bytes(MARKER)
    session.set_trust(work, True)
    srv = FakeResponses([[call("bash", 1, command="printf 'edited\\n' > alpha.txt")], [say("A.")],
                         [call("bash", 2, command="cat alpha.txt")], [say("B.")]])
    drv = None
    try:
        session.save_setting("api_base", srv.url)
        d = session.create(work, interactive=True)
        drv = Driver(d, work)
        drv.turn("First operation")
        drv.turn("Read only")
        drv.require_checkpoint()
        entries = drv.app.snaps.entries()
        assert len(entries) == 2 and all(e.get("end") and e.get("operation") for e in entries)
        for _ in range(2):
            app = drv.app.prompt.app
            app.loop.call_soon_threadsafe(lambda: (app.key_processor.feed(KeyPress(Keys.Escape)),
                                                  app.key_processor.process_keys()))
            time.sleep(.3)
        wait_until(lambda: not drv.app.prompt.app.is_running, what="rewind list")
        time.sleep(.5)
        drv.send("\r")
        time.sleep(.5)
        drv.send("\r")
        wait_until(lambda: drv.app.prompt.app.is_running and drv.app.prompt.buffer.text == "Read only",
                   what="combined terminal rewind")
        assert (work / "alpha.txt").read_bytes() == b"edited\n"
        assert [e["operation"] for e in drv.app.snaps._consumption_state()["consumed"]] == [entries[1]["operation"]]
        drv.send("\x15")
        drv.send("/undo\r")
        wait_until(lambda: "Restore the files" in drv.out, what="terminal Undo question")
        time.sleep(.3)
        drv.send("\x1b[B\r")
        wait_until(lambda: "Undone: 1 file restored" in drv.out, what="terminal Undo completion")
        assert (work / "alpha.txt").read_bytes() == b"original\n" and (work / "ignored.out").read_bytes() == MARKER
        drv.quit()
        drv = None
        fresh = snapshots.Snapshots(d, work)
        assert not fresh.entries() and not fresh._consumption_state()["pending"]
        assert len(fresh._consumption_state()["consumed"]) == 2
    finally:
        if drv is not None:
            # Let the synthetic REPL stop without sending anything to a provider.
            drv.send("\x03")
            drv.thread.join(1)
        srv.close()
