
"""Keep local application state out of synthetic file checkpoints."""
import pytest
from freehand.snapshots import SnapshotError, Snapshots


@pytest.fixture
def layout(tmp_path, monkeypatch):
    def make(kind):
        work = tmp_path / "project"
        state = tmp_path / "state"
        if kind == "nested":
            state = work / "private" / "State [local]"
        elif kind == "equal":
            state = work
        elif kind == "managed":
            work = state / "workspaces" / "test-project"
        work.mkdir(parents=True)
        state.mkdir(parents=True, exist_ok=True)
        app_marker = state / "synthetic-app-state.txt"
        app_marker.write_text("disposable marker")
        user_file = work / "main [1].txt"
        user_file.write_text("before\n")
        session = state / "sessions" / "synthetic"
        session.mkdir(parents=True)
        monkeypatch.setenv("FREEHAND_HOME", str(state))
        return Snapshots(session, work), app_marker, user_file
    return make


@pytest.mark.parametrize("kind", ["sibling", "nested", "managed"])
def test_stable_snapshots_and_normal_undo(layout, kind):
    snaps, marker, user_file = layout(kind)
    for _ in range(4):
        commit = snaps.checkpoint("unchanged")
        assert commit, snaps.disabled
        assert snaps._git("ls-tree", "-r", "--name-only", commit).splitlines() == [user_file.name]
    marker.write_text("new synthetic state")
    user_file.write_text("edited\n")
    assert snaps.changes_since(commit) == [("M", user_file.name)]
    end = snaps.diff(commit)
    assert [row["path"] for row in end["files"]] == [user_file.name]
    assert "synthetic state" not in end["patch"]
    snaps.finish(commit, end["to"])
    assert snaps.undo(require_end=True)[1] == [("M", user_file.name)]
    assert user_file.read_text() == "before\n" and marker.read_text() == "new synthetic state"
    user_file.write_text("changed again")
    assert snaps.restore_paths(snaps.entries()[-1]["commit"], [user_file.name]) == [("M", user_file.name)]
    assert user_file.read_text() == "before\n" and marker.read_text() == "new synthetic state"


def test_equal_root_disables_snapshots_and_restore(layout):
    snaps, marker, user_file = layout("equal")
    assert snaps.checkpoint("unsafe") is None
    # v0.2.2 detects an equal root at initialization, before any Git write.
    assert snaps.disabled == f"undo is off when working directly in {snaps.workdir}"
    assert not snaps.git_dir.exists()
    with pytest.raises(SnapshotError, match="inside Freehand's application data"):
        snaps.restore("HEAD")
    assert not snaps.git_dir.exists()
    assert marker.read_text() == "disposable marker" and user_file.read_text() == "before\n"
