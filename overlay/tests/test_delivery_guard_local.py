"""P09/P10 on the existing guarded composer route. No live provider or real profile."""
import json

import pytest

from freehand import delivery_guard as dg, delivery_guard_local as local
from repl_driver import wait_until
from test_delivery_guard import endpoint as dg_endpoint, terminal
from test_web_e2e import CDPPage

endpoint = dg_endpoint

COMMAND = "/adadp-delivery-guard DG/1"


def message(mode, batch, body, budget="60000:30:20", order="P09"):
    return (f"{COMMAND} mode={mode} order={order} batch={batch} wall=10s calls=0 tools=1 agents=0"
            f" allocation={budget}\n" + json.dumps(body))


def change(value):
    return {"baseline": "setting=original\nneighbor=unchanged", "find": "setting=original",
            "replace": "setting=" + value, "expected": "setting=correct\nneighbor=unchanged"}


class Composer:
    def __init__(self, endpoint, browser):
        self.client, self.sid, _, self.provider, _, _ = endpoint
        self.dir = self.client.hub.controller(self.sid).dir
        self.page = CDPPage(browser)
        self.open()

    def open(self):
        self.page.navigate(self.client.base + "/?token=" + self.client.hub.token + "#" + self.sid)
        self.page.wait_for("typeof view !== 'undefined' && Boolean(view.overview && view.session && view.state && !sessionReady)")

    def send(self, text):
        c = self.client.hub.controller(self.sid)
        history = {e.get("receipt", {}).get("run") for e in c.buffer}
        self.page.wait_for("!view.sending && !view.state.busy && !sessionReady")
        self.page.eval("setInput(" + json.dumps(text) + "); grow(); true")
        self.page.wait_for("routeResult !== null && routeKey === routeIdentity(routeInput())")
        assert self.page.eval("routeResult.route") in ("WORK", "VERIFY", "PROBE", "REVIEW", "EVIDENCE")
        self.page.eval("send().then(() => true)")
        def new_receipt():
            return next((e["receipt"] for e in reversed(c.buffer)
                         if e.get("source") == "freehand-host" and e.get("receipt", {}).get("run")
                         not in history and e.get("type") in ("turn_end", "dg_receipt_update")), None)
        wait_until(lambda: new_receipt() and not c.busy, what="local receipt and idle")
        return new_receipt()

    def restart_controller(self):
        # A fresh controller reads the on-disk journal; no progress objects survive.
        self.client.hub.controllers.pop(self.sid)
        self.open()

    def close(self):
        self.page.close()


@pytest.mark.parametrize("second", ["wrong-again", "correct"])
def test_p09_two_distinct_repairs_and_exact_check_reuse(endpoint, chrome_binary, second):
    ui = Composer(endpoint, chrome_binary)
    try:
        first = ui.send(message("work", "a", change("wrong")))
        assert first["outcome"] == "FINISHED" and first["tools_started"] == 1
        digest = first["local_operation"]["candidate"]
        assert "text" not in first["local_operation"]
        fail = ui.send(message("verify", "a", {"candidate": digest}))
        assert fail["local_operation"]["passed"] is False
        repeated = ui.send(message("work", "new-label", change("wrong")))
        assert repeated["tools_started"] == 0 and "Unchanged candidate" in repeated["reason"]
        ui.restart_controller()
        reused = ui.send(message("verify", "a", {"candidate": digest}))
        assert reused["candidate_result"]["check_run"] == fail["run"] and reused["tools_started"] == 0
        second_candidate = ui.send(message("work", "b", change(second)))
        result = ui.send(message("verify", "b", {"candidate": second_candidate["local_operation"]["candidate"]}))
        assert result["local_operation"]["passed"] is (second == "correct")
        third = ui.send(message("work", "c", change("different")))
        if second != "correct":
            assert "two distinct repairs" in result["stall"]
            assert third["outcome"] == "HOLD" and "Stall" in third["reason"] and third["tools_started"] == 0
        else:
            assert result["acceptance"] == "HOLD" and "already passed" in third["reason"]
        assert ui.provider.requests == []
        entries = local.entries(ui.dir, "P09")
        assert entries[1]["text"] == "setting=wrong\nneighbor=unchanged"
    finally:
        ui.close()


def test_p09_two_unclosed_batches_allow_independent_check(endpoint, chrome_binary):
    ui = Composer(endpoint, chrome_binary)
    try:
        a = ui.send(message("work", "a", change("wrong")))
        b = ui.send(message("work", "b", change("correct")))
        assert a["outcome"] == b["outcome"] == "FINISHED"
        assert "two batches await checks" in b["stall"]
        held = ui.send(message("work", "c", change("different")))
        assert "two unclosed" in held["reason"] and held["tools_started"] == 0
        stale = ui.send(message("verify", "b", {"candidate": a["local_operation"]["candidate"]}))
        assert stale["outcome"] == "HOLD" and stale["tools_started"] == 0
        passed = ui.send(message("verify", "b", {"candidate": b["local_operation"]["candidate"]}))
        assert passed["local_operation"]["passed"] is True and passed["acceptance"] == "HOLD"
        assert ui.provider.requests == []
    finally:
        ui.close()


def test_p10_70_85_100_cumulative_wall_with_fresh_controller(endpoint, chrome_binary, monkeypatch):
    from freehand.runtime.agent import Agent
    now = [0]
    charge = [700]
    start = dg.Run.__init__
    journal = Agent.journal

    def init_run(self, limits, received_ns, *, clock=None, lock=None):
        start(self, limits, now[0], clock=lambda: now[0], lock=lock)

    def record(self, kind, **values):
        journal(self, kind, **values)
        if kind == local.EVENT:
            now[0] += charge[0] * 1000000

    monkeypatch.setattr(dg.Run, "__init__", init_run)
    monkeypatch.setattr(Agent, "journal", record)
    ui = Composer(endpoint, chrome_binary)
    try:
        def send(mode, batch, body):
            return ui.send(message(mode, batch, body, budget="1000:20:20", order="P10"))

        a = send("work", "a", change("wrong"))
        assert a["allocation"]["percent"] == 70 and a["allocation"]["warning"]
        ui.restart_controller()
        charge[0] = 150
        b = send("work", "b", change("correct"))
        assert b["allocation"]["percent"] == 85 and not b["allocation"]["warning"]
        ui.restart_controller()
        c = send("work", "c", change("other"))
        assert c["outcome"] == "BUDGET_STOP" and c["tools_started"] == 0
        t = send("verify", "b", {"candidate": b["local_operation"]["candidate"]})
        assert t["outcome"] == "TIMEOUT" and t["allocation"]["percent"] == 100
        assert t["local_operation"]["action"] == "aborted"
        ui.restart_controller()
        blocked = send("verify", "a", {"candidate": a["local_operation"]["candidate"]})
        assert blocked["outcome"] == "BUDGET_STOP" and blocked["tools_started"] == 0
        assert ui.provider.requests == []
    finally:
        ui.close()


def test_inline_receipt_is_local_scoped_and_counted_once(endpoint, chrome_binary):
    ui = Composer(endpoint, chrome_binary)
    try:
        cap = "60000:2:1"
        request = message("work", "a", change("correct"), budget=cap, order="CAP")
        assert endpoint[2](request, composer=False)[0] == 200
        inert = terminal(ui.client, ui.sid, "HOLD")
        assert inert["reason_code"] == "DIRECT_REQUIRED" and inert["tools_started"] == 0
        a = ui.send(request)
        op = a["local_operation"]
        assert not any(w in json.dumps(a) for w in ("setting=correct", "neighbor=unchanged"))
        assert a["calls_dispatched"] == 0 and a["tools_started"] == 1
        changed_budget = ui.send(message("verify", "a", {"candidate": op["candidate"]},
                                         budget="60000:30:20", order="CAP"))
        assert "fixed" in changed_budget["reason"] and changed_budget["tools_started"] == 0
        check = message("verify", "a", {"candidate": op["candidate"]}, budget=cap, order="CAP")
        b = ui.send(check)
        assert b["allocation"]["charged"] == 2 and b["local_operation"]["passed"]
        reused = ui.send(check)
        assert reused["tools_started"] == 0 and reused["candidate_result"]["check_run"] == b["run"]
        # A different conversation cannot verify the first conversation's candidate.
        code, new = ui.client.request("/api/sessions", {})
        assert code == 200
        ui.sid = new["id"]
        ui.open()
        no = ui.send(check)
        assert "No exact candidate" in no["reason"] and no["tools_started"] == 0
        assert ui.provider.requests == []
    finally:
        ui.close()

@pytest.mark.parametrize("method", ["terminal", "web"])
def test_fork_does_not_copy_inline_candidate_or_allocation(endpoint, chrome_binary, method):
    from freehand import session
    from fakes import say

    ui = Composer(endpoint, chrome_binary)
    try:
        ui.provider.script = [[say("An ordinary answer")]]
        assert endpoint[2]("An ordinary question", composer=False)[0] == 200
        wait_until(lambda: len(ui.provider.requests) == 1 and not ui.client.hub.controller(ui.sid).busy,
                   what="ordinary chat turn")
        a = ui.send(message("work", "a", change("correct"), order="FORK"))
        check = message("verify", "a", {"candidate": a["local_operation"]["candidate"]}, order="FORK")
        assert a["outcome"] == "FINISHED"
        original = ui.sid
        # The earlier ordinary turn can be idle before its own checkpoint
        # closes. Settle that authorized journal write before checking fork isolation.
        controller = ui.client.hub.controller(original)
        if controller._last_snap is not None:
            assert controller._last_snap.wait(15), "ordinary checkpoint did not settle"
        original_journal = (ui.dir / "log" / "journal.jsonl").read_bytes()
        if method == "terminal":
            branch = session.fork(ui.dir)
            ui.sid = branch.name
        else:
            status, body = ui.client.request(f"/api/sessions/{ui.sid}/branch", {"n": 0})
            assert status == 200
            ui.sid = body["id"]
            branch = ui.client.hub.controller(ui.sid).dir
        ui.open()
        held = ui.send(check)
        assert held["outcome"] == "HOLD" and "No exact candidate" in held["reason"]
        data = (branch / "log" / "journal.jsonl").read_bytes()
        assert b"An ordinary answer" in data
        assert b"local_candidate" not in data and b"setting=correct" not in data
        assert (ui.dir / "log" / "journal.jsonl").read_bytes() == original_journal
        ui.sid = original
        ui.open()
        assert ui.send(check)["local_operation"]["passed"]
        assert len(ui.provider.requests) == 1  # just the ordinary scripted turn
    finally:
        ui.close()


def test_copied_legacy_ledger_has_no_authority_in_another_conversation(tmp_path):
    source = tmp_path / "source"
    clone = tmp_path / "clone"
    unrelated = tmp_path / "unmarked"
    policy = (1000, 12, 12)
    record = dict(kind=local.EVENT, order="trial", batch="a", run="reserved", source="freehand-host",
                  schema=1, phase="reserve", action="work", warning=False, policy=policy)
    admission = dict(kind="delivery_guard_started", source="freehand-host", run="reserved", session="source")
    for dest, rows in ((source, [admission, record]), (clone, [admission, record]), (unrelated, [record])):
        log = dest / "log"
        log.mkdir(parents=True)
        (log / "journal.jsonl").write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
    assert local.Progress.read(local.entries(source, "trial"), policy).pending
    assert local.entries(clone, "trial") == []
    with pytest.raises(local.PolicyHold, match="origin"):
        local.entries(unrelated, "trial")


@pytest.mark.parametrize("damage", ["wrong-batch", "wrong-mode", "negative-wall", "overdrawn-wall",
                                     "false-pass", "duplicate-check", "duplicate-run"])
def test_replay_rejects_inconsistent_accounting(damage):
    policy = (1000, 9, 9)
    candidate = local.fingerprint("candidate")
    expected = local.fingerprint("expected")

    def reserve(run, action, batch="a"):
        return dict(run=run, phase="reserve", action=action, batch=batch,
                    policy=policy, warning=False)

    def finish(record, **values):
        return {**record, "phase": "result", "elapsed_ms": 200, **values}

    a, b = reserve("A", "work"), reserve("B", "verify")
    work = finish(a, candidate=candidate, criterion=expected, baseline=local.fingerprint("base"),
                  text="candidate")
    check = finish(b, candidate=candidate, candidate_batch="a", passed=False)
    history = [a, work, b, check]
    assert local.Progress.read(history, policy).spent == 2
    if damage == "wrong-batch":
        check["batch"] = "b"
    elif damage == "wrong-mode":
        check["action"] = "work"
    elif damage == "negative-wall":
        check["elapsed_ms"] = -1
    elif damage == "overdrawn-wall":
        check["elapsed_ms"] = 801
    elif damage == "false-pass":
        check["passed"] = True
    elif damage == "duplicate-check":
        c = reserve("C", "verify")
        history += [c, {**check, "run": "C"}]
    elif damage == "duplicate-run":
        history += [a]
    with pytest.raises(local.PolicyHold):
        local.Progress.read(history, policy)


def test_interrupted_reservation_holds_after_reopen(endpoint, chrome_binary, monkeypatch):
    from freehand.runtime.agent import Agent

    journal = Agent.journal

    def drop_result(self, kind, **fields):
        if kind == "delivery_guard_receipt" and fields["receipt"].get("local_operation"):
            raise OSError("synthetic result write failure")
        return journal(self, kind, **fields)

    monkeypatch.setattr(Agent, "journal", drop_result)
    ui = Composer(endpoint, chrome_binary)
    try:
        a = ui.send(message("work", "a", change("correct"), order="INTERRUPT"))
        assert a["outcome"] == "ERROR" and a["persistence"] == "failed"
        ui.restart_controller()
        b = ui.send(message("work", "b", change("wrong"), order="INTERRUPT"))
        assert b["outcome"] == "HOLD" and "unreconciled" in b["reason"]
        assert b["tools_started"] == b["calls_dispatched"] == 0
        assert ui.provider.requests == []
        assert [e["phase"] for e in local.entries(ui.dir, "INTERRUPT")] == ["reserve"]
    finally:
        ui.close()


def replay_fixture(case):
    policy = (1000, 9, 9)
    base = local.fingerprint("base")
    expected = local.fingerprint("correct")
    rows = []

    def add(batch, action, warning=False):
        word = {"a": "wrong", "b": "wrong again", "c": "correct"}[batch]
        key = local.fingerprint(word)
        reserve = dict(run=f"r{len(rows)}", batch=batch, action=action, phase="reserve",
                       policy=policy, warning=warning)
        result = {**reserve, "phase": "result", "elapsed_ms": 10}
        if action == "work":
            result.update(candidate=key, criterion=expected, baseline=base, text=word)
        else:
            result.update(candidate=key, candidate_batch=batch, passed=(key == expected))
        rows.extend((reserve, result))

    if case == "failed-stall":
        for b in "abc":
            add(b, "work")
            add(b, "verify")
    elif case == "unchecked-stall":
        for b in "abc":
            add(b, "work")
    elif case == "already-passed":
        add("c", "work")
        add("c", "verify")
        add("a", "work")
    elif case == "early-warning":
        add("a", "work", warning=True)
    elif case == "verify-allowed":
        for b in "ab":
            add(b, "work")
        for b in "ab":
            add(b, "verify")
    else:
        raise AssertionError(case)
    return policy, rows


REPLAY_CASES = {
    "failed-stall": "Stall:",
    "unchecked-stall": "Stall:",
    "already-passed": "already passed",
    "early-warning": "warning evidence",
}


@pytest.mark.parametrize("case", REPLAY_CASES)
def test_replay_matches_live_work_policy(case):
    with pytest.raises(local.PolicyHold, match=REPLAY_CASES[case]):
        policy, history = replay_fixture(case)
        local.Progress.read(history, policy)


def write_framed_history(directory, order, rows):
    path = directory / "log" / "journal.jsonl"
    with path.open("a", encoding="utf-8") as f:
        for row in rows:
            e = dict(row, order=order, session=directory.name, source="freehand-host", schema=1)
            if e["phase"] == "reserve":
                f.write(json.dumps(dict(kind="delivery_guard_started", source="freehand-host",
                                        run=e["run"], session=directory.name)) + "\n")
                outer = dict(e, kind=local.EVENT)
            else:
                text = e.pop("text", None)
                outer = dict(kind="delivery_guard_receipt", source="freehand-host", local_candidate=text,
                             receipt=dict(session=directory.name, scope=local.SCOPE, local_operation=e))
            f.write(json.dumps(outer) + "\n")


def test_framed_history_refuses_invalid_replay_but_reuses_valid_check(endpoint, chrome_binary):
    ui = Composer(endpoint, chrome_binary)
    try:
        for case in [*REPLAY_CASES, "verify-allowed"]:
            _, rows = replay_fixture(case)
            # Real run IDs are unique across orders, not only within one order.
            rows = [dict(row, run=case + "-" + row["run"]) for row in rows]
            write_framed_history(ui.dir, case, rows)
        ui.restart_controller()
        for case, reason in REPLAY_CASES.items():
            held = ui.send(message("verify", "a", {"candidate": local.fingerprint("wrong")},
                                   budget="1000:9:9", order=case))
            assert held["outcome"] == "HOLD" and reason in held["reason"]
            assert held["tools_started"] == held["calls_dispatched"] == 0
        good = ui.send(message("verify", "b", {"candidate": local.fingerprint("wrong again")},
                               budget="1000:9:9", order="verify-allowed"))
        assert good["candidate_result"] == dict(action="reuse", candidate=local.fingerprint("wrong again"),
                                                passed=False, check_run="verify-allowed-r6")
        assert good["tools_started"] == 0 and not ui.provider.requests
    finally:
        ui.close()


def test_fork_journal_is_atomic_and_filters_private_and_incomplete_records(tmp_path):
    import json
    from freehand import delivery_guard_local as local
    source, target = tmp_path / "source.jsonl", tmp_path / "branch.jsonl"
    visible = {"kind": "user", "text": "ordinary message"}
    complete = {"kind": "delivery_guard_receipt", "receipt": {"scope": "review"}}
    rows = [visible, {"kind": local.EVENT, "text": "private candidate"},
            {"kind": "delivery_guard_started"}, {"kind": "delivery_guard_receipt", "receipt": {"scope": local.SCOPE}},
            complete]
    before = b"".join((json.dumps(row) + "\n").encode() for row in rows) + b'{"kind":"assistant","text":"unfinished record"}'
    source.write_bytes(before)
    local.copy_fork_journal(source, target)
    assert target.read_bytes().endswith(b"\n")
    assert [json.loads(line) for line in target.read_bytes().splitlines()] == [visible, complete]
    assert source.read_bytes() == before
    assert sorted(f.name for f in tmp_path.iterdir()) == ["branch.jsonl", "source.jsonl"]
