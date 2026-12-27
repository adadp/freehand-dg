"""Delivery Guard review and the ChatGPT sign-in: offline preview, bounded refresh on explicit Send."""
import json
import threading
import time
from pathlib import Path
from types import SimpleNamespace

import pytest
from fakes import FakeAuth, signed_in_store
from test_delivery_guard import endpoint, terminal  # noqa: F401

from freehand import delivery_guard as dg, delivery_guard_web as web
from freehand.runtime import auth, osutil

REVIEW = "/adadp-delivery-guard DG/1 mode=review wall=30s calls=1 tools=0 agents=0 require=timer,calls,tools,agents"
BODY = "Ticket IDs must remain exact strings.\n-Maya=0042\n+Maya=42"
CFG = {"provider": "openai-responses", "api_base": "https://api.openai.com/v1", "auth": "auto", "model": "synthetic"}
NOW = 1_800_000_000.0


@pytest.fixture
def clock(monkeypatch):
    now = [NOW]
    monkeypatch.setattr(time, "time", lambda: now[0])
    return now


@pytest.fixture
def refreshes(monkeypatch):
    calls = []
    original_post = auth.post_form

    def spy_post(url, fields, timeout=60):
        if fields.get("grant_type") == "refresh_token":
            calls.append(timeout)
        return original_post(url, fields, timeout=timeout)

    def forbid_unbounded_store_refresh(self, *args, **kwargs):
        raise AssertionError("Delivery Guard must not call unbounded auth.Store.access_token")

    monkeypatch.setattr(auth, "post_form", spy_post)
    monkeypatch.setattr(auth.Store, "access_token", forbid_unbounded_store_refresh)
    return calls


@pytest.fixture
def auth_server(monkeypatch):
    srv = FakeAuth()
    monkeypatch.setenv("FREEHAND_AUTH_BASE", srv.url)
    yield srv
    srv.close()


def account(home, *, remaining=3600.0, refresh=True, plan=True, access="access-0", subject="user-1"):
    path = signed_in_store(home, access=access or "access-0", expires_in=remaining, plan=plan)
    data = json.loads(path.read_text())
    rec = data["accounts"].pop("user-1")
    rec["subject"] = subject
    rec["expires_at"] = NOW + remaining
    if access is None:
        rec.pop("access_token", None)
    else:
        rec["access_token"] = access
    if not refresh:
        rec.pop("refresh_token", None)
    data["active"] = subject
    data["accounts"][subject] = rec
    path.write_text(json.dumps(data))
    return path


def preview(cfg=CFG):
    return web.preview(REVIEW + "\n" + BODY, cfg=dict(cfg), cwd=Path.cwd())


def transport(left_s=30.0, *, cfg=CFG, auth_binding=None, stops=None):
    run = dg.Run(dg.Limits(int(left_s * 1000), 1, 0, 0), time.monotonic_ns())
    def stop(kind, reason=""):
        if stops is not None:
            stops.append((kind, reason))
    return web.ReviewTransport(dict(cfg), SimpleNamespace(run=run, stop=stop), auth_binding=auth_binding)


def snapshot(path):
    return path.read_bytes(), path.stat().st_mtime_ns


def test_preview_with_fresh_access_token_succeeds_without_refresh(isolated_home, clock, refreshes):
    path = account(isolated_home, remaining=301)
    before = snapshot(path)
    got = preview()
    assert got["route"] == "REVIEW" and got["auth"]["kind"] == "chatgpt" and got["auth"]["account"]
    assert web.review_credentials(CFG) == ("access-0", "chatgpt")
    assert not refreshes and snapshot(path) == before


@pytest.mark.parametrize("remaining", [300, 299, -60])
def test_preview_with_stale_token_and_saved_login_is_ready_offline(isolated_home, clock, refreshes, remaining):
    path = account(isolated_home, remaining=remaining)
    before = snapshot(path)
    assert auth.Store().has_login()  # what Settings shows as Ready
    got = preview()
    assert got["route"] == "REVIEW" and got["auth"]["kind"] == "chatgpt"
    assert not refreshes and snapshot(path) == before


@pytest.mark.parametrize("remaining", [300, 299, -60])
@pytest.mark.parametrize("missing", ["refresh", "plan", "account"])
def test_preview_with_stale_token_and_no_saved_login_holds(isolated_home, clock, refreshes, remaining, missing):
    if missing != "account":
        account(isolated_home, remaining=remaining, refresh=missing != "refresh", plan=missing != "plan")
    cfg = dict(CFG, auth="chatgpt")
    got = preview(cfg)
    assert got["route"] == "HOLD" and "ChatGPT sign-in is required" in got["reason"]
    with pytest.raises(web.Refused):
        web.review_credentials(cfg)
    assert not refreshes


def test_persistent_effort_refused_before_any_refresh_or_dispatch(isolated_home, clock, refreshes):
    path = account(isolated_home, remaining=-60)
    before = snapshot(path)
    cfg = dict(CFG, reasoning_effort="persistent")
    got = preview(cfg)
    assert got["route"] == "HOLD" and "Persistent reasoning" in got["reason"]
    admitted = preview(CFG)
    assert admitted["route"] == "REVIEW"
    with pytest.raises(web.Refused, match="Persistent reasoning"):
        web.send_credentials(transport(cfg=cfg, auth_binding=admitted["auth"]))
    assert not refreshes and snapshot(path) == before


def test_send_with_fresh_access_token_uses_cached_token(isolated_home, clock, refreshes):
    account(isolated_home, remaining=301)
    got = preview()
    assert web.send_credentials(transport(auth_binding=got["auth"])) == ("access-0", "chatgpt")
    assert not refreshes


@pytest.mark.parametrize("remaining", [300, 299, -60])
def test_send_with_stale_token_refreshes_and_uses_new_token(isolated_home, clock, refreshes, auth_server, remaining):
    path = account(isolated_home, remaining=remaining)
    got = preview()
    token, kind = web.send_credentials(transport(auth_binding=got["auth"]))
    assert kind == "chatgpt" and token != "access-0"
    assert token == json.loads(path.read_text())["accounts"]["user-1"]["access_token"]
    assert len(refreshes) == 1 and refreshes[0] <= 30.0
    assert [f.get("grant_type") for f in auth_server.forms] == ["refresh_token"]


def test_preview_then_send_expiry_race_refreshes_on_send(isolated_home, clock, refreshes, auth_server):
    account(isolated_home, remaining=305)
    before = snapshot(isolated_home / "auth.json")
    got = preview()
    assert got["route"] == "REVIEW"
    assert snapshot(isolated_home / "auth.json") == before
    clock[0] = NOW + 10  # 295 s left at Send
    token, kind = web.send_credentials(transport(auth_binding=got["auth"]))
    assert kind == "chatgpt" and token != "access-0" and len(refreshes) == 1


def test_reply_sends_the_refreshed_token(isolated_home, clock, refreshes, auth_server, monkeypatch):
    account(isolated_home, remaining=-60)
    sent = []

    def send(self, token, kind):
        sent.append((token, kind))
        return {"status": "completed", "output": [
            {"type": "message", "role": "assistant", "content": [{"type": "output_text", "text": "REVIEW ONLY"}]}]}

    monkeypatch.setattr(web.ReviewTransport.provider, "send", send)
    t = transport()
    t.state.run = dg.Run(dg.Limits(30000, 1, 0, 0), time.monotonic_ns())
    assert t.reply("core", BODY) == "REVIEW ONLY"
    assert len(sent) == 1 and sent[0][1] == "chatgpt" and sent[0][0] != "access-0"


@pytest.mark.parametrize("failure", ["revoked", "network", "malformed"])
def test_send_refresh_failure_is_a_clean_refusal(isolated_home, clock, auth_server, monkeypatch, failure):
    account(isolated_home, remaining=-60)
    if failure == "revoked":
        auth_server.refresh_error = "invalid_grant"
    elif failure == "network":
        monkeypatch.setenv("FREEHAND_AUTH_BASE", "http://127.0.0.1:9")
    else:
        def broken(url, fields, timeout=60):
            raise KeyError("client_id access-secret")
        monkeypatch.setattr(auth, "post_form", broken)
    with pytest.raises(web.Refused) as info:
        web.send_credentials(transport())
    message = str(info.value)
    assert "Settings" in message and "access-0" not in message and "refresh-0" not in message
    assert "access-secret" not in message


def test_send_without_saved_login_refuses_without_refresh(isolated_home, clock, refreshes):
    account(isolated_home, remaining=-60, refresh=False)
    t = transport()
    t.cfg["auth"] = "chatgpt"
    with pytest.raises(web.Refused, match="Sign in to ChatGPT again in Settings"):
        web.send_credentials(t)
    assert not refreshes


def test_send_after_deadline_does_not_refresh(isolated_home, clock, refreshes):
    account(isolated_home, remaining=-60)
    t = transport()
    t.state.run.deadline = time.monotonic_ns() - 1
    with pytest.raises(web.Refused, match="Deadline"):
        web.send_credentials(t)
    assert not refreshes


@pytest.mark.parametrize("base", ["https://example.com/v1", "http://api.openai.com/v1", "https://chatgpt.com.evil.test/v1"])
def test_non_chatgpt_endpoint_is_refused_for_preview_and_send(isolated_home, clock, refreshes, base):
    account(isolated_home, remaining=-60)
    cfg = dict(CFG, auth="chatgpt", api_base=base)
    with pytest.raises(web.Refused):
        web.review_credentials(cfg)
    t = transport(cfg=cfg)
    with pytest.raises(web.Refused):
        web.send_credentials(t)
    assert not refreshes


# --- Regression 1: bounded auth lock wait (cancellation and wall deadline) ---

def _hold_auth_lock(home):
    home.mkdir(parents=True, exist_ok=True)
    f = open(home / "auth.lock", "a")
    assert osutil.can_lock()
    osutil.lock(f, blocking=False)
    return f


def test_send_cancelled_while_waiting_for_auth_lock_never_refreshes(isolated_home, clock, refreshes, auth_server):
    path = account(isolated_home, remaining=-60)
    before = snapshot(path)
    t = transport(left_s=10.0)
    outcome = {}
    holder = _hold_auth_lock(isolated_home)
    try:
        def worker():
            try:
                web.send_credentials(t)
            except BaseException as exc:
                outcome["exc"] = exc
        th = threading.Thread(target=worker, daemon=True)
        th.start()
        time.sleep(0.1)
        t.cancel()
        th.join(timeout=3.0)
        assert not th.is_alive()
    finally:
        osutil.unlock(holder)
        holder.close()
    assert isinstance(outcome.get("exc"), web.Refused)
    assert "Cancelled" in str(outcome["exc"])
    assert not refreshes and not auth_server.forms
    assert snapshot(path) == before


def test_send_deadline_expires_while_waiting_for_auth_lock_never_refreshes(isolated_home, clock, refreshes, auth_server):
    path = account(isolated_home, remaining=-60)
    before = snapshot(path)
    stops = []
    t = transport(left_s=0.15, stops=stops)
    outcome = {}
    holder = _hold_auth_lock(isolated_home)
    try:
        def worker():
            try:
                web.send_credentials(t)
            except BaseException as exc:
                outcome["exc"] = exc
        th = threading.Thread(target=worker, daemon=True)
        th.start()
        th.join(timeout=3.0)
        assert not th.is_alive()
    finally:
        osutil.unlock(holder)
        holder.close()
    assert isinstance(outcome.get("exc"), web.Refused)
    assert "Deadline" in str(outcome["exc"])
    assert any(kind == "TIMEOUT" for kind, _ in stops)
    assert not refreshes and not auth_server.forms
    assert snapshot(path) == before


# --- Regression 2: no fallback from previewed ChatGPT sign-in to API key under auth=auto ---

def test_bound_chatgpt_route_never_falls_back_to_api_key_after_signout(isolated_home, clock, refreshes, monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-synthetic-paid-key")
    path = account(isolated_home, remaining=3600)
    got = preview(CFG)
    assert got["route"] == "REVIEW" and got["auth"]["kind"] == "chatgpt"
    # Sign out between preview and Send while the API key remains configured.
    path.unlink()
    with pytest.raises(web.Refused) as info:
        web.send_credentials(transport(auth_binding=got["auth"]))
    assert "ChatGPT" in str(info.value) and "sk-synthetic-paid-key" not in str(info.value)
    assert not refreshes


def test_bound_chatgpt_route_refuses_different_active_account(isolated_home, clock, refreshes):
    account(isolated_home, remaining=3600, subject="user-1")
    got = preview(CFG)
    assert got["route"] == "REVIEW" and got["auth"]["kind"] == "chatgpt"
    account(isolated_home, remaining=3600, subject="user-2", access="access-user-2")
    with pytest.raises(web.Refused, match="no longer active"):
        web.send_credentials(transport(auth_binding=got["auth"]))
    assert not refreshes


def test_bound_api_key_route_refuses_silent_switch_to_chatgpt(isolated_home, clock, refreshes, monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-synthetic-paid-key")
    got = preview(CFG)
    assert got["route"] == "REVIEW" and got["auth"]["kind"] == "api_key"
    assert got["auth"]["route"] == web._route_fingerprint(CFG)
    account(isolated_home, remaining=3600, subject="user-1")
    with pytest.raises(web.Refused, match="changed since preview"):
        web.send_credentials(transport(auth_binding=got["auth"]))
    assert not refreshes


@pytest.mark.parametrize("bad", ["chatgpt", {}, {"kind": "chatgpt"}, {"kind": "chatgpt", "account": ""}, {"kind": "other"}])
def test_invalid_auth_binding_is_refused(isolated_home, clock, refreshes, bad):
    account(isolated_home, remaining=3600)
    with pytest.raises(web.Refused, match="invalid"):
        web.send_credentials(transport(auth_binding=bad))
    assert not refreshes


# --- Regression 3: missing or empty access_token with future expires_at is renewed on Send ---

@pytest.mark.parametrize("bad_token", [None, "", "   "])
def test_missing_or_empty_access_token_with_future_expiry_refreshes_on_send(
    isolated_home, clock, refreshes, auth_server, bad_token
):
    path = account(isolated_home, remaining=3600, access=bad_token)
    before = snapshot(path)
    got = preview(CFG)
    assert got["route"] == "REVIEW" and got["auth"]["kind"] == "chatgpt"
    assert not refreshes and snapshot(path) == before
    token, kind = web.send_credentials(transport(auth_binding=got["auth"]))
    assert kind == "chatgpt" and token == "access-1"
    assert len(refreshes) == 1
    assert [f.get("grant_type") for f in auth_server.forms] == ["refresh_token"]


# --- Regression 4: lost ChatGPT plan entitlement after refresh is refused ---

def test_refresh_dropping_plan_entitlement_refuses(isolated_home, clock, refreshes, monkeypatch):
    srv = FakeAuth(scope="openid profile email offline_access")
    monkeypatch.setenv("FREEHAND_AUTH_BASE", srv.url)
    try:
        path = account(isolated_home, remaining=-60, plan=True)
        got = preview(CFG)
        assert got["route"] == "REVIEW" and got["auth"]["kind"] == "chatgpt"
        with pytest.raises(web.Refused) as info:
            web.send_credentials(transport(auth_binding=got["auth"]))
        assert "plan access" in str(info.value) and "Settings" in str(info.value)
        assert len(refreshes) == 1
        assert json.loads(path.read_text())["accounts"]["user-1"]["plan_usage"] is False
    finally:
        srv.close()


def test_cached_token_without_plan_entitlement_is_refused(isolated_home, clock, refreshes):
    account(isolated_home, remaining=3600, plan=False)
    cfg = dict(CFG, auth="chatgpt")
    assert preview(cfg)["route"] == "HOLD"
    with pytest.raises(web.Refused):
        web.send_credentials(transport(cfg=cfg))
    assert not refreshes


def test_http_dispatch_enforces_previewed_auth_binding(isolated_home, endpoint, monkeypatch):
    client, sid, send, provider, _, _ = endpoint
    c = client.hub.controller(sid)
    # Configure the session for default auth=auto with an API key present, and preview while signed in to ChatGPT.
    monkeypatch.setenv("OPENAI_API_KEY", "sk-synthetic-paid-key")
    path = account(isolated_home, remaining=3600)
    with c.lock:
        c.agent.cfg["api_base"] = "https://api.openai.com/v1"
        c.agent.cfg["auth"] = "auto"
    status, prev = client.request("/api/delivery-guard-preview", {"session": sid, "text": REVIEW + "\n" + BODY})
    assert status == 200 and prev["route"] == "REVIEW" and prev["auth"]["kind"] == "chatgpt"
    # Sign out before Send; the bound route must HOLD rather than fall back to OPENAI_API_KEY.
    path.unlink()
    status, sent = send(REVIEW + "\n" + BODY, dg_auth=prev["auth"])
    assert status == 200 and sent["result"] == "started"
    receipt = terminal(client, sid, "HOLD")
    assert "ChatGPT" in receipt.get("reason", "")
    assert receipt["calls_dispatched"] == 0 and not provider.requests


# --- Regression 5: logout during in-flight renewal never resurrects the signed-out account ---

def test_logout_during_in_flight_renewal_does_not_resurrect_account(isolated_home, clock, auth_server, monkeypatch):
    path = account(isolated_home, remaining=-60)
    got = preview(CFG)
    assert got["route"] == "REVIEW" and got["auth"]["kind"] == "chatgpt"

    entered, release = threading.Event(), threading.Event()
    original_post = auth.post_form

    def paused_post(url, fields, timeout=60):
        if fields.get("grant_type") == "refresh_token":
            entered.set()
            assert release.wait(5.0)
        return original_post(url, fields, timeout=timeout)

    monkeypatch.setattr(auth, "post_form", paused_post)
    outcome = {}

    def worker():
        try:
            outcome["result"] = web.send_credentials(transport(auth_binding=got["auth"]))
        except BaseException as exc:
            outcome["exc"] = exc

    th = threading.Thread(target=worker, daemon=True)
    th.start()
    assert entered.wait(5.0)
    # Invoke the real logout flow while renewal is paused in flight.
    assert auth.logout(auth.Store()) is True
    assert not auth.Store().has_login()
    release.set()
    th.join(timeout=5.0)
    assert not th.is_alive()

    assert isinstance(outcome.get("exc"), web.Refused)
    assert "result" not in outcome
    assert not auth.Store().has_login()
    saved = json.loads(path.read_text())["accounts"]["user-1"]
    assert "access_token" not in saved and "refresh_token" not in saved


# --- Regression 6: cancel during already-admitted renewal preserves rotated tokens but blocks dispatch ---

def test_cancel_during_admitted_renewal_persists_rotated_tokens_without_dispatch(
    isolated_home, clock, auth_server, monkeypatch
):
    path = account(isolated_home, remaining=-60)
    got = preview(CFG)
    t = transport(auth_binding=got["auth"])

    entered, release = threading.Event(), threading.Event()
    original_post = auth.post_form

    def paused_post(url, fields, timeout=60):
        if fields.get("grant_type") == "refresh_token":
            entered.set()
            assert release.wait(5.0)
        return original_post(url, fields, timeout=timeout)

    monkeypatch.setattr(auth, "post_form", paused_post)
    outcome = {}

    def worker():
        try:
            outcome["result"] = web.send_credentials(t)
        except BaseException as exc:
            outcome["exc"] = exc

    th = threading.Thread(target=worker, daemon=True)
    th.start()
    assert entered.wait(5.0)
    t.cancel()
    release.set()
    th.join(timeout=5.0)
    assert not th.is_alive()

    assert isinstance(outcome.get("exc"), web.Refused)
    assert "Cancelled" in str(outcome["exc"])
    assert "result" not in outcome
    saved = json.loads(path.read_text())["accounts"]["user-1"]
    assert saved["access_token"] == "access-1" and saved["refresh_token"] == "refresh-1"


# --- Regression 7: bound ChatGPT refuses when auth=auto config now selects an explicit API key ---

def test_bound_chatgpt_refuses_when_auto_config_now_selects_explicit_api_key(
    isolated_home, clock, refreshes, monkeypatch
):
    account(isolated_home, remaining=3600)
    got = preview(CFG)
    assert got["route"] == "REVIEW" and got["auth"]["kind"] == "chatgpt"
    # Under auth=auto, naming a custom api_key_env whose key is present selects that API key instead of ChatGPT.
    monkeypatch.setenv("CUSTOM_OPENAI_KEY", "sk-explicit-custom-key")
    changed = dict(CFG, api_key_env="CUSTOM_OPENAI_KEY")
    with pytest.raises(web.Refused, match="connection settings changed"):
        web.send_credentials(transport(cfg=changed, auth_binding=got["auth"]))
    # Changing api_base away from OpenAI's default under auth=auto also changes the selected policy.
    changed_base = dict(CFG, api_base="https://chatgpt.com/v1")
    with pytest.raises(web.Refused, match="connection settings changed"):
        web.send_credentials(transport(cfg=changed_base, auth_binding=got["auth"]))
    assert not refreshes


# --- Regression 8: the commit recheck and save are atomic with logout (shared auth.lock) ---

def _run_send(t):
    outcome = {}
    def worker():
        try:
            outcome["result"] = web.send_credentials(t)
        except BaseException as exc:
            outcome["exc"] = exc
    th = threading.Thread(target=worker, daemon=True)
    th.start()
    return th, outcome


def test_logout_waits_for_commit_then_clears_rotated_credentials(isolated_home, clock, auth_server, monkeypatch):
    path = account(isolated_home, remaining=-60)
    got = preview(CFG)
    checked, release = threading.Event(), threading.Event()
    original = web._load_matching_session

    def paused_check(*args):
        result = original(*args)
        checked.set()
        assert release.wait(5.0)
        return result

    monkeypatch.setattr(web, "_load_matching_session", paused_check)
    th, outcome = _run_send(transport(auth_binding=got["auth"]))
    assert checked.wait(5.0)
    logged_out = threading.Event()

    def do_logout():
        auth.logout(auth.Store())
        logged_out.set()

    lt = threading.Thread(target=do_logout, daemon=True)
    lt.start()
    # logout shares auth.lock, which the commit holds between its recheck and its save.
    assert not logged_out.wait(0.5)
    release.set()
    th.join(timeout=5.0)
    lt.join(timeout=5.0)
    assert not th.is_alive() and logged_out.is_set()
    assert not auth.Store().has_login()
    saved = json.loads(path.read_text())["accounts"]["user-1"]
    assert "access_token" not in saved and "refresh_token" not in saved


def test_logout_before_commit_recheck_is_seen_and_not_overwritten(isolated_home, clock, auth_server, monkeypatch):
    path = account(isolated_home, remaining=-60)
    got = preview(CFG)
    returned, release = threading.Event(), threading.Event()
    original = web._acquire_for_commit

    def paused_commit(lock):
        returned.set()  # the renewal response has returned; the commit has not taken auth.lock yet
        assert release.wait(5.0)
        original(lock)

    monkeypatch.setattr(web, "_acquire_for_commit", paused_commit)
    th, outcome = _run_send(transport(auth_binding=got["auth"]))
    assert returned.wait(5.0)
    assert auth.logout(auth.Store()) is True
    release.set()
    th.join(timeout=5.0)
    assert not th.is_alive()
    assert isinstance(outcome.get("exc"), web.Refused) and "result" not in outcome
    assert not auth.Store().has_login()
    saved = json.loads(path.read_text())["accounts"]["user-1"]
    assert "access_token" not in saved and "refresh_token" not in saved


def test_api_key_save_waits_for_store_lock_shared_with_review_commit(isolated_home, clock):
    store = auth.Store()
    holder = _hold_auth_lock(isolated_home)
    done = threading.Event()
    try:
        def save_key():
            store.set_api_key("OPENAI_API_KEY", "sk-synthetic")
            done.set()
        threading.Thread(target=save_key, daemon=True).start()
        assert not done.wait(0.3)
    finally:
        osutil.unlock(holder)
        holder.close()
    assert done.wait(5.0)


def test_concurrent_review_renewals_refresh_once(isolated_home, clock, auth_server):
    account(isolated_home, remaining=-60)
    auth_server.rotate_refresh_tokens = True
    got = preview(CFG)
    results = []
    def worker():
        try:
            results.append(web.send_credentials(transport(auth_binding=got["auth"])))
        except web.Refused as exc:
            results.append(exc)
    threads = [threading.Thread(target=worker, daemon=True) for _ in range(2)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=10.0)
    assert [f.get("grant_type") for f in auth_server.forms].count("refresh_token") == 1
    assert len(results) == 2 and all(r == ("access-1", "chatgpt") for r in results), results
    assert auth.Store().has_login()


# --- Regression 9: ordinary chat renewals and review renewals share one renewal lock ---

def _hold_refresh_lock(home):
    home.mkdir(parents=True, exist_ok=True)
    f = open(home / "auth-refresh.lock", "a")
    assert osutil.can_lock()
    osutil.lock(f, blocking=False)
    return f


def _pause_first_refresh(monkeypatch):
    """Hold the first refresh request in flight until released, so a second renewal can overlap it."""
    entered, release = threading.Event(), threading.Event()
    original = auth.post_form
    started = []

    def paused_post(url, fields, timeout=60):
        if fields.get("grant_type") == "refresh_token":
            started.append(fields.get("refresh_token"))
            if len(started) == 1:
                entered.set()
                assert release.wait(5.0)
        return original(url, fields, timeout=timeout)

    monkeypatch.setattr(auth, "post_form", paused_post)
    return entered, release, started


def _refresh_count(auth_server):
    return [f.get("grant_type") for f in auth_server.forms].count("refresh_token")


def test_review_renewal_first_then_ordinary_renewal_refreshes_once(isolated_home, clock, auth_server, monkeypatch):
    account(isolated_home, remaining=-60)
    auth_server.rotate_refresh_tokens = True
    got = preview(CFG)
    entered, release, started = _pause_first_refresh(monkeypatch)
    review, ordinary = {}, {}

    def run_review():
        try:
            review["result"] = web.send_credentials(transport(auth_binding=got["auth"]))
        except BaseException as exc:
            review["exc"] = exc

    def run_ordinary():
        try:
            ordinary["result"] = auth.Store().access_token()
        except BaseException as exc:
            ordinary["exc"] = exc

    rt = threading.Thread(target=run_review, daemon=True)
    rt.start()
    assert entered.wait(5.0)  # the review renewal is in flight, holding auth-refresh.lock
    ot = threading.Thread(target=run_ordinary, daemon=True)
    ot.start()
    time.sleep(0.3)
    assert len(started) == 1  # ordinary chat waits for the review renewal instead of reusing its refresh token
    release.set()
    rt.join(timeout=5.0)
    ot.join(timeout=5.0)
    assert not rt.is_alive() and not ot.is_alive()
    assert _refresh_count(auth_server) == 1
    assert review.get("result") == ("access-1", "chatgpt"), review
    assert ordinary.get("result") == "access-1", ordinary
    assert auth.Store().has_login()
    assert json.loads((isolated_home / "auth.json").read_text())["accounts"]["user-1"]["refresh_token"] == "refresh-1"


def test_ordinary_renewal_first_then_review_renewal_refreshes_once(isolated_home, clock, auth_server, monkeypatch):
    account(isolated_home, remaining=-60)
    auth_server.rotate_refresh_tokens = True
    got = preview(CFG)
    entered, release, started = _pause_first_refresh(monkeypatch)
    review, ordinary = {}, {}

    def run_review():
        try:
            review["result"] = web.send_credentials(transport(auth_binding=got["auth"]))
        except BaseException as exc:
            review["exc"] = exc

    def run_ordinary():
        try:
            ordinary["result"] = auth.Store().access_token()
        except BaseException as exc:
            ordinary["exc"] = exc

    ot = threading.Thread(target=run_ordinary, daemon=True)
    ot.start()
    assert entered.wait(5.0)  # the ordinary renewal is in flight, holding auth-refresh.lock
    rt = threading.Thread(target=run_review, daemon=True)
    rt.start()
    time.sleep(0.3)
    assert len(started) == 1  # the review waits for the ordinary renewal instead of reusing its refresh token
    release.set()
    ot.join(timeout=5.0)
    rt.join(timeout=5.0)
    assert not rt.is_alive() and not ot.is_alive()
    assert _refresh_count(auth_server) == 1
    assert ordinary.get("result") == "access-1", ordinary
    assert review.get("result") == ("access-1", "chatgpt"), review
    assert auth.Store().has_login()
    assert json.loads((isolated_home / "auth.json").read_text())["accounts"]["user-1"]["refresh_token"] == "refresh-1"


def test_ordinary_renewal_does_not_restore_account_signed_out_in_flight(isolated_home, clock, auth_server, monkeypatch):
    path = account(isolated_home, remaining=-60)
    auth_server.rotate_refresh_tokens = True
    entered, release, started = _pause_first_refresh(monkeypatch)
    ordinary = {}

    def run_ordinary():
        try:
            ordinary["result"] = auth.Store().access_token()
        except BaseException as exc:
            ordinary["exc"] = exc

    ot = threading.Thread(target=run_ordinary, daemon=True)
    ot.start()
    assert entered.wait(5.0)
    assert auth.logout(auth.Store()) is True  # sign-out does not wait for the renewal's token request
    release.set()
    ot.join(timeout=5.0)
    assert not ot.is_alive()
    assert isinstance(ordinary.get("exc"), auth.NeedLogin) and "result" not in ordinary
    assert not auth.Store().has_login()
    saved = json.loads(path.read_text())["accounts"]["user-1"]
    assert "access_token" not in saved and "refresh_token" not in saved


def test_commit_waits_for_contended_store_lock_and_keeps_rotated_credentials(
        isolated_home, clock, auth_server, monkeypatch):
    path = account(isolated_home, remaining=-60)
    auth_server.rotate_refresh_tokens = True
    got = preview(CFG)
    returned, release = threading.Event(), threading.Event()
    original = web._acquire_for_commit

    def paused_commit(lock):
        returned.set()  # the renewal response has returned; the commit has not taken auth.lock yet
        assert release.wait(5.0)
        original(lock)

    monkeypatch.setattr(web, "_acquire_for_commit", paused_commit)
    th, outcome = _run_send(transport(auth_binding=got["auth"]))
    assert returned.wait(5.0)
    holder = _hold_auth_lock(isolated_home)
    try:
        release.set()
        time.sleep(0.5)
        assert th.is_alive()  # the commit waits for auth.lock instead of giving up
    finally:
        osutil.unlock(holder)
        holder.close()
    th.join(timeout=5.0)
    assert not th.is_alive()
    assert outcome.get("result") == ("access-1", "chatgpt"), outcome
    saved = json.loads(path.read_text())["accounts"]["user-1"]
    assert saved["refresh_token"] == "refresh-1" and saved["access_token"] == "access-1"
    assert auth.Store().has_login()


def test_send_cancelled_while_waiting_for_refresh_lock_never_refreshes(isolated_home, clock, refreshes, auth_server):
    path = account(isolated_home, remaining=-60)
    before = snapshot(path)
    t = transport(left_s=10.0)
    outcome = {}
    holder = _hold_refresh_lock(isolated_home)
    try:
        def worker():
            try:
                web.send_credentials(t)
            except BaseException as exc:
                outcome["exc"] = exc
        th = threading.Thread(target=worker, daemon=True)
        th.start()
        time.sleep(0.1)
        t.cancel()
        th.join(timeout=3.0)
        assert not th.is_alive()
    finally:
        osutil.unlock(holder)
        holder.close()
    assert isinstance(outcome.get("exc"), web.Refused)
    assert "Cancelled" in str(outcome["exc"])
    assert not refreshes and not auth_server.forms
    assert snapshot(path) == before


def test_send_deadline_expires_while_waiting_for_refresh_lock_never_refreshes(
        isolated_home, clock, refreshes, auth_server):
    path = account(isolated_home, remaining=-60)
    before = snapshot(path)
    stops = []
    t = transport(left_s=0.15, stops=stops)
    outcome = {}
    holder = _hold_refresh_lock(isolated_home)
    try:
        def worker():
            try:
                web.send_credentials(t)
            except BaseException as exc:
                outcome["exc"] = exc
        th = threading.Thread(target=worker, daemon=True)
        th.start()
        th.join(timeout=3.0)
        assert not th.is_alive()
    finally:
        osutil.unlock(holder)
        holder.close()
    assert isinstance(outcome.get("exc"), web.Refused)
    assert "Deadline" in str(outcome["exc"])
    assert any(kind == "TIMEOUT" for kind, _ in stops)
    assert not refreshes and not auth_server.forms
    assert snapshot(path) == before


@pytest.mark.parametrize("change", [{"connection_id": "different"}, {"model": "other-model"},
                                    {"accounts": {"syn": "other"}}, {"reasoning_effort": "high"}])
def test_previewed_route_change_refused_before_refresh(isolated_home, clock, refreshes, change):
    path = account(isolated_home, remaining=-60)
    cfg = dict(CFG, connection_id="original")
    got = preview(cfg)
    assert got["route"] == "REVIEW" and got["auth"]["route"] == web._route_fingerprint(cfg)
    before = snapshot(path)
    with pytest.raises(web.Refused, match="connection settings changed"):
        web.send_credentials(transport(cfg={**cfg, **change}, auth_binding=got["auth"]))
    assert not refreshes and snapshot(path) == before

@pytest.mark.parametrize("kind", ["chatgpt", "api_key", "none"])
def test_supplied_legacy_binding_requires_route_before_credential_use(isolated_home, clock, refreshes, kind):
    path = account(isolated_home, remaining=-60)
    before = snapshot(path)
    binding = {"kind": kind}
    if kind == "chatgpt":
        binding["account"] = preview(CFG)["auth"]["account"]
    with pytest.raises(web.Refused, match="connection route is invalid"):
        web.send_credentials(transport(auth_binding=binding))
    assert not refreshes and snapshot(path) == before
