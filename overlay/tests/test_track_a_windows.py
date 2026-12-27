"""Focused Track A regressions: isolated home, real browser and zero live inference."""
import json
import os
import time
from urllib.parse import quote

from freehand import delivery_guard_local as local, export, session
from repl_driver import wait_until
from test_delivery_guard import endpoint as dg_endpoint
from test_delivery_guard_local import Composer, change, message

endpoint = dg_endpoint
BEFORE = os.getenv("FH_TRACK_A_BASELINE") == "1"


def verify(batch, value, **options):
    signature = local.fingerprint("setting=" + value + "\nneighbor=unchanged")
    return message("verify", batch, {"candidate": signature}, **options)


def rows(client, project, title):
    code, state = client.request("/api/state?cwd=" + quote(str(project)))
    assert code == 200
    project_ids = {row["id"] for group in state["projects"] if group["path"] == str(project)
                   for row in group["sessions"]}
    hits = client.request("/api/search?q=" + quote(title))[1]["hits"]
    return project_ids, {s["id"] for s in state["pinned"]}, {s["id"] for s in hits}


def activate(ui, sid):
    ui.sid = sid
    ui.dir = ui.client.hub.controller(sid).dir
    ui.page.eval("openSession(" + json.dumps(sid) + ")")
    ui.page.wait_for("view.session === " + json.dumps(sid) + " && sessionReady === null")


def test_track_a_receipt_only_discovery_and_reuse(endpoint, chrome_binary):
    ui = Composer(endpoint, chrome_binary)
    try:
        project = ui.client.hub.cwd
        sid, directory = ui.sid, ui.dir
        policy = (60000, 30, 20)
        # Prime an empty lookup. Writing a new durable receipt must invalidate it.
        assert sid not in rows(ui.client, project, "Track A Demo")[0]
        a = ui.send(message("work", "a", change("correct"), order="Demo"))
        v = ui.send(verify("a", "correct", order="Demo"))
        assert v["local_operation"]["candidate"] == a["local_operation"]["candidate"]
        assert v["local_operation"]["passed"]
        initial = local.Progress.read(local.entries(directory, "Demo"), policy)
        assert initial.spent == 2 and len(initial.work) == 1
        assert not ui.client.hub.controller(sid).messages()
        if not BEFORE:
            assert session.info(directory)["title"] == "Untitled"
        title = "Track A Demo original"
        assert ui.client.request(f"/api/sessions/{sid}/title", {"title": title})[0] == 200
        assert ui.client.request(f"/api/sessions/{sid}/flag", {"name": "pinned", "on": True})[0] == 200
        blank = ui.client.request("/api/sessions", {})[1]["id"]
        control = ui.client.request("/api/sessions", {})[1]["id"]
        control_dir = ui.client.hub.controller(control).dir
        (control_dir / "messages.json").write_text(json.dumps([{"time": time.time()}]), encoding="utf-8")
        ui.client.hub.controller(control).agent.journal("user", text="Ordinary synthetic fixture", images=0)
        assert ui.client.request(f"/api/sessions/{control}/title", {"title": "Ordinary synthetic"})[0] == 200
        activate(ui, blank)
        present = [sid in group for group in rows(ui.client, project, title)]
        print("DISCOVERY project/pinned/title:", present)
        assert present == [not BEFORE] * 3
        assert control in rows(ui.client, project, "Ordinary synthetic")[0]
        assert blank not in rows(ui.client, project, title)[0]
        if not BEFORE:
            reads = session._guard_activity_in.cache_info()
            rows(ui.client, project, title)
            later = session._guard_activity_in.cache_info()
            assert later.hits > reads.hits and later.misses == reads.misses
            assert sid in {r["id"] for r in session.for_cwd(project)}
            assert sid not in rows(ui.client, project, a["local_operation"]["candidate"])[2]
            sel = f'[data-menu="session:{sid}"]'
            for section in ("project-list", "pinned-list", "session-search"):
                if section == "session-search":
                    ui.page.eval(f"""(() => {{search(true); $('find').value={json.dumps(title)};
                        $('find').dispatchEvent(new Event('input',{{bubbles:true}}));}})()""")
                    ui.page.wait_for("Boolean(view.found && view.found.q === " + json.dumps(title.lower()) + ")")
                else:
                    ui.page.eval("search(false); loadOverview()")
                selector = json.dumps("#" + section + " " + sel)
                ui.page.wait_for("Boolean(document.querySelector(" + selector + "))")
                ui.page.eval("document.querySelector(" + selector + ").closest('.row').click()")
                ui.page.wait_for("view.session === " + json.dumps(sid) + " && sessionReady === null")
                ui.page.wait_for("Boolean(document.querySelector('[data-dg-run=\"" + v["run"] + "\"]'))")
                activate(ui, blank)
                ui.page.eval("search(false)")
            assert ui.client.request(f"/api/sessions/{sid}/flag", {"name": "archived", "on": True})[0] == 200
            project_rows, pins, matches = rows(ui.client, project, title)
            assert sid not in project_rows | pins and sid in matches
            assert sid in {r["id"] for r in ui.client.request("/api/archived?path=" + quote(str(project)))[1]["hits"]}
            assert ui.client.request(f"/api/sessions/{sid}/flag", {"name": "archived", "on": False})[0] == 200
            assert sid in rows(ui.client, project, title)[0]
        activate(ui, sid)
        before = local.entries(directory, "Demo")
        reused = ui.send(verify("a", "correct", order="Demo"))
        assert reused["candidate_result"]["check_run"] == v["run"]
        assert reused["candidate_result"]["candidate"] == v["local_operation"]["candidate"]
        assert local.entries(directory, "Demo") == before
        activate(ui, blank)
        assert ui.send(verify("a", "correct", order="Demo"))["outcome"] == "HOLD"
        branch = session.fork(directory)
        assert not local.entries(branch, "Demo")
        activate(ui, branch.name)
        assert ui.send(verify("a", "correct", order="Demo"))["outcome"] == "HOLD"
        assert any(e.get("text") == "Ordinary synthetic fixture" for e in export.journal(control_dir))
        assert ui.provider.requests == []
    finally:
        ui.close()


def test_track_a_no_charge_is_auditable_and_replayed(endpoint, chrome_binary, monkeypatch):
    from freehand.runtime.agent import Agent

    ui = Composer(endpoint, chrome_binary)
    try:
        demo = ui.send(message("work", "a", change("correct"), order="Demo"))
        checked = ui.send(verify("a", "correct", order="Demo"))
        for batch, text in (("a", "wrong"), ("b", "still-wrong")):
            assert ui.send(message("work", batch, change(text), order="Stall"))["outcome"] == "FINISHED"
            fail = ui.send(verify(batch, text, order="Stall"))
            assert fail["local_operation"]["passed"] is False
            if batch == "a":
                snapshot = local.entries(ui.dir, "Stall")
                repeated = ui.send(message("work", "repeat", change(text), order="Stall"))
                assert repeated["outcome"] == "HOLD" and "Unchanged" in repeated["reason"]
                assert_no_charge(ui, "duplicate 09", "Stall", snapshot, fail, repeated)
        snapshot = local.entries(ui.dir, "Stall")
        stalled = ui.send(message("work", "c", change("another"), order="Stall"))
        assert "Stall" in stalled["reason"]
        assert_no_charge(ui, "stall 12", "Stall", snapshot, fail, stalled)

        budget = "60000:30:1"
        cap = ui.send(message("work", "a", change("correct"), order="Cap", budget=budget))
        snapshot = local.entries(ui.dir, "Cap")
        capped = ui.send(message("work", "b", change("other"), order="Cap", budget=budget))
        assert capped["outcome"] == "BUDGET_STOP"
        assert_no_charge(ui, "cap 14", "Cap", snapshot, cap, capped)

        snapshot = local.entries(ui.dir, "Demo")
        reused = ui.send(verify("a", "correct", order="Demo"))
        assert reused["candidate_result"]["candidate"] == demo["local_operation"]["candidate"]
        assert_no_charge(ui, "reused 06", "Demo", snapshot, checked, reused)
        assert ui.provider.requests == []

        if not BEFORE:
            ui.restart_controller()
            for receipt in (repeated, stalled, capped, reused):
                selector = json.dumps('[data-dg-run="' + receipt["run"] + '"]')
                ui.page.wait_for("Boolean(document.querySelector(" + selector + "))")
                assert "no new local operation reserved" in ui.page.eval(
                    "document.querySelector(" + selector + ").textContent")
                assert "operations" in ui.page.eval("document.querySelector(" + selector + ").textContent")
        journal = Agent.journal

        def drop(self, kind, **fields):
            if kind == "delivery_guard_receipt" and fields["receipt"].get("local_operation"):
                raise OSError("synthetic interruption")
            return journal(self, kind, **fields)
        monkeypatch.setattr(Agent, "journal", drop)
        broken = ui.send(message("work", "a", change("wrong"), order="Interrupted"))
        assert broken["outcome"] == "ERROR"
        ui.restart_controller()
        held = ui.send(message("work", "b", change("other"), order="Interrupted"))
        assert held["outcome"] == "HOLD" and "unreconciled" in held["reason"]
        assert [r["phase"] for r in local.entries(ui.dir, "Interrupted")] == ["reserve"]
        if not BEFORE:
            assert held["local_accounting"] == {"reservation": "not_reserved", "totals": "unknown"}
            assert "allocation" not in held and "allocation" not in broken
    finally:
        ui.close()


def assert_no_charge(ui, label, order, before, previous, receipt):
    assert local.entries(ui.dir, order) == before
    assert receipt["tools_started"] == receipt["calls_dispatched"] == 0
    reservations = sum(row["phase"] == "reserve" for row in before)
    print(label, "reservations", reservations, "previous", previous["allocation"], "receipt", receipt.get("allocation"))
    if BEFORE:
        assert "allocation" not in receipt and "local_accounting" not in receipt
    else:
        assert receipt["local_accounting"] == {"reservation": "not_reserved", "totals": "unchanged"}
        assert {k: v for k, v in receipt["allocation"].items() if k != "warning"} == {
            k: v for k, v in previous["allocation"].items() if k != "warning"}
        saved = next(e["receipt"] for e in export.journal(ui.dir)
                     if (e.get("receipt") or {}).get("run") == receipt["run"])
        assert saved == receipt


def test_track_a_receipt_colors_and_command_help_no_dispatch(endpoint, chrome_binary, monkeypatch):
    from freehand.runtime.agent import Agent

    ui = Composer(endpoint, chrome_binary)
    try:
        a = ui.send(message("work", "a", change("correct"), order="Good"))
        passed = ui.send(verify("a", "correct", order="Good"))
        assert passed["local_operation"]["candidate"] == a["local_operation"]["candidate"]
        ui.send(message("work", "a", change("wrong"), order="Wrong"))
        failed = ui.send(verify("a", "wrong", order="Wrong"))
        held = ui.send(message("work", "b", change("wrong"), order="Wrong"))
        assert held["outcome"] == "HOLD"
        journal = Agent.journal

        def drop(self, kind, **fields):
            if kind == "delivery_guard_receipt" and fields["receipt"].get("local_operation"):
                raise OSError("synthetic result error")
            return journal(self, kind, **fields)
        monkeypatch.setattr(Agent, "journal", drop)
        error = ui.send(message("work", "a", change("wrong"), order="Broken"))
        assert error["outcome"] == "ERROR"
        for lang in ("en", "he"):
            ui.page.eval("freehandLanguage(" + json.dumps(lang) + ")")
            for receipt, cls, label in (
                (passed, ".dg-pass", ("Check: PASS", "בדיקה: עברה")),
                (failed, ".dg-fail", ("Check: FAIL", "בדיקה: נכשלה")),
                (held, None, None), (error, None, None),
            ):
                selector = json.dumps('[data-dg-run="' + receipt["run"] + '"]')
                ui.page.wait_for("Boolean(document.querySelector(" + selector + "))")
                row = "document.querySelector(" + selector + ")"
                if BEFORE:
                    assert ui.page.eval(row + ".classList.contains('err')")
                else:
                    assert ui.page.eval(row + ".classList.contains('dg-error')") == (receipt is error)
                    assert ui.page.eval(row + ".querySelector('.dg-hold').textContent") == (
                        "Acceptance: HOLD" if lang == "en" else "אישור סופי: בהמתנה")
                    if cls:
                        badge = row + ".querySelector(" + json.dumps(cls) + ")"
                        assert ui.page.eval(badge + ".textContent") == label[lang == "he"]
                        assert ui.page.eval(f"getComputedStyle({badge}).color !== getComputedStyle({row}.querySelector('.dg-hold')).color")
            raw = "/adadp-delivery-guard DG/1"
            ui.page.eval("setInput(" + json.dumps(raw) + "); send()")
            ui.page.wait_for("Boolean(document.querySelector('#notice .dg-help-link'))")
            ui.page.eval("document.querySelector('#notice .dg-help-link').click()")
            ui.page.wait_for("Boolean(document.querySelector('dialog.dg-help[open]'))")
            examples = ui.page.eval("[...dialog.querySelectorAll('pre')].map(x=>[x.textContent,x.dir])")
            from freehand.delivery_guard import parse
            assert [parse(text).kind for text, _ in examples] == [
                "PROBE", "PROBE", "REVIEW", "INLINE", "INLINE", *(["EVIDENCE"] * 7)]
            assert [text.splitlines()[0].split("evidence=")[1] for text, _ in examples[5:]] == [
                "seal", "seal", "status", "approve", "checkwash", "offscript", "export"]
            assert "wall=30s" in examples[2][0] and all(direction == "ltr" for _, direction in examples)
            assert ui.page.eval("input.value") == raw
            ui.page.eval("dialog.querySelector('button').click()")
            ui.page.wait_for("!dialog.open")
        assert ui.provider.requests == []
    finally:
        ui.close()
