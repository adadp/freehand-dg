"""Windows drive-rooted destinations use the normal Workbench safety checks."""
import os

import pytest

from test_workbench import client, create, post


pytestmark = pytest.mark.skipif(os.name != "nt", reason="Windows path semantics")


@pytest.mark.parametrize("forward", [False, True], ids=["backslashes", "slashes"])
def test_save_copy_accepts_drive_rooted_unicode_paths(client, tmp_path, forward):
    sid = create(client)
    source = client.hub.controller(sid).cwd / "source.txt"
    content = "original synthetic text\n"
    source.write_text(content, encoding="utf-8")
    target = tmp_path / "New folder שלום" / "new copy שלום.txt"
    target.parent.mkdir()
    name = target.as_posix() if forward else str(target)
    status, data = post(client, "save-as", sid, path=source.name, destination=name)
    assert status == 200, data
    assert source.read_bytes() == target.read_bytes()
    assert source.read_text(encoding="utf-8") == content
    assert post(client, "save-as", sid, path=source.name, destination=name)[0] == 409


@pytest.mark.parametrize("destination", [
    "", "relative.txt", "C:relative.txt", r"\drive-less.txt", "/drive-less.txt",
    r"\\synthetic-host\share\copy.txt", "//synthetic-host/share/copy.txt",
    r"\\?\C:\synthetic\copy.txt", r"\\.\C:\synthetic\copy.txt",
    r"C:\synthetic\NUL.txt", r"C:\synthetic\copy.txt:stream",
])
def test_refuses_unqualified_or_nonlocal_destination(client, destination):
    sid = create(client)
    source = client.hub.controller(sid).cwd / "source.txt"
    source.write_text("unchanged", encoding="utf-8")
    status, data = post(client, "save-as", sid, path=source.name, destination=destination)
    assert status == 400 and "Choose an absolute destination path" in str(data)
    assert source.read_text(encoding="utf-8") == "unchanged"


def test_unconfirmed_workspace_move_checks_confirmation_for_valid_destination(client, tmp_path):
    sid = create(client, True)
    cwd = client.hub.controller(sid).cwd
    sample = cwd / "sample.txt"
    sample.write_text("original", encoding="utf-8")
    target = tmp_path / "Valid new project"
    status, data = post(client, "promote", sid, destination=str(target), move=True)
    assert status == 400 and "Confirm moving the files" in str(data)
    assert not target.exists()
    assert sample.read_text(encoding="utf-8") == "original"


def test_save_copy_keeps_missing_parent_and_source_containment_checks(client, tmp_path):
    sid = create(client)
    cwd = client.hub.controller(sid).cwd
    (cwd / "source.txt").write_text("original", encoding="utf-8")
    for source, target, reason in [
        ("source.txt", tmp_path / "missing" / "copy.txt", "parent folder does not exist"),
        (".", cwd / "nested-copy", "outside the source"),
    ]:
        status, data = post(client, "save-as", sid, path=source, destination=str(target))
        assert status == 400 and reason in str(data)
        assert not target.exists()
