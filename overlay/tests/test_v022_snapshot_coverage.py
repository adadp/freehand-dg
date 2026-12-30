"""v0.2.2 migration regressions: a discarded checkpoint is never a consumed one."""
import pytest

from freehand import snapshots
from test_rewind_preview import conversation, finish, message, preview
from test_r3_rewind_coverage import persisted, refuse, reopen
from test_server import project as project_fixture

project = project_fixture


def test_discarded_end_budget_keeps_message_but_blocks_earlier_combined_rewind(project, monkeypatch):
    c = conversation(project)
    first = message(c, "First eligible operation")
    (c.cwd / "first.txt").write_bytes(b"first")
    finish(c, first)
    note = c.cwd / "note"
    note.write_bytes(b"before")
    monkeypatch.setattr(snapshots, "MAX_TURN_BYTES", 10)
    discarded = message(c, "Start admitted; end exceeds the remaining byte budget")
    assert discarded and c.snaps.has_checkpoint(discarded)
    note.write_bytes(b"after")
    with pytest.raises(snapshots.SnapshotLimit, match="budget"):
        finish(c, discarded)
    assert c.messages()[-1]["commit"] == discarded
    assert not c.snaps.has_checkpoint(discarded)
    assert note.read_bytes() == b"after"
    assert not any(row.get("commit") == discarded for row in c.snaps._consumption_state()["consumed"])
    monkeypatch.setattr(snapshots, "MAX_TURN_BYTES", 100 * 1024**2)
    current = message(c, "Next healthy operation")
    (c.cwd / "current.txt").write_bytes(b"new")
    finish(c, current)
    assert not c.snaps.disabled
    c = reopen(project, c)
    assert {row["path"] for row in preview(project, c, 2)["files"]} == {"current.txt"}
    refuse(project, c, 0, "later operation has no saved file checkpoint")
    refuse(project, c, 1, "No saved file checkpoint")
    at = f"/api/sessions/{c.dir.name}"
    assert project.request(at + "/undo", {})[0] == 200
    assert not (c.cwd / "current.txt").exists() and note.read_bytes() == b"after"
    c = reopen(project, c)
    refuse(project, c, 0, "later operation has no saved file checkpoint")
    assert (c.cwd / "first.txt").read_bytes() == b"first"


def test_windows_verified_scratch_holds_bounded_bytes_if_live_file_grows_after_close(project, monkeypatch):
    if not snapshots.osutil.WINDOWS:
        pytest.skip("native Windows verified handle")
    c = conversation(project)
    monkeypatch.setattr(snapshots, "MAX_FILE_BYTES", 10)
    path = c.cwd / "small"
    path.write_bytes(b"small")
    real = c.snaps._git
    changed = False

    def race(*args, **kwargs):
        nonlocal changed
        if args[0] == "hash-object" and not changed:
            changed = True
            path.write_bytes(b"x" * 500)
        return real(*args, **kwargs)

    monkeypatch.setattr(c.snaps, "_git", race)
    commit = c.snaps.checkpoint("bounded scratch")
    assert changed and commit and path.stat().st_size == 500
    assert real("show", commit + ":small") == "small"
    assert c.snaps.restore_paths(commit, ["small"]) == []
    assert path.read_bytes() == b"x" * 500