"""R3-B: saved content must be proven and held before any restore mutation."""
from __future__ import annotations

import contextlib
import hashlib
import stat
import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest

from freehand import safepath, snapshots, session
from freehand.runtime import osutil
from fakes import FakeResponses, call, say
from repl_driver import wait_until
from test_rewind_preview import conversation, message, finish
from test_r3_rewind_coverage import persisted, reopen
from test_server import project as project_fixture

project = project_fixture
OLD = b"DG R3 required synthetic content\n"
NEW = b"DG R3 changed synthetic content\n"
MARKER = b"DG_R3B_SYNTHETIC_IGNORED_NOT_REAL"
ADDED = "a-created.txt"
BORROWED = "z-borrowed.txt"


def git(work, *args, check=True):
    return subprocess.run(
        ["git", "-c", "user.name=R3 synthetic", "-c", "user.email=fixture@example.invalid",
         "-c", "gc.auto=0", "-c", "maintenance.auto=false", "-c", "core.autocrlf=false",
         "-C", str(work), *args], capture_output=True, check=check, timeout=30
    )


def blob_id(data):
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def make_project(work, old=OLD, attributes=False):
    git(work, "init", "-q", "--object-format=sha1", "-b", "main")
    (work / ".gitignore").write_bytes(b"ignored.out\n")
    (work / "base.txt").write_bytes(b"baseline\n")
    if attributes:
        (work / ".gitattributes").write_bytes(b"*.txt text eol=crlf\n")
    git(work, "add", ".gitignore", "base.txt", *([".gitattributes"] if attributes else []))
    git(work, "commit", "-qm", "synthetic baseline")
    (work / "ignored.out").write_bytes(MARKER)
    (work / BORROWED).write_bytes(old)
    git(work, "add", BORROWED)
    oid = git(work, "rev-parse", f":{BORROWED}").stdout.decode().strip()
    git(work, "reset", "-q", "HEAD", "--", BORROWED)
    assert oid == blob_id(old.replace(b"\r\n", b"\n") if attributes else old)
    return oid


def borrowed_proof(c, oid):
    work, snap = c.cwd, c.snaps
    source = work / ".git" / "objects" / oid[:2] / oid[2:]
    local = snap.git_dir / "objects" / oid[:2] / oid[2:]
    assert source.is_file() and not local.exists()
    assert not list((snap.git_dir / "objects" / "pack").glob("*.pack"))
    assert Path((snap.git_dir / "objects/info/alternates").read_text().strip()).resolve() == source.parent.parent.resolve()
    assert snap._blob(oid) == git(work, "cat-file", "blob", oid).stdout
    return source, local


def prune(c, oid):
    source, local = borrowed_proof(c, oid)
    # A disposable repository only. The source has no independent copy in the snapshot store.
    assert git(c.cwd, "rev-parse", "--git-dir").stdout.strip() == b".git"
    git(c.cwd, "gc", "-q", "--prune=now")
    assert not source.exists() and not local.exists()
    assert git(c.cwd, "cat-file", "-e", oid, check=False).returncode
    with pytest.raises(snapshots.SnapshotError, match="saved content"):
        c.snaps._blob(oid)


def mutations(monkeypatch, c):
    events = []
    root = c.cwd.resolve()
    # Capture attempted destructive entry points, not merely final-equal bytes.
    for cls, name in ((snapshots.Snapshots, "_remove"), (snapshots.Snapshots, "_clear_dir"),
                      (snapshots.Snapshots, "_write_prepared")):
        real = getattr(cls, name)
        def observed(self, path, *args, _real=real, _name=name, **kwargs):
            if self.workdir.resolve() == root:
                events.append((_name, path))
            return _real(self, path, *args, **kwargs)
        monkeypatch.setattr(cls, name, observed)
    for name in ("write_bytes", "remove"):
        real = getattr(safepath, name)
        def observed(base, path, *args, _real=real, _name=name, **kwargs):
            if Path(base).resolve() == root:
                events.append((_name, Path(path).relative_to(base).as_posix()))
            return _real(base, path, *args, **kwargs)
        monkeypatch.setattr(safepath, name, observed)
    return events


def route(c, project, action, body=None):
    return project.request(f"/api/sessions/{c.dir.name}/{action}", {} if body is None else body)


def refuse(c, project, action, body, events, match="saved content"):
    before = persisted(c)
    status, data = route(c, project, action, body)
    assert status == 409 and data["code"] == "refused" and match.lower() in data["error"].lower(), data
    assert not events, events
    assert persisted(c) == before
    fresh = reopen(project, c)
    assert persisted(fresh) == before


@pytest.mark.parametrize("mode", ["healthy", "missing", "loss-after-preparation"])
def test_actual_multifile_undo_borrowed_object(project, monkeypatch, mode):
    # Actual fake-provider turn, actual HTTP Undo, same order as the frozen Stage 1 reproduction.
    oid = make_project(project.hub.cwd)
    srv = FakeResponses([[call("bash", 1, command=
        f"printf 'DG R3 changed synthetic content\\n' > {BORROWED}; printf 'created\\n' > {ADDED}")],
        [say("Synthetic edit complete.")]])
    session.save_setting("api_base", srv.url)
    c = conversation(project)
    original = persisted(c)["workspace"]
    try:
        status, data = route(c, project, "message", {"text": "Synthetic multi-file edit"})
        assert status == 200 and data["result"] == "started"
        wait_until(lambda: not c.busy, timeout=35, what="synthetic edit")
        c._wait_snapshot()
        assert persisted(c)["workspace"] == {**original, BORROWED: NEW, ADDED: b"created\n"}
        entry, = c.snaps.entries()
        assert entry.get("end") and entry.get("ignored_inventory") == 1
        assert c.snaps._tree(entry["commit"], [BORROWED, ADDED]) == {BORROWED: ("100644", oid)}
        assert MARKER.decode() not in str(srv.requests)
        borrowed_proof(c, oid)
        events = mutations(monkeypatch, c)
        if mode == "missing":
            prune(c, oid)
            refuse(c, project, "undo", {}, events)
        else:
            if mode == "loss-after-preparation":
                real = snapshots.Snapshots._prepare_restore
                @contextlib.contextmanager
                def after_prepare(self, sources, merged):
                    with real(self, sources, merged) as result:
                        payload, _ = result[0][BORROWED]
                        assert payload.read_bytes() == OLD and not events
                        prune(c, oid)
                        yield result
                monkeypatch.setattr(snapshots.Snapshots, "_prepare_restore", after_prepare)
            status, data = route(c, project, "undo")
            assert status == 200 and len(data["files"]) == 2, data
            assert events and persisted(c)["workspace"] == original and c.snaps.entries() == []
        print("mode", mode, "object", oid, "mutation_calls", events)
    finally:
        srv.close()


def edited_fixture(project, old=OLD, *, add=True, legacy=False):
    oid = make_project(project.hub.cwd, old, attributes=legacy)
    c = conversation(project)
    if legacy:
        # The actual non-raw capture branch runs Git add and commits without the Windows raw marker.
        # A separate externally generated, pinned upstream checkpoint is also qualified.
        with pytest.MonkeyPatch.context() as patch:
            patch.setattr(osutil, "WINDOWS", False)
            # v0.2.2 disables clean filters for NEW non-Windows snapshots. Seed the historical
            # attribute policy explicitly to reproduce an actual pre-v0.2.2 nonraw checkpoint.
            attrs = c.snaps.git_dir / "info" / "attributes"
            attrs.parent.mkdir(parents=True, exist_ok=True)
            attrs.write_text("", encoding="utf-8")
            start = message(c, "Historical edit")
            (c.cwd / BORROWED).write_bytes(NEW.replace(b"\n", b"\r\n"))
            finish(c, start)
        assert snapshots.WINDOWS_RAW_SNAPSHOT not in c.snaps._git("show", "-s", "--format=%B", start)
    else:
        start = message(c, "Synthetic edit")
        (c.cwd / BORROWED).write_bytes(NEW)
        if add:
            (c.cwd / ADDED).write_bytes(b"created\n")
        finish(c, start)
    assert start and c.snaps.entries()[0]["end"]
    assert c.snaps._tree(start, [BORROWED])[BORROWED][1] == oid
    borrowed_proof(c, oid)
    return c, start, oid


@pytest.mark.parametrize("action,force", [
    ("rewind-code", False), ("rewind-code", True),
    ("rewind-both", False), ("rewind-both", True),
    ("revert-files", False), ("undo-single", False),
])
def test_missing_before_every_mutation(project, monkeypatch, action, force):
    c, start, oid = edited_fixture(project, add=action != "undo-single")
    prune(c, oid)
    events = mutations(monkeypatch, c)
    if action.startswith("rewind"):
        refuse(c, project, "rewind", {"n": 0, "what": action.split("-")[1], "force": force}, events)
    elif action == "revert-files":
        refuse(c, project, action, {"commit": start, "paths": [ADDED, BORROWED]}, events)
    else:
        refuse(c, project, "undo", {}, events)


def writable_synthetic_object(objects, oid, fixture):
    """Change permissions only on the selected loose object of this disposable test."""
    assert len(oid) in (40, 64) and all(c in "0123456789abcdef" for c in oid)
    objects = objects.resolve()
    fixture = fixture.resolve()
    assert objects != fixture and objects.is_relative_to(fixture)
    target = objects / oid[:2] / oid[2:]
    info = target.lstat()
    assert target.resolve() == target and stat.S_ISREG(info.st_mode)
    assert not getattr(info, "st_reparse_tag", 0)
    target.chmod(stat.S_IREAD | stat.S_IWRITE)
    assert target.lstat().st_mode & stat.S_IWRITE
    assert not getattr(target.lstat(), "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_READONLY
    return target


@pytest.mark.parametrize("mode", ["corrupt", "unreadable", "insufficient-space"])
def test_preparation_faults_refuse_before_any_mutation(project, monkeypatch, tmp_path, mode):
    c, start, oid = edited_fixture(project)
    source, _ = borrowed_proof(c, oid)
    if mode == "corrupt":
        import zlib
        # Valid zlib stream and a different blob of the same length at the expected loose OID.
        other = OLD.replace(b"required", b"altered!")
        assert len(other) == len(OLD) and blob_id(other) != oid
        assert writable_synthetic_object(c.cwd / ".git" / "objects", oid, tmp_path) == source.resolve()
        source.write_bytes(zlib.compress(f"blob {len(other)}\0".encode() + other))
        assert hashlib.sha1(zlib.decompress(source.read_bytes())).hexdigest() == blob_id(other)
    elif mode == "unreadable":
        real = subprocess.run
        def unreadable(argv, **kwargs):
            if "cat-file" in argv and "blob" in argv and oid in argv:
                raise PermissionError("synthetic saved object unavailable")
            return real(argv, **kwargs)
        monkeypatch.setattr(subprocess, "run", unreadable)
    else:
        real_usage = snapshots.shutil.disk_usage
        def restore_only_space(folder):
            # v0.2.2 checks snapshot admission disk space before restoration preparation.
            # Inject the original B4 fault at actual restoration scratch, not the earlier capture.
            if any(part.startswith(("fh-index-", "fh-restore-", "freehand-merge-")) for part in Path(folder).parts):
                return SimpleNamespace(free=0)
            return real_usage(folder)
        monkeypatch.setattr(snapshots.shutil, "disk_usage", restore_only_space)
    events = mutations(monkeypatch, c)
    refuse(c, project, "rewind", {"n": 0, "what": "both", "force": True}, events,
           "Insufficient temporary storage" if mode == "insufficient-space" else "saved content")


@pytest.mark.parametrize("missing", ["commit", "tree"])
def test_missing_saved_commit_or_tree_refuses(project, monkeypatch, tmp_path, missing):
    c, start, oid = edited_fixture(project)
    target = start if missing == "commit" else c.snaps._git("rev-parse", start + "^{tree}").strip()
    loose = c.snaps.git_dir / "objects" / target[:2] / target[2:]
    assert loose.is_file() and loose.resolve().is_relative_to(Path(snapshots.store_for(c.cwd)).resolve())
    assert writable_synthetic_object(c.snaps.git_dir / "objects", target, tmp_path) == loose.resolve()
    loose.unlink()
    assert not loose.exists()
    events = mutations(monkeypatch, c)
    before = persisted(c)
    status, data = route(c, project, "undo")
    assert status == 409 and data["code"] == "refused" and "could not be restored" in data["error"], data
    assert any(word in data["error"].lower() for word in ("bad object", "bad tree", "not a tree",
                                                          "unable to read", "invalid object", "missing")), data
    assert not events and persisted(c) == before


@pytest.mark.parametrize("missing", [False, True])
def test_historical_multisource_rewind(project, monkeypatch, missing):
    oid = make_project(project.hub.cwd)
    c = conversation(project)
    (c.cwd / "middle.txt").write_bytes(b"original middle\r\n")
    first = message(c, "First edit")
    (c.cwd / ADDED).write_bytes(b"created\n")
    (c.cwd / "middle.txt").write_bytes(b"changed middle\r\n")
    finish(c, first)
    second = message(c, "Second edit")
    (c.cwd / BORROWED).write_bytes(NEW)
    finish(c, second)
    assert c.snaps._tree(second, [BORROWED])[BORROWED][1] == oid
    if missing:
        prune(c, oid)
    events = mutations(monkeypatch, c)
    if missing:
        refuse(c, project, "rewind", {"n": 0, "what": "both", "force": True}, events)
    else:
        status, data = route(c, project, "rewind", {"n": 0, "what": "both"})
        assert status == 200 and data["conversation"] and data["files"] == 3, data
        assert (c.cwd / BORROWED).read_bytes() == OLD
        assert (c.cwd / "middle.txt").read_bytes() == b"original middle\r\n"
        assert not (c.cwd / ADDED).exists() and (c.cwd / "ignored.out").read_bytes() == MARKER


@pytest.mark.parametrize("mode", ["healthy", "missing", "loss-after-preparation"])
def test_nonraw_legacy_checkout_filters(project, monkeypatch, mode):
    c, start, oid = edited_fixture(project, old=OLD.replace(b"\n", b"\r\n"), legacy=True)
    events = mutations(monkeypatch, c)
    if mode == "missing":
        prune(c, oid)
        refuse(c, project, "rewind", {"n": 0, "what": "both", "force": True}, events)
    else:
        if mode == "loss-after-preparation":
            real = snapshots.Snapshots._prepare_restore
            @contextlib.contextmanager
            def after_prepare(self, sources, merged):
                with real(self, sources, merged) as result:
                    payload, _ = result[0][BORROWED]
                    assert payload.read_bytes() == OLD.replace(b"\n", b"\r\n") and not events
                    prune(c, oid)
                    yield result
            monkeypatch.setattr(snapshots.Snapshots, "_prepare_restore", after_prepare)
        status, data = route(c, project, "rewind", {"n": 0, "what": "both"})
        assert status == 200 and data["conversation"] and data["files"] == 1, data
        assert (c.cwd / BORROWED).read_bytes() == OLD.replace(b"\n", b"\r\n")
        assert (c.cwd / "ignored.out").read_bytes() == MARKER


def test_large_already_tracked_raw_payload_not_artificially_limited(project):
    work = project.hub.cwd
    make_project(work)
    data = b"0123456789abcdef\r\n" * 80000
    target = work / "tracked-large.bin"
    target.write_bytes(data)
    git(work, "add", "tracked-large.bin")
    git(work, "commit", "-qm", "tracked large payload")
    c = conversation(project)
    # First admit the small working variant into the shadow index, then capture the already-tracked large file.
    target.write_bytes(b"small\n")
    first = message(c, "Admission control")
    finish(c, first)
    target.write_bytes(data)
    start = message(c, "Modify large tracked content")
    target.write_bytes(b"changed\n")
    finish(c, start)
    assert c.snaps._tree(start, ["tracked-large.bin"])["tracked-large.bin"][1] == blob_id(data)
    status, result = route(c, project, "undo")
    assert status == 200 and result["files"] == [{"status": "M", "path": "tracked-large.bin"}], result
    assert target.read_bytes() == data


@pytest.mark.parametrize("mode", ["healthy", "missing-merge-input", "fatal-merge"])
def test_verified_merge_input_and_fatal_error_is_not_forceable(project, monkeypatch, mode):
    original = b"line one\nline two\nline three\nline four\n"
    oid = make_project(project.hub.cwd, original)
    c = conversation(project)
    message(c, "Agent edits first line")
    (c.cwd / BORROWED).write_bytes(original.replace(b"line one", b"AGENT line one"))
    finish(c, c.snaps.entries()[-1]["commit"])
    human = original.replace(b"line one", b"AGENT line one").replace(b"line four", b"HUMAN line four")
    (c.cwd / BORROWED).write_bytes(human)
    if mode == "missing-merge-input":
        prune(c, oid)
    elif mode == "fatal-merge":
        real = subprocess.run
        def fatal(argv, **kwargs):
            if "merge-file" in argv:
                return subprocess.CompletedProcess(argv, 255, b"", b"synthetic fatal error")
            return real(argv, **kwargs)
        monkeypatch.setattr(subprocess, "run", fatal)
    events = mutations(monkeypatch, c)
    if mode != "healthy":
        refuse(c, project, "rewind", {"n": 0, "what": "both", "force": True}, events,
               "saved content" if mode == "missing-merge-input" else "saved merge inputs")
    else:
        status, data = route(c, project, "rewind", {"n": 0, "what": "both"})
        assert status == 200 and data["files"] == 1, data
        assert (c.cwd / BORROWED).read_bytes() == original.replace(b"line four", b"HUMAN line four")


@pytest.mark.parametrize("kind", ["selected", "forced"])
def test_saved_recovery_token_not_consumed_when_content_missing(project, monkeypatch, kind):
    make_project(project.hub.cwd)
    # Retain the current OLD blob through GC. Only the saved recovery target is disposable.
    git(project.hub.cwd, "add", BORROWED)
    git(project.hub.cwd, "commit", "-qm", "synthetic reachable current payload")
    assert git(project.hub.cwd, "rev-parse", f"HEAD:{BORROWED}").stdout.decode().strip() == blob_id(OLD)
    c = conversation(project)
    start = message(c, "Synthetic recovery")
    (c.cwd / BORROWED).write_bytes(NEW)
    if kind == "selected":
        git(c.cwd, "add", BORROWED)
        git(c.cwd, "reset", "-q", "HEAD", "--", BORROWED)
        recovery_oid = blob_id(NEW)
        finish(c, start)
        status, data = route(c, project, "revert-files", {"commit": start, "paths": [BORROWED]})
        assert status == 200 and data["recovery"], data
        recovery = {"recovery": data["recovery"]}
    else:
        finish(c, start)
        human = b"Human replacement\n"
        (c.cwd / BORROWED).write_bytes(human)
        git(c.cwd, "add", BORROWED)
        git(c.cwd, "reset", "-q", "HEAD", "--", BORROWED)
        recovery_oid = blob_id(human)
        status, data = route(c, project, "rewind", {"n": 0, "what": "code", "force": True})
        assert status == 200 and data["overwritten"] == [BORROWED], data
        recovery = {}
    assert (c.cwd / BORROWED).read_bytes() == OLD
    prune(c, recovery_oid)
    assert recovery_oid != blob_id(OLD)
    assert git(c.cwd, "cat-file", "blob", blob_id(OLD)).stdout == OLD
    assert c.snaps._blob(blob_id(OLD)) == OLD and (c.cwd / BORROWED).read_bytes() == OLD
    events = mutations(monkeypatch, c)
    before = persisted(c)
    status, data = route(c, project, "put-back", recovery)
    assert status == 409 and data["code"] == "refused" and "saved content" in data["error"], data
    assert not events and persisted(c) == before
    # Recovery records are session-memory objects, not persistent across reopen, so the refusal
    # is verified with live readback and every persisted source bytes before reopening.


@pytest.mark.parametrize("mode", ["independent-edit", "overlapping-edit", "forced-overlap"])
def test_legacy_checkout_form_preserves_actual_ownership(project, monkeypatch, mode):
    original = b"line one\r\nline two\r\nline three\r\nline four\r\n"
    make_project(project.hub.cwd, original, attributes=True)
    c = conversation(project)
    with monkeypatch.context() as patch:
        patch.setattr(osutil, "WINDOWS", False)
        start = message(c, "Historical agent edits first line")
        (c.cwd / BORROWED).write_bytes(original.replace(b"line one", b"AGENT line one"))
        finish(c, start)
    entry = c.snaps.entries()[0]
    assert entry["end"] and snapshots.WINDOWS_RAW_SNAPSHOT not in c.snaps._git("show", "-s", "--format=%B", entry["end"])
    if mode == "independent-edit":
        human = original.replace(b"line one", b"AGENT line one").replace(b"line four", b"HUMAN line four")
        expected = original.replace(b"line four", b"HUMAN line four")
    else:
        human = original.replace(b"line one", b"HUMAN line one")
        expected = original
    (c.cwd / BORROWED).write_bytes(human)
    events = mutations(monkeypatch, c)
    if mode == "overlapping-edit":
        refuse(c, project, "rewind", {"n": 0, "what": "both", "force": False}, events, "changed after the agent")
    else:
        status, data = route(c, project, "rewind", {"n": 0, "what": "both", "force": mode=="forced-overlap"})
        assert status == 200 and data["conversation"] and data["files"] == 1, data
        assert (c.cwd / BORROWED).read_bytes() == expected and (c.cwd / "ignored.out").read_bytes() == MARKER
        if mode == "forced-overlap":
            assert data["overwritten"] == [BORROWED]
            status, data = route(c, project, "put-back")
            assert status == 200 and (c.cwd / BORROWED).read_bytes() == human, data


def test_raw_eol_only_edit_remains_a_real_byte_change(project):
    original = OLD.replace(b"\n", b"\r\n")
    make_project(project.hub.cwd, original)
    c = conversation(project)
    start = message(c, "Change line ending only")
    (c.cwd / BORROWED).write_bytes(OLD)
    finish(c, start)
    assert snapshots.WINDOWS_RAW_SNAPSHOT in c.snaps._git("show", "-s", "--format=%B", start)
    assert c.snaps._tree(start, [BORROWED])[BORROWED][1] != c.snaps._tree(c.snaps.entries()[0]["end"], [BORROWED])[BORROWED][1]
    status, data = route(c, project, "rewind", {"n": 0, "what": "both"})
    assert status == 200 and data["conversation"] and data["files"] == 1, data
    assert (c.cwd / BORROWED).read_bytes() == original
