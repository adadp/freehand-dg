"""Delivery Guard review and the ChatGPT sign-in: offline preview, refresh on explicit Send."""
import json
import time
from types import SimpleNamespace

import pytest
from fakes import FakeAuth, signed_in_store

from freehand import delivery_guard as dg, delivery_guard_web as web
from freehand.runtime import auth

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
    original = auth.Store.access_token

    def spy(self, *args, **kwargs):
        calls.append(kwargs.get("timeout", args[1] if len(args) > 1 else 60))
        return original(self, *args, **kwargs)

    monkeypatch.setattr(auth.Store, "access_token", spy)
    return calls


@pytest.fixture
def auth_server(monkeypatch):
    srv = FakeAuth()
    monkeypatch.setenv("FREEHAND_AUTH_BASE", srv.url)
    yield srv
    srv.close()


def account(home, *, remaining=3600.0, refresh=True, plan=True, access="access-0"):
    path = signed_in_store(home, access=access, expires_in=remaining, plan=plan)
    data = json.loads(path.read_text())
    data["accounts"]["user-1"]["expires_at"] = NOW + remaining
    if not refresh:
        data["accounts"]["user-1"].pop("refresh_token")
    path.write_text(json.dumps(data))
    return path


def preview(cfg=CFG):
    from pathlib import Path
    return web.preview(REVIEW + "\n" + BODY, cfg=dict(cfg), cwd=Path.cwd())


def transport(left_s=30.0):
    run = dg.Run(dg.Limits(int(left_s * 1000), 1, 0, 0), time.monotonic_ns())
    return web.ReviewTransport(dict(CFG), SimpleNamespace(run=run, stop=lambda *a: None))


def snapshot(path):
    return path.read_bytes(), path.stat().st_mtime_ns


def test_preview_with_fresh_access_token_succeeds_without_refresh(isolated_home, clock, refreshes):
    path = account(isolated_home, remaining=301)
    before = snapshot(path)
    assert preview()["route"] == "REVIEW"
    assert web.review_credentials(CFG) == ("access-0", "chatgpt")
    assert not refreshes and snapshot(path) == before


@pytest.mark.parametrize("remaining", [300, 299, -60])
def test_preview_with_stale_token_and_saved_login_is_ready_offline(isolated_home, clock, refreshes, remaining):
    path = account(isolated_home, remaining=remaining)
    before = snapshot(path)
    assert auth.Store().has_login()  # what Settings shows as Ready
    assert preview()["route"] == "REVIEW"
    assert not refreshes and snapshot(path) == before


@pytest.mark.parametrize("remaining", [300, 299, -60])
@pytest.mark.parametrize("missing", ["refresh", "plan", "account"])
def test_preview_with_stale_token_and_no_saved_login_holds(isolated_home, clock, refreshes, remaining, missing):
    if missing == "account":
        pass
    else:
        account(isolated_home, remaining=remaining, refresh=missing != "refresh", plan=missing != "plan")
    cfg = dict(CFG, auth="chatgpt")
    got = preview(cfg)
    assert got["route"] == "HOLD" and "ChatGPT sign-in is required" in got["reason"]
    with pytest.raises(web.Refused):
        web.review_credentials(cfg)
    assert not refreshes


def test_send_with_fresh_access_token_uses_cached_token(isolated_home, clock, refreshes):
    account(isolated_home, remaining=301)
    assert web.send_credentials(transport()) == ("access-0", "chatgpt")
    assert not refreshes


@pytest.mark.parametrize("remaining", [300, 299, -60])
def test_send_with_stale_token_refreshes_and_uses_new_token(isolated_home, clock, refreshes, auth_server, remaining):
    path = account(isolated_home, remaining=remaining)
    token, kind = web.send_credentials(transport())
    assert kind == "chatgpt" and token != "access-0"
    assert token == json.loads(path.read_text())["accounts"]["user-1"]["access_token"]
    assert len(refreshes) == 1 and refreshes[0] <= 30.0
    assert [f.get("grant_type") for f in auth_server.forms] == ["refresh_token"]


def test_preview_then_send_expiry_race_refreshes_on_send(isolated_home, clock, refreshes, auth_server):
    account(isolated_home, remaining=305)
    before = snapshot(isolated_home / "auth.json")
    assert preview()["route"] == "REVIEW"
    assert snapshot(isolated_home / "auth.json") == before
    clock[0] = NOW + 10  # 295 s left at Send
    token, kind = web.send_credentials(transport())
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
        def broken(self, *a, **k):
            raise KeyError("client_id access-secret")
        monkeypatch.setattr(auth.Store, "access_token", broken)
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
    t = transport()
    t.cfg.update(cfg)
    with pytest.raises(web.Refused):
        web.send_credentials(t)
    assert not refreshes
