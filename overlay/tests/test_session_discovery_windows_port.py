"""A message-free session is listed only when deliberately retained."""
import json
from pathlib import Path
from urllib.parse import quote

import pytest

from freehand import delivery_guard_local as local, session
from fakes import FakeResponses
from test_server import Client


@pytest.fixture
def client(tmp_path):
    c = Client(tmp_path / "launch")
    provider = FakeResponses([])
    session.save_setting("api_base", provider.url)
    try:
        yield c
        assert not provider.requests
    finally:
        c.close()
        provider.close()


def session_ids(rows):
    ids = [row["id"] for row in rows]
    assert len(ids) == len(set(ids))
    return set(ids)


def query(c, value):
    code, payload = c.request("/api/search?no_project=1&q=" + quote(value))
    assert code == 200
    return session_ids(payload["hits"])


def no_project(c):
    data = c.request("/api/state?no_project=1")[1]
    return session_ids(data["no_project"]["sessions"]), session_ids(data["pinned"])


def patch_title(c, sid, title):
    assert c.request(f"/api/sessions/{sid}/title", {"title": title})[0] == 200


def flag(c, sid, name, on):
    assert c.request(f"/api/sessions/{sid}/flag", {"name": name, "on": on})[0] == 200


def test_legacy_names_list_and_search_without_a_write(client):
    c = client.hub.create(None)
    d = c.dir
    info = d/"session.json"
    raw = json.loads(info.read_bytes())
    raw.update(title="\u05e1\u05d9\u05db\u05d5\u05dd existing", retained_fixture="leave this alone")
    original = json.dumps(raw).encode()
    info.write_bytes(original)
    assert d.name in no_project(client)[0] and query(client, raw["title"]) == {d.name}
    assert {row["id"] for row in session.for_cwd(Path(raw["cwd"]))} == {d.name}
    assert info.read_bytes() == original and not c.messages()


def test_manual_title_pin_unpin_archive_trash_and_restore(client):
    folder = client.hub.cwd
    session.set_trust(folder, True)
    p = client.hub.create(folder)
    named, pin_only, blank = [client.hub.create(None) for _ in range(3)]
    assert no_project(client) == (set(), set())
    tag = named.dir.name
    patch_title(client, tag, " \tUntitled (branch)\n")
    patch_title(client, p.dir.name, "Project notes")
    assert session.info(named.dir)["title_kind"] == "manual"
    assert query(client, "Untitled (branch)") == {tag}
    assert query(client, "Project notes") == {p.dir.name}
    assert any(p.dir.name in session_ids(g["sessions"]) for g in client.hub.overview(folder)["projects"])
    flag(client, tag, "pinned", True)
    flag(client, pin_only.dir.name, "pinned", True)
    assert no_project(client) == ({tag, pin_only.dir.name}, {tag, pin_only.dir.name})
    pin_row = next(x for x in client.hub.overview(None)["pinned"] if x["id"] == pin_only.dir.name)
    assert pin_row["title"] == ""  # let each UI keep its existing fallback
    flag(client, tag, "pinned", False)
    flag(client, pin_only.dir.name, "pinned", False)
    assert no_project(client) == ({tag}, set())
    flag(client, tag, "archived", True)
    assert no_project(client) == (set(), set())
    assert query(client, "Untitled (branch)") == {tag}
    assert session_ids(client.request("/api/archived?no_project=1")[1]["hits"]) == {tag}
    flag(client, tag, "archived", False)
    assert no_project(client)[0] == {tag}
    assert client.request(f"/api/sessions/{tag}/delete", {})[0] == 200
    assert not query(client, "Untitled (branch)")
    assert client.request("/api/workbench/restore", {"session": None, "id": tag})[1]["id"] == tag
    assert query(client, "Untitled (branch)") == {tag}
    assert blank.dir.name not in no_project(client)[0]


def test_generated_titles_branch_and_noninteractive_boundaries(client):
    original = client.hub.create(None)
    manual = original.dir
    patch_title(client, manual.name, "Deliberate parent")
    branch = session.fork(manual)
    assert branch.name != manual.name and session.info(branch)["title_kind"] == "branch"
    auto = client.hub.create(None).dir
    session.set_title(auto, "Automatic example", kind="automatic")
    old = client.hub.create(None).dir
    raw = json.loads((old/"session.json").read_bytes())
    raw["title"] = "Legacy derived (branch)"
    (old/"session.json").write_text(json.dumps(raw), encoding="utf-8")
    script = session.create(client.hub.cwd, interactive=False)
    session.set_title(script, "Outside interactive traffic")
    assert no_project(client)[0] == {manual.name}
    assert not query(client, "Automatic example") and not query(client, "Legacy derived")
    assert script.name not in session_ids(session.for_cwd(client.hub.cwd, interactive_only=False))
    flag(client, branch.name, "pinned", True)
    assert branch.name in no_project(client)[1]
    flag(client, branch.name, "pinned", False)
    assert branch.name not in no_project(client)[0]
    patch_title(client, branch.name, session.info(branch)["title"])
    assert no_project(client)[0] == {manual.name, branch.name}


def test_ordinary_and_guard_still_discoverable_without_broadening_search(client):
    ordinary, guard = [client.hub.create(None) for _ in range(2)]
    ordinary.dir.joinpath("messages.json").write_text('[{"time":1}]', encoding="utf-8")
    ordinary.agent.journal("user", text="ordinary searchable fixture", images=0)
    assert query(client, "ordinary searchable fixture") == {ordinary.dir.name}
    journal = guard.dir / "log" / "journal.jsonl"
    journal.parent.mkdir(exist_ok=True)
    marker = "not in title or project"
    receipt = {"ts": 1.25, "kind": "delivery_guard_receipt", "source": "freehand-host",
               "receipt": {"protocol": "DG/1", "run": "synthetic-receipt", "reason": marker}}
    original = (json.dumps(receipt) + "\n").encode()
    journal.write_bytes(original)
    assert guard.dir.name in no_project(client)[0] and query(client, "Untitled") == {guard.dir.name}
    assert not query(client, marker)
    assert journal.read_bytes() == original and not guard.messages()
    branch = session.fork(guard.dir)
    assert branch.name != guard.dir.name and not session.info(branch)["has_manual_title"]
    assert not query(client, marker) and not local.entries(branch, "Demo")

@pytest.mark.parametrize("in_project", [False, True])
def test_create_with_title_before_a_message(client, in_project):
    where = client.hub.cwd if in_project else None
    if where is not None:
        session.set_trust(where, True)
    status, data = client.request("/api/sessions", {"project": str(where) if where else None,
                                                   "title": "  Initial \t\u05e9\u05dc\u05d5\u05dd  "})
    assert status == 200
    sid = data["id"]
    c = client.hub.controller(sid)
    assert session.info(c.dir)["title_kind"] == "manual"
    assert session.project_path(session.info(c.dir)) == (str(where) if where else None)
    assert query(client, "Initial \u05e9\u05dc\u05d5\u05dd") == {sid}
    assert not c.messages()
