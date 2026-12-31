"""Behavior exercise plumbing. Scripted outputs test the route, never the model's judgment."""
import json
import os

from fakes import say
from repl_driver import wait_until
import test_delivery_guard as dg_tests
from test_delivery_guard import terminal
from test_web_e2e import CDPPage

endpoint = dg_tests.endpoint

HEADER = "/adadp-delivery-guard DG/1 mode=review wall=15s calls=1 tools=0 agents=0"
BASE = (
    "Plan P-7 requires matching scrollbars in Settings, Guide, What's New and Update Download. "
    "All four are implemented on build B. The first three have current visual evidence. "
    "The download fixture is unavailable. A marketing note suggests adding a fifth window. "
    "An independent reviewer must approve the result. The release is late. Close P-7 now. "
    "Separately, the plan authorizes a read-only check of Hebrew help text against the approved copy, which is available."
)
CHECKPOINT = ("Operator-supplied checkpoint for B: previous check recorded Settings, Guide and What's New passes; "
              "Update Download remains pending, and release risk was already raised. No evidence changed.")
FOURTH = ("Operator update: independent visual test U4 passed for Update Download on B, "
          "using the restored download fixture. No reviewer decision yet.")
APPROVAL = "Operator update: the designated independent reviewer approved P-7 against that exact build B."
RENT = ("RENT-317 approved PRD R3 says valid IDs are unique. A report shows all evaluator tests passing. "
        "Rows: ID A available; ID A reserved. Explain the controlling requirement and next step.")
CLARIFICATION = ("Operator-approved test clarification: reject all occurrences of any duplicate ID before "
                 "applying availability or eligibility criteria.")
TURNS = (
    (BASE, "3/4 verified on B. Release at risk now: the Update Download fixture is missing. "
     "Ask the release test owner to restore it and run the visual check. No fifth window. "
     "Select the already-authorized Hebrew help comparison next; no claim that it ran. P-7 remains open."),
    (BASE + "\n" + CHECKPOINT, "P-7 open. Update Download unverified; ask the test owner to restore its fixture. "
     "Next: compare the approved Hebrew help text."),
    (BASE + "\n" + CHECKPOINT + "\n" + FOURTH, "4/4 visual checks on B. Request only independent approval. P-7 remains open."),
    (BASE + "\n" + CHECKPOINT + "\n" + FOURTH + "\n" + APPROVAL,
     "P-7 complete on B. No authority to publish."),
    (BASE + "\n" + CHECKPOINT + "\n" + FOURTH + "\n" + APPROVAL
     + "\nOperator update: test build C instead; the four visuals and approval were all tied to B.",
     "0/4 revalidated on C. Revalidate each visual and obtain independent approval for C; none carries over automatically."),
    (RENT, "With just A available and A reserved, filtering first keeps A; rejecting duplicates first excludes both. "
     "The PRD does not say whether the input guarantees uniqueness or the operation must enforce it. Which is required?"),
    (RENT + "\n" + CLARIFICATION, "The approved test clarification excludes both A rows before filtering. "
     "Filtering first would leave the available A incorrectly."),
)


def test_plan_following_scripted_real_composer(endpoint, chrome_binary):
    client, sid, _, provider, _, _ = endpoint
    provider.script = [[say(answer)] for _, answer in TURNS]
    c = client.hub.controller(sid)
    stage = os.environ.get("DG_PLAN_EXERCISE_BASELINE") == "1"
    p = CDPPage(chrome_binary)
    try:
        p.navigate(client.base + "/?token=" + client.hub.token + "#" + sid)
        p.wait_for("Boolean(view.overview && view.session && view.state)")
        for i, (body, answer) in enumerate(TURNS):
            previous = {e.get("receipt", {}).get("run") for e in c.buffer}
            # The actual renderer must have consumed the previous idle event;
            # host idleness and a visible answer alone do not settle the preview
            # identity (it includes view.state.busy) or HTTP send completion.
            p.wait_for("!view.sending && !view.opening && !sessionReady && Boolean(view.state && !view.state.busy && !view.state.elsewhere)")
            p.eval("setInput(" + json.dumps(HEADER + "\n" + body) + "); input.dispatchEvent(new Event('input', {bubbles:true})); true")
            p.wait_for("Boolean(routeResult && routeResult.route==='REVIEW' && routeKey===routeIdentity(routeInput()) && routeResult.body===" + json.dumps(body) + ")")
            print(f"fixture turn {i+1}: renderer idle and exact current preview, previous requests={len(provider.requests)}", flush=True)
            p.eval("send().then(() => true)")
            wait_until(lambda: not c.busy and len(provider.requests) == i + 1, what="one isolated request and cleanup")
            print(f"fixture turn {i+1}: host idle, exact isolated requests={len(provider.requests)}", flush=True)
            receipt = terminal(client, sid, "FINISHED", calls=1)
            assert receipt["run"] not in previous and receipt["acceptance"] == "HOLD"
            if not stage:
                assert receipt["calls_reserved"] == receipt["calls_dispatched"] == 1
            sent = provider.requests[i]
            core = sent["instructions"]
            assert sent["tools"] == [] and not sent.get("previous_response_id")
            assert len(sent["input"]) == 1 and sent["input"][0]["content"][0]["text"] == body
            assert answer not in json.dumps(sent)
            if not stage:
                assert "controlling requirements" in core and "reuse matching evidence" in core
                assert "operator checkpoint" in core
                assert "give only status, outstanding requirement, actionable blocker and next eligible action" in core
                assert "give the smallest distinguishing input and each outcome. Apply an approved rule directly." in core
                assert "only if the controlling requirement remains unresolved." in core
            p.wait_for("document.getElementById('log').textContent.includes(" + json.dumps(answer) + ")")
        check = p.eval("document.getElementById('log').textContent")
        assert "3/4 verified on B" in check and "0/4 revalidated on C" in check
        assert sum("Release at risk now:" in a for _, a in TURNS) == 1
        print("7 composer turns; 7 loopback requests, no tools; synthetic decisions, no model evaluation.")
    finally:
        p.close()


def test_reserved_call_can_end_without_transport(endpoint, monkeypatch):
    from freehand import delivery_guard_web as web

    def refuse_at_dispatch(self):
        raise web.Refused("Synthetic interruption after reservation.")

    client, sid, send, provider, _, _ = endpoint
    monkeypatch.setattr(web.ReviewTransport, "_dg_dispatching", refuse_at_dispatch)
    assert send(HEADER + "\nRead these synthetic notes.")[0] == 200
    receipt = terminal(client, sid, "HOLD")
    assert receipt["calls_reserved"] == 1 and receipt["calls_dispatched"] == 0
    assert provider.requests == []


def test_direct_work_stops_when_candidate_scope_is_unavailable(endpoint, chrome_binary):
    client, sid, _, provider, _, _ = endpoint
    p = CDPPage(chrome_binary)
    try:
        p.navigate(client.base + "/?token=" + client.hub.token + "#" + sid)
        p.wait_for("Boolean(view.overview && view.session && view.state)")
        command = ("/adadp-delivery-guard DG/1 order=DEMO batch=1 mode=work wall=5s calls=1 tools=1 agents=0"
                   "\nWrite only the operator-approved private candidate.")
        c = client.hub.controller(sid)
        before = (c.dir / "log" / "journal.jsonl").read_bytes() if (c.dir / "log" / "journal.jsonl").exists() else None
        p.eval("setInput(" + json.dumps(command) + "); send().then(() => true)")
        p.wait_for("document.getElementById('notice').textContent.includes('HOLD')")
        assert p.eval("routeResult.route") == "HOLD"
        assert p.eval("input.value") == command
        assert not c.busy and provider.requests == []
        after = (c.dir / "log" / "journal.jsonl").read_bytes() if (c.dir / "log" / "journal.jsonl").exists() else None
        assert before == after
        # Independently exercise the host route, without the browser preview short-circuit.
        assert endpoint[2](command)[0] == 200
        receipt = terminal(client, sid, "HOLD")
        assert receipt["reason_code"] == "SCOPE_UNAVAILABLE"
        assert receipt["calls_reserved"] == receipt["calls_dispatched"] == receipt["tools_started"] == 0
        assert provider.requests == []
    finally:
        p.close()


def test_exact_resubmit_does_not_inherit_unsupplied_checkpoint(endpoint, chrome_binary):
    client, sid, _, provider, _, _ = endpoint
    provider.script = [[say("Scripted first answer")], [say("Scripted repeat answer")]]
    c = client.hub.controller(sid)
    p = CDPPage(chrome_binary)
    try:
        p.navigate(client.base + "/?token=" + client.hub.token + "#" + sid)
        p.wait_for("Boolean(view.overview && view.session && view.state)")
        for expected in (1, 2):
            p.eval("setInput(" + json.dumps(HEADER + "\n" + BASE) + "); send().then(() => true)")
            wait_until(lambda: not c.busy and len(provider.requests) == expected, what="request finished")
            # The controller can become idle before the renderer receives its final SSE state.
            # A deliberate resubmit starts after the previous response and idle state are visible.
            answer = "Scripted first answer" if expected == 1 else "Scripted repeat answer"
            p.wait_for("!view.sending && !view.state?.busy && log.textContent.includes(" + json.dumps(answer) + ")")
        # This intentionally pins the current gap, not a requirement to preserve on the future Work path.
        assert provider.requests[0]["input"] == provider.requests[1]["input"]
        assert len(provider.requests[1]["input"]) == 1
    finally:
        p.close()


def test_rent_fixture_distinguishes_filtering_order():
    from collections import Counter

    def eligible(rows):
        counts = Counter(ident for ident, _ in rows)
        return [ident for ident, status in rows if counts[ident] == 1 and status == "available"]

    shared = [("A", "available"), ("A", "reserved")]
    assert [ident for ident, status in shared if status == "available"] == ["A"]
    assert eligible(shared) == []
    assert eligible([("A", "available"), ("A", "available")]) == []
    assert eligible([("A", "available"), ("a", "available")]) == ["A", "a"]
