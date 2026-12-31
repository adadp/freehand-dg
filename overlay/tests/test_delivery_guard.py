import json
from pathlib import Path
import pytest

from freehand import delivery_guard as dg

ORACLE = json.loads(Path(__file__).with_name("DG1-Freehand-Acceptance.json").read_bytes())

class Issuer:
    """Only the tests can supply trusted synthetic grants."""
    def __init__(self, knobs):
        self.knobs = knobs
        self.used = False

    def reserve(self, name, mode, limits):
        k = self.knobs
        if (name != "DEMO.2" or mode not in ("work", None) or self.used
                or not k.get("available_once", True) or not k.get("candidate_matches", True)
                or k.get("remaining_ms", 1200000) <= 0):
            return None
        ceilings = dg.Limits(k.get("remaining_ms", 1200000), 6, 10, 0)
        if limits is not None and not limits.within(ceilings):
            return None
        self.used = True
        return dg.Grant("work", ceilings, "Check the boundary.")

@pytest.mark.parametrize("case", ORACLE["dispatch"], ids=lambda c: c["id"])
def test_dispatch_oracles(case):
    k = case["override"]
    controls = dict(dg.CONTROLS, scope=k.get("scope_control", "enforced"),
                    timer=k.get("timer", "enforced"))
    p = dg.parse(case["input"], direct=k.get("source", "user") == "user")
    decision = dg.admit(p, core="verified" if k.get("trusted_bundle", True) else None,
                        shadowed=k.get("shadowed", False), idle=k.get("session_idle", True),
                        controls=controls, resolver=Issuer(k))
    assert decision.kind == case["expect"]

@pytest.mark.parametrize("case", ORACLE["timing"], ids=lambda c: c["id"])
def test_timing_oracles(case):
    now = [0]
    run = dg.Run(dg.Limits(3000, 1, int(case["id"] == "T05"), 0), 0,
                 clock=lambda: now[0] * 1_000_000)
    if case["id"] != "T06":
        assert run.reserve("calls")
    if case["id"] == "T05":
        assert run.reserve("tools")
    events = [(case["timer_ms"], "TIMEOUT")]
    if case["terminal_ms"] is not None:
        events.append((case["terminal_ms"], "FINISHED"))
    for ms, candidate in sorted(events, key=lambda a: (a[0], a[1] != "TIMEOUT")):
        now[0] = ms
        run.finish(candidate)
    assert run.outcome == case["expect"]
    assert run.receipt()["overrun_ms"] == case["overrun_ms"]
    assert run.receipt()["calls_started"] == int(case["id"] != "T06")

def test_packaged_skill():
    assert dg.load_core()
    assert dg.load_core().encode("utf-8").startswith(b"---\n")



# The remaining acceptance-policy cases use explicit production fail-closed checks.
POLICY = {c["id"]: c for c in ORACLE["policy"]}

@pytest.mark.parametrize("case", list(POLICY), ids=list(POLICY))
def test_policy_oracles(case):
    import threading
    now = [0]
    r = dg.Run(dg.Limits(3000, 1, 0, 0), 0, clock=lambda: now[0] * 1_000_000)
    review = "/adadp-delivery-guard DG/1 mode=review wall=3s calls=1 tools=0 agents=0"
    if case == "P01":
        assert r.finish("FINISHED")
        b = dg.Run(r.limits, 0, clock=lambda: 0)
        now[0] = 3000
        assert not r.finish("TIMEOUT") and b.outcome is None and r.id != b.id
    elif case == "P02":
        now[0] = 1000
        assert r.finish("CANCELLED")
        now[0] = 3000
        assert not r.finish("TIMEOUT") and r.outcome == "CANCELLED"
    elif case == "P03":
        assert r.reserve("calls") and not r.reserve("calls")
        assert r.outcome == "BUDGET_STOP" and r.started["calls"] == 1
    elif case in ("P04", "P05"):
        assert not r.reserve("agents" if case == "P04" else "tools") and r.outcome == "HOLD"
        assert not r.reserve("calls")
    elif case == "P06":
        # Production has no grant source so two requests cannot start two writers.
        p = dg.parse("/adadp-delivery-guard DG/1 use=DEMO.2")
        outcomes = []
        gate = threading.Barrier(2)
        def contender():
            gate.wait()
            outcomes.append(dg.admit(p, core="ok", idle=True).kind)
        threads = [threading.Thread(target=contender) for _ in range(2)]
        for worker in threads:
            worker.start()
        for worker in threads:
            worker.join(timeout=2)
        assert outcomes == ["HOLD", "HOLD"]
    elif case == "P07":
        assert dg.parse("Earlier receipt:\n" + review + "\nReview it.").kind == "NORMAL"
        assert dg.parse(review + "\nReview it.", direct=False).kind == "INERT"
    elif case == "P08":
        p = dg.parse("/adadp-delivery-guard DG/1 use=DEMO.2")
        assert dg.admit(p, core="ok", idle=True, controls=dict(dg.CONTROLS, scope="enforced"),
                        resolver=Issuer({"candidate_matches": False})).kind == "HOLD"
    elif case in ("P09", "P10"):
        pytest.skip("General project allocation unavailable; inline P09/P10 covered in test_delivery_guard_local.")
    elif case == "P11":
        assert dg.admit(dg.parse(review + " tokens=500\nReview it."), core="ok", idle=True).kind == "HOLD"
    elif case == "P12":
        assert dg.parse(review + "\nOld turn.", direct=False).kind == "INERT"
    elif case in ("P13", "P14"):
        # Independent acceptance cannot be asserted by the model or a successful review.
        assert r.finish("FINISHED") and r.receipt()["acceptance"] == "HOLD"
    elif case == "P15":
        now[0] = 3000
        assert r.finish("TIMEOUT") and not r.finish("FINISHED")
        assert r.receipt()["remote_usage"] == "unknown"
    elif case == "P16":
        assert r.finish("FINISHED") and dg.parse("ordinary chat again").kind == "NORMAL"

def test_auth_package_and_same_name(tmp_path, monkeypatch):
    import shutil
    from freehand import delivery_guard_web as web, session
    home = tmp_path / "משתמש"
    project = tmp_path / "project"
    project.mkdir()
    monkeypatch.setenv("FREEHAND_HOME", str(home))
    assert not web.shadowed(project, False)
    assert not (home / "skills").exists()
    entry = home / "skills" / dg.NAME
    shutil.copytree(dg.ROOT, entry)
    assert not web.shadowed(project, False)
    assert not any(s["model_invocation"] for s in session.skills(project, False))
    original = entry.joinpath("SKILL.md").read_bytes()
    older = b"---\nname: adadp-delivery-guard\nversion: 0.1.1\n---\n"
    entry.joinpath("SKILL.md").write_bytes(older)
    assert web.shadowed(project, False)
    assert entry.joinpath("SKILL.md").read_bytes() == older
    assert dg.ROOT.joinpath("SKILL.md").read_bytes() == original
    entry.joinpath("SKILL.md").write_bytes(original)
    cmd = project / ".freehand" / "commands" / (dg.NAME + ".md")
    cmd.parent.mkdir(parents=True)
    cmd.write_text("untrusted command")
    assert not web.shadowed(project, False)
    assert web.shadowed(project, True)
    assert cmd.read_text() == "untrusted command"

def test_tampered_packaged_upgrade_holds(tmp_path):
    import shutil
    dest = tmp_path / "upgrade"
    shutil.copytree(dg.ROOT, dest)
    dest.joinpath("references/handoff.md").write_text("unexpected")
    core = dg.load_core(dest)
    assert core is None
    assert dg.admit(dg.parse("/adadp-delivery-guard DG/1 probe"), core=core, idle=True).kind == "HOLD"

@pytest.fixture
def endpoint(tmp_path):
    from test_server import Client
    from fakes import FakeResponses, call, say
    from freehand import session
    import threading
    hold, entered = threading.Event(), threading.Event()
    def slow(_):
        entered.set()
        hold.wait(8)
        return [say("LATE ANSWER")]
    provider = FakeResponses([[say("REVIEW ONLY")], [call("bash", 1, command="forbidden")],
                              slow, [say("ORDINARY")]])
    session.save_setting("api_base", provider.url)
    session.save_setting("auth", "none")
    session.save_setting("model", "synthetic")
    session.set_trust(tmp_path / "server", True)  # isolated fixture only
    client = Client(tmp_path / "server")
    status, got = client.request("/api/sessions", {})
    assert status == 200, got
    sid = got["id"]
    def send(text, *, composer=True, **kw):
        fields = {"text": text, **kw}
        if composer:
            fields["dg_composer"] = text
        return client.request(f"/api/sessions/{sid}/message", fields,
                              headers={"Origin": client.base, "Sec-Fetch-Site": "same-origin"})
    yield client, sid, send, provider, entered, hold
    hold.set()
    client.close()
    provider.close()

def terminal(client, sid, outcome, *, calls=None):
    from repl_driver import wait_until
    c = client.hub.controller(sid)
    def get():
        return next((e["receipt"] for e in reversed(c.buffer)
                     if e.get("type") == "turn_end" and e.get("source") == "freehand-host"
                     and e.get("receipt", {}).get("outcome") == outcome
                     and (calls is None or e["receipt"].get("calls_started") == calls)), None)
    wait_until(get, what=f"Delivery Guard terminal {outcome}")
    return get()

def test_probe_replay_attachments_and_review_through_http(endpoint):
    from freehand import export
    from repl_driver import wait_until
    client, sid, send, server, _, _ = endpoint
    route = f"/api/sessions/{sid}/message"
    assert client.request(route, {"text": "/adadp-delivery-guard"}, token=False)[0] == 403
    assert send("/adadp-delivery-guard")[0] == 200
    assert terminal(client, sid, "PROBE")["calls_started"] == 0
    assert send("DG/1 invoke=adadp-delivery-guard probe")[0] == 200
    assert send("/adadp-delivery-guard DG/1 use=DEMO.2")[0] == 200
    assert send("/adadp-delivery-guard DG/1 probe", composer=False)[0] == 200
    request = "DG/1 invoke=adadp-delivery-guard mode=review wall=5s calls=1 tools=0 agents=0\nOnly this text."
    assert send(request, dg_attachments=True)[0] == 409
    assert server.requests == []
    assert send(request)[0] == 200
    review = terminal(client, sid, "FINISHED")
    assert review["acceptance"] == "HOLD" and review["calls_started"] == 1
    assert review["usage"]["gross_tokens"] == 1050
    sent = server.requests[0]
    assert sent["tools"] == [] and len(sent["input"]) == 1
    assert sent["input"][0]["content"][0]["text"] == "Only this text."
    assert sent["instructions"].startswith(dg.load_core())
    assert "delivery-guard.json" not in sent["instructions"]
    c = client.hub.controller(sid)
    wait_until(lambda: not c.busy, what="review idle")
    assert not c.agent.items
    journal = list(export.journal(c.dir))
    assert any(e.get("kind") == "delivery_guard_receipt" and e.get("reply") == "REVIEW ONLY" for e in journal)
    assert any(e.get("kind") == "assistant" and e.get("plain") for e in export.timeline(c.dir))
    assert any(e.get("type") == "assistant" and e.get("plain") for e in c.buffer)
    assert send(request)[0] == 200
    assert terminal(client, sid, "HOLD", calls=1)
    wait_until(lambda: not c.busy, what="tool request withheld")
    assert len(server.requests) == 2

def test_http_first_token_timeout_and_cleanup_does_not_leak(endpoint):
    from repl_driver import wait_until
    client, sid, send, server, entered, release = endpoint
    server.script = server.script[2:]
    request = "/adadp-delivery-guard DG/1 mode=review wall=1s calls=1 tools=0 agents=0\nOnly this text."
    assert send(request)[0] == 200 and entered.wait(3)
    assert send("ordinary input", composer=False)[0] == 409
    receipt = terminal(client, sid, "TIMEOUT")
    assert receipt["calls_started"] == 1 and receipt["cancel"] == "requested"
    assert receipt["local_cleanup"] == "pending" and receipt["remote_usage"] == "unknown"
    c = client.hub.controller(sid)
    release.set()
    wait_until(lambda: not c.busy, what="isolated review cleanup")
    assert not any(e.get("text") == "LATE ANSWER" for e in c.buffer)
    assert not c.agent.items
    assert send("ordinary input", composer=False)[0] == 200
    wait_until(lambda: len(server.requests) == 2 and not c.busy, what="ordinary turn without review")
    assert all("Host facts: standalone review" not in str(req) for req in server.requests[1:])



@pytest.mark.parametrize("raw, sent, attachment", [
    (" /adadp-delivery-guard DG/1 probe", "/adadp-delivery-guard DG/1 probe", False),
    ("\t/adadp-delivery-guard DG/1 probe", "/adadp-delivery-guard DG/1 probe", False),
    ("\nDG/1 invoke=adadp-delivery-guard probe", "DG/1 invoke=adadp-delivery-guard probe", False),
    (" \tDG/1 invoke=adadp-delivery-guard probe", "DG/1 invoke=adadp-delivery-guard probe", True),
    ("ordinary message", "/adadp-delivery-guard DG/1 probe", False),
    ("/adadp-delivery-guard DG/1 probe", "ordinary message", False),
], ids=["space", "tab", "newline", "attachment", "raw-ordinary", "transport-ordinary"])
def test_guarded_composer_ambiguity_is_local(endpoint, raw, sent, attachment):
    client, sid, _, provider, _, _ = endpoint
    status, result = client.request(f"/api/sessions/{sid}/message",
        {"text": sent, "dg_composer": raw, "dg_attachments": attachment},
        headers={"Origin": client.base, "Sec-Fetch-Site": "same-origin"})
    assert status == 409 and "HOLD" in str(result)
    assert not client.hub.controller(sid).busy and not provider.requests


@pytest.mark.parametrize("configured, expected", [(500, 500), (8000, 3000), (None, 3000), (0, 1)])
def test_guarded_idle_timeout_clamps_original_configuration(configured, expected):
    from types import SimpleNamespace
    from freehand import delivery_guard_web as web
    run = dg.Run(dg.Limits(3000, 1, 0, 0), 0, clock=lambda: 0)
    cfg = {"stream_idle_timeout_ms": configured}
    # Supply the admitted controller identity now required at the transport boundary.
    state = SimpleNamespace(run=run, cwd=None, directory=Path("synthetic"))
    state.c = SimpleNamespace(lock=run.lock, cwd=state.cwd, dir=state.directory, delivery_guard=state)
    transport = web.ReviewTransport(cfg, state)
    transport._dg_before_dispatch()
    assert transport.cfg["stream_idle_timeout_ms"] == expected
    assert cfg["stream_idle_timeout_ms"] == configured


@pytest.mark.parametrize("block, action, fail_write", [
    ("delivery_guard_started", "timeout", False),
    ("delivery_guard_receipt", "timeout", False),
    ("delivery_guard_receipt", "cancel", False),
    ("delivery_guard_receipt", "timeout", True),
    ("delivery_guard_receipt", "success", True),
    ("delivery_guard_cleanup", "timeout", True),
], ids=["admission", "terminal", "manual", "failed-terminal", "failed-success", "failed-cleanup"])
def test_guarded_stop_and_receipt_independent_of_journal(endpoint, monkeypatch, block, action, fail_write):
    import threading
    import time
    from freehand import delivery_guard_web as web, export
    from repl_driver import wait_until

    client, sid, send, provider, _, _ = endpoint
    c = client.hub.controller(sid)
    writing, flush, started, cancelled = [threading.Event() for _ in range(4)]
    stamp = {}
    original = c.agent.journal

    def write(kind, **data):
        if kind == block:
            writing.set()
            assert flush.wait(10)
            if fail_write:
                raise OSError("synthetic journal failure")
        return original(kind, **data)

    def reply(self, *_):
        assert self.state.run.reserve("calls")
        if action == "success":
            return "DO NOT SHOW UNSAVED ANSWER"
        def abort():
            stamp["abort"] = time.monotonic_ns()
            cancelled.set()
        self._set_abort(abort)
        started.set()
        assert cancelled.wait(8)
        return "DO NOT SHOW LATE ANSWER"

    monkeypatch.setattr(c.agent, "journal", write)
    monkeypatch.setattr(web.ReviewTransport, "reply", reply)
    wall = "3s" if action in ("success", "cancel") or block == "delivery_guard_receipt" and not fail_write else "1s"
    request = f"/adadp-delivery-guard DG/1 mode=review wall={wall} calls=1 tools=0 agents=0\nOnly this text."
    try:
        assert send(request)[0] == 200
        review = c.delivery_guard
        run = review.run
        if action == "cancel":
            assert started.wait(3)
            c.interrupt()
        assert writing.wait(5)
        if action == "success":
            assert not any(e.get("type") == "assistant" for e in c.buffer)
        else:
            outcome = "CANCELLED" if action == "cancel" else "TIMEOUT"
            first = terminal(client, sid, outcome)
            assert first["run"] == run.id and first["local_cleanup"] == "pending"
            assert first["remote_usage"] == "unknown"
            assert c.delivery_guard.transport._cancel.is_set()
            if block != "delivery_guard_started":
                assert cancelled.is_set()
                print(f"{block}/{outcome}: decision={first['elapsed_ms']} ms; "
                      f"abort signal={(stamp['abort']-run.received_ns)//1000000} ms; terminal before barrier release")
            assert c.busy and send("ordinary input", composer=False)[0] == 409
        assert not provider.requests
    finally:
        flush.set()
    wait_until(lambda: not c.busy, what="guarded cleanup")
    live = [e for e in c.buffer if e.get("type") in ("turn_end", "dg_receipt_update")
            and (e.get("receipt") or {}).get("run") == run.id]
    assert all("DO NOT SHOW" not in str(e) for e in c.buffer)
    assert len([e for e in live if e["type"] == "turn_end"]) == 1
    if fail_write:
        assert live[-1]["receipt"]["persistence"] == "failed"
        if action == "success":
            assert live[-1]["receipt"]["acceptance"] == "HOLD"
        else:
            assert live[-1]["receipt"]["outcome"] != "HOLD"
    if not fail_write:
        rows = [e for e in export.timeline(c.dir) if (e.get("receipt") or {}).get("run") == run.id]
        assert len(rows) == 1 and rows[0]["source"] == "freehand-host"
        assert rows[0]["receipt"]["local_cleanup"] == "finished"
        assert rows[0]["receipt"]["elapsed_ms"] == live[0]["receipt"]["elapsed_ms"]
        assert "Local cleanup: finished" in export.export_html(c.dir)
        assert live[-1]["receipt"]["local_cleanup"] == "finished"
    else:
        rows = [e for e in export.timeline(c.dir) if (e.get("receipt") or {}).get("run") == run.id]
        if block == "delivery_guard_cleanup":
            assert len(rows) == 1 and rows[0]["receipt"]["local_cleanup"] == "pending"


def test_guarded_http_does_not_send_prior_context_or_attachment(endpoint):
    from freehand import export
    from repl_driver import wait_until
    client, sid, send, provider, _, _ = endpoint
    c = client.hub.controller(sid)
    c.agent.prompt += "\nPROJECT_CONTEXT_SENTINEL"
    c.agent.items.append(c.agent.provider.user([
        {"type": "input_text", "text": "PRIOR_SESSION_SENTINEL"},
        {"type": "input_image", "image_url": "data:image/png;base64,PRIOR_IMAGE_SENTINEL"},
    ]))
    request = "/adadp-delivery-guard DG/1 mode=review wall=3s calls=1 tools=0 agents=0\nOnly the isolated body."
    for mode in ("work", "verify"):
        assert send(request.replace("mode=review", f"mode={mode}"))[0] == 200
    assert send(request.replace("wall=3s", "wall=3s tokens=25"))[0] == 200
    wait_until(lambda: not c.busy, what="hard cap refusal settled")
    assert send(request + " CURRENT_ATTACHMENT_SENTINEL", dg_attachments=True)[0] == 409
    assert not provider.requests
    assert send(request)[0] == 200
    terminal(client, sid, "FINISHED")
    wait_until(lambda: not c.busy)
    found, = provider.requests
    assert found["tools"] == [] and len(found["input"]) == 1
    assert found["input"][0]["content"][0]["text"] == "Only the isolated body."
    assert all(marker not in json.dumps(found) for marker in (
        "PROJECT_CONTEXT_SENTINEL", "PRIOR_SESSION_SENTINEL", "PRIOR_IMAGE_SENTINEL", "CURRENT_ATTACHMENT_SENTINEL"))
    rows = [e for e in export.timeline(c.dir) if e.get("source") == "freehand-host"]
    assert len([e for e in rows if e["receipt"]["outcome"] == "HOLD"]) == 3


def test_guarded_controller_stale_timer_and_idempotent_orphan_recovery(endpoint, monkeypatch):
    import threading
    from freehand import export, delivery_guard_web as web
    from repl_driver import wait_until
    client, sid, send, provider, _, _ = endpoint
    c = client.hub.controller(sid)
    active, arrived, finish = [], threading.Event(), threading.Event()

    def reply(self, *_):
        active.append(self.state)
        if len(active) == 2:
            arrived.set()
            assert finish.wait(5)
        return "Synthetic reply."

    monkeypatch.setattr(web.ReviewTransport, "reply", reply)
    request = "/adadp-delivery-guard DG/1 mode=review wall=3s calls=1 tools=0 agents=0\nOnly this text."
    assert send(request)[0] == 200
    wait_until(lambda: bool(active) and not c.busy)
    first = active[0]
    assert first.run.outcome == "FINISHED"
    assert send(request)[0] == 200
    try:
        assert arrived.wait(2)
        first.expire()
        assert active[1].run.outcome is None and not active[1].transport._cancel.is_set()
    finally:
        finish.set()
    wait_until(lambda: not c.busy)
    c.agent.journal("delivery_guard_started", source="freehand-host", run="synthetic-orphan")
    web.recover(c)
    web.recover(c)
    rows = [e["receipt"] for e in export.timeline(c.dir)
            if (e.get("receipt") or {}).get("run") == "synthetic-orphan"]
    assert len(rows) == 1 and rows[0]["outcome"] == "INCOMPLETE"
    assert rows[0]["local_cleanup"] == "unknown" and rows[0]["acceptance"] == "HOLD"
    assert not provider.requests


@pytest.mark.parametrize("separator", ["\u2028", "\u2029", "\ufeff", "\t"], ids=["ls", "ps", "bom", "tab"])
@pytest.mark.parametrize("marked", [True, False], ids=["marked", "plain"])
def test_guard_suspected_separator_never_dispatches(endpoint, separator, marked):
    client, sid, send, provider, _, _ = endpoint
    c = client.hub.controller(sid)
    request = "/adadp-delivery-guard" + separator + "DG/1 probe"
    status, result = send(request, composer=marked)
    assert status == 409 and "HOLD" in str(result)
    assert not c.busy and not provider.requests


def test_guard_marked_normal_text_never_dispatches(endpoint):
    client, sid, send, provider, _, _ = endpoint
    assert send("synthetic message with guard metadata")[0] == 409
    assert not client.hub.controller(sid).busy and not provider.requests


@pytest.mark.parametrize("manual", [False, True], ids=["timeout", "manual"])
def test_guard_marker_write_cannot_delay_terminal(endpoint, monkeypatch, manual):
    import threading
    import time
    from freehand import session
    from repl_driver import wait_until
    client, sid, send, provider, _, _ = endpoint
    c = client.hub.controller(sid)
    path = c.dir / ".state" / "workbench.json"
    session._atomic_write_json(path, {"outcome": "replied", "turn_id": "old-turn"})
    c.suggestion_turn = "old-turn"
    write, release, result = threading.Event(), threading.Event(), []
    original = session._atomic_write_json

    def delayed(p, value):
        if p == path and "turn_id" not in value:
            write.set()
            assert release.wait(8)
        return original(p, value)

    monkeypatch.setattr(session, "_atomic_write_json", delayed)
    wall = "3s" if manual else "1s"
    raw = f"/adadp-delivery-guard DG/1 mode=review wall={wall} calls=1 tools=0 agents=0\nSynthetic input."
    request = threading.Thread(target=lambda: result.append(send(raw)), daemon=True)
    request.start()
    try:
        assert write.wait(4)
        review = c.delivery_guard
        # The red build blocks before publishing ownership, not merely before emitting the receipt.
        assert review is not None and c.suggestion_turn is None
        if manual:
            c.interrupt()
        outcome = "CANCELLED" if manual else "TIMEOUT"
        receipt = terminal(client, sid, outcome)
        assert not release.is_set() and receipt["calls_started"] == 0
        assert review.transport._cancel.is_set() and c.busy
        assert c.suggest("old-turn")["status"] == "stale"
        assert send("ordinary input", composer=False)[0] == 409
        before_release = (time.monotonic_ns() - review.run.received_ns) // 1_000_000
        print(f"marker/{outcome}: decision={receipt['elapsed_ms']} ms; notification observed before release={before_release} ms")
    finally:
        release.set()
        request.join(10)
    wait_until(lambda: not c.busy)
    print(f"marker/{outcome}: idle observed={(time.monotonic_ns() - review.run.received_ns) // 1_000_000} ms")
    assert result[0][0] == 200 and not provider.requests
    assert "turn_id" not in json.loads(path.read_text(encoding="utf-8"))
    events = [e for e in c.buffer if e.get("type") == "turn_end" and (e.get("receipt") or {}).get("run") == review.run.id]
    assert len(events) == 1 and events[0]["receipt"]["outcome"] == outcome


def test_guard_command_help_preserves_draft(endpoint, chrome_binary):
    import json
    from freehand import delivery_guard as dg
    from test_web_e2e import CDPPage
    client, sid, _, provider, _, _ = endpoint
    raw = "/adadp-delivery-guard DG/1"
    page = CDPPage(chrome_binary)
    try:
        page.navigate(client.base + "/?token=" + client.hub.token + "#" + sid)
        page.wait_for("Boolean(view.overview && view.session && view.state)")
        page.eval("""window.helpPosts = [];
            const f = window.fetch;
            window.fetch = (url, options) => {
              if (options?.method === 'POST' && String(url) !== '/api/workbench/state') window.helpPosts.push(String(url));
              return f(url, options);
            }; true""")
        page.eval(f"setInput({json.dumps(raw)}); send().then(() => true)")
        page.wait_for("Boolean(document.querySelector('#notice .dg-help-link'))")
        assert page.eval("input.value") == raw
        posts = page.eval("window.helpPosts")
        page.eval("document.querySelector('#notice .dg-help-link').click()")
        page.wait_for("Boolean(document.querySelector('dialog.dg-help[open]'))")
        assert page.eval("dialog.getAttribute('aria-labelledby')") == "dg-help-title"
        samples = page.eval("Array.from(dialog.querySelectorAll('pre'), node => [node.dir, node.textContent])")
        assert all(direction == "ltr" for direction, _ in samples)
        parsed = [dg.parse(value) for _, value in samples]
        assert [p.kind for p in parsed] == ["PROBE", "PROBE", "REVIEW", "INLINE", "INLINE"] + ["EVIDENCE"] * 9
        assert [p.mode for p in parsed if p.kind == "EVIDENCE"] == [
            "seal", "seal", "status", "approve", "checkwash", "checkwashrun", "acknowledge", "offscript", "export"]
        assert page.eval("input.value") == raw
        page.eval("window.freehandLanguage('he')")
        page.wait_for("document.getElementById('dg-help-title').textContent.includes('עזרה')")
        assert page.eval("Array.from(dialog.querySelectorAll('pre'), node => [node.dir, node.textContent])") == samples
        page.eval("window.freehandLanguage('en')")
        page.eval("dialog.querySelector('button').click()")
        page.wait_for("!dialog.open")
        page.wait_for("document.activeElement.matches('#notice .dg-help-link')")
        assert page.eval("input.value") == raw
        assert page.eval("window.helpPosts") == posts, page.eval("window.helpPosts")
        page.eval("notice('Other warning')")
        assert not page.eval("Boolean(document.querySelector('#notice .dg-help-link'))")
        assert not provider.requests
    finally:
        page.close()


@pytest.mark.parametrize("fail", [False, True], ids=["persisted", "memory-only"])
def test_guard_new_stream_during_pending_cleanup_gets_one_receipt(endpoint, monkeypatch, fail):
    import threading
    import time
    from freehand import delivery_guard_web as web, export
    from repl_driver import wait_until
    client, sid, send, provider, _, _ = endpoint
    c = client.hub.controller(sid)
    write, release, aborted = threading.Event(), threading.Event(), threading.Event()
    original = c.agent.journal

    def journal(kind, **fields):
        if kind == "delivery_guard_receipt":
            write.set()
            assert release.wait(8)
            if fail:
                raise OSError("synthetic journal failure")
        return original(kind, **fields)

    def reply(self, *_):
        assert self.state.run.reserve("calls")
        self._set_abort(aborted.set)
        assert aborted.wait(5)
        return "UNACCEPTED LATE RESULT"

    monkeypatch.setattr(c.agent, "journal", journal)
    monkeypatch.setattr(web.ReviewTransport, "reply", reply)
    request = "/adadp-delivery-guard DG/1 mode=review wall=1s calls=1 tools=0 agents=0\nSynthetic input."
    assert send(request)[0] == 200
    try:
        assert write.wait(5)
        initial = terminal(client, sid, "TIMEOUT")
        run = initial["run"]
        review = c.delivery_guard
        def matching(events):
            return [x["receipt"] for x in events if x.get("source") == "freehand-host"
                    and (x.get("receipt") or {}).get("run") == run]
        assert initial["local_cleanup"] == "pending"
        status, opened = client.request(f"/api/sessions/{sid}")
        assert status == 200 and opened["state"]["busy"]
        assert len(matching(opened["history"])) == 1
        assert matching(opened["history"])[0]["local_cleanup"] == "pending"
        updates = []
        client.events(sid, updates)
        assert len(matching(updates[0]["dg_receipts"])) == 1
        assert matching(updates[0]["dg_receipts"])[0]["elapsed_ms"] == initial["elapsed_ms"]
        assert send("ordinary input", composer=False)[0] == 409
        release_ms = (time.monotonic_ns() - review.run.received_ns) // 1_000_000
    finally:
        release.set()
    wait_until(lambda: any(e.get("type") == "idle" for e in updates), what="second-view idle")
    update, = [e["receipt"] for e in updates if e["type"] == "dg_receipt_update"]
    assert update["run"] == run and update["local_cleanup"] == "finished"
    assert update["elapsed_ms"] == initial["elapsed_ms"] and update["remote_usage"] == "unknown"
    assert update.get("persistence") == ("failed" if fail else None)
    final = matching(client.request(f"/api/sessions/{sid}")[1]["history"])
    assert len(final) == 1 and final[0]["local_cleanup"] == "finished"
    disk = matching(export.timeline(c.dir))
    if fail:
        assert not disk
    else:
        assert "Local cleanup: finished" in export.export_html(c.dir)
        assert len(disk) == 1 and disk[0]["elapsed_ms"] == initial["elapsed_ms"]
    assert not provider.requests
    assert not any("UNACCEPTED LATE RESULT" in str(e) for e in c.buffer)
    print(f"second view {'failed-write' if fail else 'durable'}: decision={initial['elapsed_ms']} ms; "
          f"pending receipt in history and hello before release={release_ms} ms; "
          f"cleanup update stored={update.get('cleanup_elapsed_ms', 'not durable')}")



@pytest.mark.parametrize("fail", [False, True], ids=["persisted", "memory-only"])
def test_guard_ui_malformed_input_and_reopened_receipt(endpoint, chrome_binary, monkeypatch, fail):
    import json as js
    import threading
    import time
    from freehand import delivery_guard_web as web
    from test_web_e2e import CDPPage
    client, sid, _, provider, _, _ = endpoint
    c = client.hub.controller(sid)
    write, release, aborted = threading.Event(), threading.Event(), threading.Event()
    original = c.agent.journal

    def journal(kind, **fields):
        if kind == "delivery_guard_receipt":
            write.set()
            assert release.wait(25)
            if fail:
                raise OSError("synthetic journal failure")
        return original(kind, **fields)

    def reply(self, *_):
        assert self.state.run.reserve("calls")
        self._set_abort(aborted.set)
        assert aborted.wait(8)
        return "DO NOT DISPLAY LATE ANSWER"

    first, second = CDPPage(chrome_binary), None
    url = client.base + "/?token=" + client.hub.token + "#" + sid

    def send_from(page, text):
        page.eval("setInput(" + js.dumps(text) + "); send().then(() => true)")

    try:
        second = CDPPage(chrome_binary)
        first.navigate(url)
        first.wait_for("Boolean(view.overview && view.session && view.state)")
        first.eval("""window.dgSent = []; window.dgFetch = window.fetch;
            window.fetch = (url, init) => {
              if (String(url).endsWith('/message')) {
                const b = JSON.parse(init.body); dgSent.push({text: b.text, raw: b.dg_composer});
              }
              return dgFetch(url, init);
            }; true""")
        for sep in ("\u2028", "\u2029", "\t"):
            raw = "/adadp-delivery-guard" + sep + "DG/1 probe"
            send_from(first, raw)
            first.wait_for("document.getElementById('notice').textContent.includes('HOLD')")
            assert first.eval("input.value") == raw
            assert first.eval("dgSent.length") == 0  # host preview refused before /message
        for raw in ("/adadp-delivery-guard DG/1 probe\n", "DG/1 invoke=adadp-delivery-guard probe\n"):
            before = first.eval("document.querySelectorAll('[data-dg-run]').length")
            send_from(first, raw)
            first.wait_for(f"document.querySelectorAll('[data-dg-run]').length === {before + 1}")
            assert first.eval("dgSent.at(-1)") == {"text": raw.strip(), "raw": raw}
        assert not provider.requests

        monkeypatch.setattr(c.agent, "journal", journal)
        monkeypatch.setattr(web.ReviewTransport, "reply", reply)
        raw = "/adadp-delivery-guard DG/1 mode=review wall=1s calls=1 tools=0 agents=0\nSynthetic input."
        send_from(first, raw)
        assert write.wait(6) and aborted.is_set()
        review = c.delivery_guard
        run = review.run.id
        selector = js.dumps(f'[data-dg-run="{run}"]')
        pending = f"document.querySelector({selector})?.textContent.includes('Local cleanup: pending')"
        first.wait_for(pending)
        second.navigate(url)
        second.wait_for(pending)
        assert second.eval(f"document.querySelectorAll({selector}).length") == 1
        send_from(second, "ordinary input")
        second.wait_for("document.getElementById('notice').textContent.includes('review is active')")
        assert second.eval("input.value") == "ordinary input"
        release_ms = (time.monotonic_ns() - review.run.received_ns) // 1_000_000
        release.set()
        second.wait_for(f"document.querySelector({selector})?.textContent.includes('Local cleanup: finished')")
        second.wait_for("!view.state?.busy")
        text = second.eval(f"document.querySelector({selector}).textContent")
        assert str(review.receipt["elapsed_ms"]) + " ms /" in text
        assert "Remote usage: unknown" in text
        assert ("Receipt persistence failed" in text) == fail
        assert "DO NOT DISPLAY" not in second.eval("document.getElementById('log').textContent")
        assert second.eval(f"document.querySelectorAll({selector}).length") == 1
        assert not provider.requests
        elapsed = (time.monotonic_ns() - review.run.received_ns) // 1_000_000
        print(f"Chrome second view {'memory-only' if fail else 'persisted'}: decision={review.receipt['elapsed_ms']} ms; "
              f"visible pending before release={release_ms} ms; finished observed={elapsed} ms")
    finally:
        release.set()
        if second is not None:
            second.close()
        first.close()


def test_descriptor_matches_shipped_parser_and_controls():
    descriptor = json.loads((dg.ROOT / "delivery-guard.json").read_bytes())
    syntax = descriptor["syntax"]
    assert descriptor["protocol"] == "DG/1" and descriptor["version"] == dg.VERSION
    assert descriptor["default"] == "off"
    assert set(syntax["fields"]) == dg.FIELDS
    assert set(syntax["capabilities"]) == set(dg.CONTROLS)
    assert descriptor["probe_capability_status"] == dg.CONTROLS
    assert set(descriptor["minimum_controls"]) == dg.BASE
    assert syntax["wall_units"] == ["s", "m"]
    assert descriptor["inline"]["allocation_format"] == "milliseconds:host_operations:work_batches"
    assert descriptor["standalone_review"]["maximum_provider_attempts"] == 1
    core = dg.load_core()
    assert core
    for prefix in (syntax["slash"], syntax["direct"]):
        assert dg.admit(dg.parse(prefix + " probe"), core=core, idle=True).kind == "PROBE"
        assert dg.admit(dg.parse(prefix + " use=order.a"), core=core, idle=True).kind == "HOLD"
        for mode, fields in syntax["required_fields"].items():
            values = dict(mode=mode, wall="5s", calls="1", tools="0", agents="0")
            expected = "ADMIT_REVIEW"
            if mode != "review":
                values.update(order="demo", batch="a", allocation="30000:10:5", calls="0", tools="1")
                expected = "ADMIT_INLINE"
            assert values.keys() == set(fields)

            def action(omit=None):
                header = " ".join(f"{k}={v}" for k, v in values.items() if k != omit)
                return dg.admit(dg.parse(prefix + " " + header + "\ntext"), core=core, idle=True).kind

            assert action() == expected
            assert all(action(field) == "HOLD" for field in fields)

def test_guard_review_never_dispatches_paid_cache_refresh(endpoint):
    from freehand import export
    from repl_driver import wait_until
    client, sid, send, provider, _, _ = endpoint
    controller = client.hub.controller(sid)
    controller.agent.cfg["cache_keepalive_s"] = 240
    controller.agent.cfg["cache_keepalive_max"] = 2
    request = "/adadp-delivery-guard DG/1 mode=review wall=5s calls=1 tools=0 agents=0\nOnly this text."
    assert send(request)[0] == 200
    receipt = terminal(client, sid, "FINISHED")
    wait_until(lambda: not controller.busy, what="guard review idle")
    assert receipt["calls_dispatched"] == 1 and len(provider.requests) == 1
    assert not any(row.get("kind") == "cache_keepalive" for row in export.journal(controller.dir))
    assert not controller.agent.meta.get("cache_keepalive_cost_usd")
    assert controller.agent.cfg["cache_keepalive_s"] == 240

def test_guarded_model_change_waits_for_cleanup(endpoint):
    from repl_driver import wait_until

    client, sid, send, provider, entered, hold = endpoint
    c = client.hub.controller(sid)
    provider.script[0] = provider.script[2]
    request = "/adadp-delivery-guard DG/1 mode=review wall=10s calls=1 tools=0 agents=0\nOnly this text."
    try:
        assert send(request)[0] == 200
        assert entered.wait(5)
        review = c.delivery_guard
        assert client.request(f"/api/sessions/{sid}/config", {"key": "model", "value": "next-model"})[0] == 200
        assert c.pending["model"] == "next-model"
        assert c.agent.cfg["model"] == review.transport.cfg["model"] == "synthetic"
        assert len(provider.requests) == 1 and provider.requests[0]["model"] == "synthetic"
    finally:
        hold.set()
    terminal(client, sid, "FINISHED")
    wait_until(lambda: not c.busy and c.agent.cfg["model"] == "next-model")
    assert not c.pending and c.delivery_guard is None
    assert len(provider.requests) == 1
