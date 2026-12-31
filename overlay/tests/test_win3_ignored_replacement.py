"""A previously captured deletion obstructed by a newly excluded replacement is not a no-op."""
import json
import pytest
from freehand import session, snapshots
from fakes import FakeResponses, call, say
from test_server import project as project_fixture
from test_rewind_preview import conversation
from test_r3_healthy_consumption import send
from test_r3_restore_content import route, mutations
from test_r3_rewind_coverage import persisted, reopen

project = project_fixture
ORIGINAL = b"original synthetic content\n"
REPLACEMENT = b"PRIVATE_SYNTHETIC_REPLACEMENT\n"
MARKER = b"PRIVATE_SYNTHETIC_UNRELATED\n"

@pytest.mark.parametrize("action,force,mixed,historical", [
    ("undo",False,False,False),
    ("undo",True,True,False),
    ("code",False,False,False),
    ("both",False,False,False),
    ("both",True,False,False),
    ("both",False,True,False),
    ("code",True,True,False),
    ("both",False,True,True),
])
def test_refuse_ignored_replacement(project, monkeypatch, action, force, mixed, historical):
    monkeypatch.setattr(snapshots,"TOOL_WAIT_S",10)
    work=project.hub.cwd
    (work/"foo").write_bytes(ORIGINAL)
    (work/"alpha.txt").write_bytes(b"alpha before\n")
    (work/".gitignore").write_bytes(b"always-ignored.out\n")
    (work/"always-ignored.out").write_bytes(MARKER)
    cmd="rm -- foo"
    if mixed and not historical:
        cmd+="; printf 'alpha after\\n' > alpha.txt"
    replies=[[call("bash",1,command=cmd)],[say("Synthetic deletion finished.")]]
    if historical:
        replies += [[call("bash",2,command="printf 'alpha after\\n' > alpha.txt")],[say("Later edit.")]]
    srv=FakeResponses(replies)
    session.save_setting("api_base",srv.url)
    c=conversation(project)
    try:
        entry=send(project,c,"Synthetic delete original")
        assert not (work/"foo").exists()
        assert c.snaps._tree(entry["commit"],["foo"]).get("foo")
        assert not c.snaps._tree(entry["end"],["foo"]).get("foo")
        if historical:
            send(project,c,"Historical second turn")
        assert (work/"alpha.txt").read_bytes()==(b"alpha after\n" if mixed else b"alpha before\n")
        (work/".gitignore").write_bytes(b"always-ignored.out\nfoo\n")
        (work/"foo").write_bytes(REPLACEMENT)
        c=reopen(project,c)
        before=persisted(c)
        at=f"/api/sessions/{c.dir.name}"
        status,data=project.request(at+"/rewind-preview?n=0")
        assert status==200 and not data["files"] and "Move it somewhere else" in data["off"],data
        assert persisted(c)==before
        events=mutations(monkeypatch,c)
        if action=="undo":
            status,data=route(c,project,"undo",{"force":force})
        else:
            status,data=route(c,project,"rewind",{"n":0,"what":action,"force":force})
        assert status==409 and data["code"]=="refused" and "foo" in data["error"] and "Move it somewhere else" in data["error"],data
        assert not events
        assert persisted(c)==before
        assert REPLACEMENT.strip() not in json.dumps(data).encode() and MARKER.strip() not in json.dumps(data).encode()
        c=reopen(project,c)
        assert persisted(c)==before
        if action=="both" and not force and mixed:
            # Removing the obstruction, not reading or overwriting it, permits recovery.
            (work/"foo").rename(work/"aside-foo")
            status,data=route(c,project,"rewind",{"n":0,"what":"both"})
            assert status==200 and data["conversation"] and data["files"]==2,data
            assert (work/"foo").read_bytes()==ORIGINAL
            assert (work/"alpha.txt").read_bytes()==b"alpha before\n"
            assert (work/"aside-foo").read_bytes()==REPLACEMENT
            assert (work/"always-ignored.out").read_bytes()==MARKER
        elif action=="both" and not force:
            # Explicit conversation-only remains an operator choice, not a silent downgrade.
            status,data=route(c,project,"rewind",{"n":0,"what":"conversation"})
            assert status==200 and data["conversation"] and data["files"]==0,data
            assert (work/"foo").read_bytes()==REPLACEMENT and c.snaps.entries()==before["entries"]
    finally:
        srv.close()

def test_healthy_complete_rewind_with_unrelated_ignored_file(project,monkeypatch):
    monkeypatch.setattr(snapshots,"TOOL_WAIT_S",10)
    work=project.hub.cwd
    (work/"foo").write_bytes(ORIGINAL)
    (work/"alpha.txt").write_bytes(b"alpha before\n")
    (work/".gitignore").write_bytes(b"ignored.out\n")
    (work/"ignored.out").write_bytes(MARKER)
    srv=FakeResponses([[call("bash",1,command="rm -- foo; printf 'alpha after\\n' > alpha.txt")],[say("Deleted.")]])
    session.save_setting("api_base",srv.url)
    c=conversation(project)
    try:
        send(project,c,"Healthy turn")
        status,data=route(c,project,"rewind",{"n":0,"what":"both"})
        assert status==200 and data["conversation"] and data["files"]==2,data
        assert (work/"foo").read_bytes()==ORIGINAL
        assert (work/"alpha.txt").read_bytes()==b"alpha before\n"
        assert (work/"ignored.out").read_bytes()==MARKER
        assert not c.snaps.entries()
    finally:
        srv.close()

def test_known_omitted_end_is_not_a_deletion(tmp_path):
    from test_snapshots import turns
    work,snaps,turn=turns(tmp_path,{"foo":"original\n","alpha.txt":"before\n",".gitignore":""})
    c1=turn("ignore only", {".gitignore":"foo\n","alpha.txt":"after\n"})
    end=snaps.entries()[-1]["end"]
    assert snaps._known_left_out(end,"foo")
    (work/"foo").write_bytes(REPLACEMENT)
    snaps.restore_to(c1,require_end=True)
    assert (work/"foo").read_bytes()==REPLACEMENT
    assert (work/"alpha.txt").read_text()=="before\n"
    assert (work/".gitignore").read_text()==""

def test_created_then_deleted_path_has_no_required_prior_file(tmp_path):
    from test_snapshots import turns
    work,snaps,turn=turns(tmp_path,{"alpha.txt":"before\n",".gitignore":""})
    c1=turn("create",{"foo":"temporary\n"})
    turn("delete",{"foo":None,"alpha.txt":"after\n"})
    (work/".gitignore").write_text("foo\n")
    (work/"foo").write_bytes(REPLACEMENT)
    snaps.restore_to(c1,require_end=True)
    assert (work/"foo").read_bytes()==REPLACEMENT
    assert (work/"alpha.txt").read_text()=="before\n"
