"""DG regression: an absent snapshot blob is not proof of a newly created file."""
import hashlib
import os
import subprocess

import pytest

from freehand.snapshots import Snapshots, SnapshotError, WINDOWS_RAW_SNAPSHOT

MARKER = b"DG_IGNORED_SAFETY_SYNTHETIC_9f03662b\n"


def git(root, *args):
    return subprocess.run(["git", "-C", str(root), "-c", "user.name=Fixture",
                           "-c", "user.email=fixture@example.invalid", *args],
                          check=True, capture_output=True, text=True).stdout.strip()


def fixture(tmp_path):
    work = tmp_path / "project"
    work.mkdir()
    sess = tmp_path / "session"
    sess.mkdir()
    (work / ".gitignore").write_bytes(b"ignored.txt\n")
    (work / "tracked.txt").write_bytes(b"before\n")
    git(work, "init", "-q", "-b", "main")
    git(work, "config", "core.autocrlf", "false")  # deterministic synthetic raw-byte fixture
    git(work, "add", ".")
    git(work, "commit", "-qm", "synthetic base")
    (work / "ignored.txt").write_bytes(MARKER)
    return work, Snapshots(sess, work)


@pytest.mark.parametrize("rules", ["changed", "branch-switch", "unchanged"])
@pytest.mark.parametrize("operation", ["undo", "rewind"])
def test_ignored_path_not_added_to_default_changes_or_removed(tmp_path, rules, operation):
    work, snaps = fixture(tmp_path)
    if rules == "branch-switch":
        git(work, "switch", "-qc", "unignore")
        (work / ".gitignore").write_bytes(b"# unignored\n")
        git(work, "add", ".gitignore")
        git(work, "commit", "-qm", "synthetic ignore change")
        git(work, "switch", "main")
    before = snaps.checkpoint("synthetic safe turn")
    assert before, snaps.disabled
    assert "ignored.txt" in snaps._left_out(before)
    if os.name == "nt":
        assert snaps._git("show", "-s", "--format=%b", before).strip().endswith(WINDOWS_RAW_SNAPSHOT)
    if rules == "changed":
        (work / ".gitignore").write_bytes(b"# unignored\n")
    elif rules == "branch-switch":
        git(work, "switch", "unignore")
    (work / "tracked.txt").write_bytes(b"edited\n")
    (work / "genuinely-new.txt").write_bytes(b"new\n")
    changes = snaps.diff(before)
    assert MARKER.decode().strip() not in changes["patch"]
    assert "ignored.txt" not in [f["path"] for f in changes["files"]]
    assert MARKER.decode().strip() not in snaps.diff(before, changes["to"], path="ignored.txt")["patch"]
    assert MARKER.decode().strip() not in snaps.diff(before, changes["to"], paths=["ignored.txt"])["patch"]
    assert "ignored.txt" not in [path for _, path in snaps.changes_since(before, changes["to"])]
    snaps.finish(before, changes["to"])
    assert "ignored.txt" not in [f["path"] for f in snaps.preview_restore_to(before)]
    if operation == "undo":
        snaps.undo(require_end=True)
    else:
        snaps.restore_to(before, require_end=True)
    assert (work / "ignored.txt").read_bytes() == MARKER
    assert hashlib.sha256((work / "ignored.txt").read_bytes()).digest() == hashlib.sha256(MARKER).digest()
    assert (work / ".gitignore").read_bytes() == b"ignored.txt\n"
    assert (work / "tracked.txt").read_bytes() == b"before\n"
    assert not (work / "genuinely-new.txt").exists()


@pytest.mark.parametrize("operation", ["undo", "rewind", "selected"])
def test_legacy_checkpoint_without_inventory_no_destructive_ambiguous_addition(tmp_path, operation):
    work, snaps = fixture(tmp_path)
    # Reproduce a pre-migration checkpoint with the old raw marker but no ignored-path inventory.
    from freehand.snapshots import LEFT_OUT_FORMAT
    start = snaps._commit("before: legacy\n\n" + LEFT_OUT_FORMAT + "\nleft out: []", list_left_out=False)
    import time
    snaps._save([{"commit": start, "label": "legacy", "time": time.time(), "owner": snaps.index.parent.name}])
    assert snaps._left_out(start) is None
    (work / ".gitignore").write_bytes(b"# unignored\n")
    (work / "tracked.txt").write_bytes(b"edited\n")
    (work / "genuinely-new.txt").write_bytes(b"new\n")
    end = snaps.diff(start)
    snaps.finish(start, end["to"])
    assert MARKER.decode().strip() not in end["patch"]
    assert {"ignored.txt", "genuinely-new.txt"}.isdisjoint(f["path"] for f in end["files"])
    assert {"ignored.txt", "genuinely-new.txt"}.isdisjoint(f["path"] for f in snaps.preview_restore_to(start))
    if operation == "undo":
        snaps.undo(require_end=True, force=True)
    elif operation == "rewind":
        snaps.restore_to(start, require_end=True, force=True)
    else:
        snaps.restore_selected(start, ["ignored.txt", "genuinely-new.txt", "tracked.txt"])
    assert (work / "ignored.txt").read_bytes() == MARKER
    # No old checkpoint knows whether this really was added: conservative retain.
    assert (work / "genuinely-new.txt").read_bytes() == b"new\n"
    assert (work / "tracked.txt").read_bytes() == b"before\n"


def test_legacy_without_turn_end_refuses_user_facing_restore(tmp_path):
    work, snaps = fixture(tmp_path)
    start = snaps._commit("before: legacy", list_left_out=False)
    import time
    snaps._save([{"commit": start, "label": "legacy", "time": time.time(), "owner": snaps.index.parent.name}])
    (work / ".gitignore").write_bytes(b"# unignored\n")
    (work / "tracked.txt").write_bytes(b"edited\n")
    with pytest.raises(SnapshotError, match="no recorded turn end"):
        snaps.undo(require_end=True)
    with pytest.raises(SnapshotError, match="no recorded turn end"):
        snaps.restore_to(start, require_end=True)
    assert (work / "ignored.txt").read_bytes() == MARKER
    assert (work / "tracked.txt").read_bytes() == b"edited\n"


@pytest.mark.skipif(os.name != "nt", reason="Windows case-insensitive path inventory")
def test_ignored_case_spelling_change_is_still_protected(tmp_path):
    work, snaps = fixture(tmp_path)
    start = snaps.checkpoint("before name spelling changes")
    (work / ".gitignore").write_bytes(b"# unignored\n")
    (work / "ignored.txt").rename(work / "other-name.txt")
    (work / "other-name.txt").rename(work / "Ignored.txt")
    changes = snaps.diff(start)
    snaps.finish(start, changes["to"])
    assert MARKER.decode().strip() not in changes["patch"]
    assert "Ignored.txt" not in [f["path"] for f in changes["files"]]
    snaps.undo(require_end=True)
    assert (work / "Ignored.txt").read_bytes() == MARKER



def test_legacy_ambiguous_descendant_cannot_leak_via_allowed_parent_pathspec(tmp_path):
    work, snaps = fixture(tmp_path)
    (work / "container").write_text("old file", encoding="utf-8")
    start = snaps._commit("before: legacy", list_left_out=False)
    import time
    snaps._save([{"commit": start, "label": "legacy", "time": time.time(), "owner": snaps.index.parent.name}])
    (work / "container").unlink()
    (work / "container").mkdir()
    (work / "container" / "secret.txt").write_bytes(MARKER)
    with pytest.raises(SnapshotError, match="overlapping paths"):
        snaps.diff(start)
    assert (work / "container" / "secret.txt").read_bytes() == MARKER


def test_ignored_path_remains_private_when_rules_change_during_capture(tmp_path, monkeypatch):
    work, snaps = fixture(tmp_path)
    stage = snaps._stage_windows if os.name == "nt" else snaps._skipped_paths

    def change_rules(*args, **kwargs):
        (work / ".gitignore").write_bytes(b"# unignored\n")
        return stage(*args, **kwargs)

    monkeypatch.setattr(snaps, "_stage_windows" if os.name == "nt" else "_skipped_paths", change_rules)
    start = snaps.checkpoint("capture spans ignore change")
    assert start and "ignored.txt" in snaps._left_out(start)
    # Even if the raw capture admitted the file, the observed ignored inventory takes precedence.
    (work / "ignored.txt").write_bytes(MARKER + b"new content\n")
    (work / "genuinely-new.txt").write_text("new", encoding="utf-8")
    changes = snaps.diff(start)
    assert MARKER.decode().strip() not in changes["patch"]
    assert "ignored.txt" not in [f["path"] for f in changes["files"]]
    snaps.finish(start, changes["to"])
    snaps.undo(require_end=True)
    assert (work / "ignored.txt").read_bytes() == MARKER + b"new content\n"
    assert not (work / "genuinely-new.txt").exists()


@pytest.mark.skipif(os.name != "nt", reason="native Windows ignored inventory boundaries")
def test_both_ignored_inventory_boundaries_survive_a_rule_swap(tmp_path, monkeypatch):
    work, snaps = fixture(tmp_path)
    later = work / "later-ignored.txt"
    later.write_bytes(MARKER + b"other")
    observations = []
    original_inventory, original_stage = snaps._ignored, snaps._stage_windows

    def observe():
        paths = original_inventory()
        observations.append(set(paths))
        return paths

    def swap_rules(*args, **kwargs):
        # One path stops being ignored, another becomes ignored before staging.
        (work / ".gitignore").write_bytes(b"later-ignored.txt\n")
        return original_stage(*args, **kwargs)

    with monkeypatch.context() as patch:
        patch.setattr(snaps, "_ignored", observe)
        patch.setattr(snaps, "_stage_windows", swap_rules)
        start = snaps.checkpoint("swap ignored paths")
    assert start and len(observations) == 2
    assert "ignored.txt" in observations[0] and "ignored.txt" not in observations[1]
    assert "later-ignored.txt" not in observations[0] and "later-ignored.txt" in observations[1]
    assert observations[0] | observations[1] == snaps._left_out(start) == {"ignored.txt", "later-ignored.txt"}
    # Both become visible to Git, but neither may be exposed nor undone.
    (work / ".gitignore").write_bytes(b"# unignored\n")
    (work / "ignored.txt").write_bytes(MARKER + b"first later edit")
    later.write_bytes(MARKER + b"second later edit")
    (work / "genuinely-new.txt").write_text("new", encoding="utf-8")
    changes = snaps.diff(start)
    assert MARKER.decode().strip() not in changes["patch"]
    assert {"ignored.txt", "later-ignored.txt"}.isdisjoint(f["path"] for f in changes["files"])
    snaps.finish(start, changes["to"])
    snaps.undo(require_end=True)
    assert (work / "ignored.txt").read_bytes() == MARKER + b"first later edit"
    assert later.read_bytes() == MARKER + b"second later edit"
    assert not (work / "genuinely-new.txt").exists()


def test_after_undo_restored_ignore_rules_protect_cached_path_in_next_turn(tmp_path):
    work, snaps = fixture(tmp_path)
    first = snaps.checkpoint("change ignore rules")
    (work / ".gitignore").write_bytes(b"# unignored\n")
    end = snaps.diff(first)
    snaps.finish(first, end["to"])
    snaps.undo(require_end=True)
    assert (work / ".gitignore").read_bytes() == b"ignored.txt\n"
    second = snaps.checkpoint("next normal turn")
    assert second, snaps.disabled
    assert "ignored.txt" in snaps._left_out(second)
    (work / "ignored.txt").write_bytes(MARKER + b"changed privately\n")
    (work / "tracked.txt").write_text("edited\n", encoding="utf-8")
    change = snaps.diff(second)
    assert MARKER.decode().strip() not in change["patch"]
    assert "ignored.txt" not in [f["path"] for f in change["files"]]
    snaps.finish(second, change["to"])
    snaps.undo(require_end=True)
    assert (work / "ignored.txt").read_bytes() == MARKER + b"changed privately\n"



def test_nested_app_data_never_appears_in_ignored_metadata(tmp_path, monkeypatch):
    work = tmp_path / "project"
    work.mkdir()
    state = work / "private" / "state"
    sess = state / "sessions" / "synthetic"
    sess.mkdir(parents=True)
    app_marker = state / "protected-app-data-marker.txt"
    app_marker.write_bytes(b"PROTECTED_APP_DATA_SYNTHETIC_8841\n")
    (work / ".gitignore").write_bytes(b"private/state/\nsecret.txt\n")
    (work / "secret.txt").write_bytes(MARKER)
    (work / "normal.txt").write_text("normal", encoding="utf-8")
    monkeypatch.setenv("FREEHAND_HOME", str(state))
    snaps = Snapshots(sess, work)
    commit = snaps.checkpoint("safe nested app data")
    assert commit, snaps.disabled
    assert snaps._left_out(commit) == {"secret.txt"}
    assert "protected-app-data-marker.txt" not in snaps._git("show", "-s", "--format=%B", commit)
    assert "protected-app-data-marker.txt" not in snaps._git("ls-tree", "-r", "--name-only", commit)
    assert app_marker.read_bytes() == b"PROTECTED_APP_DATA_SYNTHETIC_8841\n"
