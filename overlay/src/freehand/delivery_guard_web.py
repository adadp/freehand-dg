# SPDX-FileCopyrightText: 2026 ADADP AI LTD
# SPDX-License-Identifier: MIT
"""Desktop/web delivery guard adapter. Not used by ordinary Agent.submit or the CLI."""
from __future__ import annotations

import copy
import hashlib
import json
import re
import threading
import time
import uuid
from dataclasses import asdict
from pathlib import Path
import urllib.error
from urllib.parse import urlsplit

from freehand import delivery_guard as dg, delivery_guard_local as local, session, usercommands
from freehand.runtime import auth, osutil, providers


def shadowed(cwd: Path, project: bool) -> bool:
    """Inspect every candidate before normal command precedence masks duplicates."""
    try:
        for root in usercommands.command_dirs(cwd, project):
            if root.exists() and any(p.suffix.casefold() == ".md" and p.stem.casefold() == dg.NAME
                                     for p in root.iterdir()):
                return True
        for root in session.skill_dirs(cwd, project):
            if not root.exists():
                continue
            for entry in root.iterdir():
                p = entry / "SKILL.md"
                named = entry.name.casefold() == dg.NAME
                if not p.is_file():
                    if named:
                        return True
                    continue
                with p.open("rb") as f:
                    header = f.read(8000).decode("utf-8", "replace")
                if named or session.front_matter(header).get("name", "").casefold() == dg.NAME:
                    if dg.load_core(entry) is None:
                        return True
    except (OSError, ValueError):
        return True
    return False


class Refused(Exception):
    pass


SIGN_IN_AGAIN = "Sign in to ChatGPT again in Settings, then retry the review."
REFRESH_FAILED = ("The ChatGPT sign-in could not be refreshed. Check the connection and retry, or "
                  "sign in to ChatGPT again in Settings.")
AUTH_LOCK_POLL_S = 0.05
# Phase A source candidate: cold-fixture diagnosis supports at most five seconds
# of opening wait (half the existing budget) while retaining useful provider time.
# The independent end readiness response bound is measured separately.
OPENING_MAX_NS = 5_000_000_000
PROVIDER_RESERVE_NS = 1_000_000_000
SEAL_END_WAIT_S = 5.0


def _account_fingerprint(subject):
    """Opaque identifier for an active ChatGPT account subject; never exposes tokens or raw claims."""
    return hashlib.sha256(str(subject).encode("utf-8")).hexdigest()[:32]


def _route_fingerprint(cfg):
    # Identity only; never include a key, token, provider response or personal profile content.
    route = {"connection": cfg.get("connection_id") or "current", "provider": cfg.get("provider") or providers.RESPONSES,
             "base": str(cfg.get("api_base") or "").rstrip("/"), "model": cfg.get("model"),
             "deployment": providers.deployment(cfg.get("model"), cfg.get("accounts")),
             "auth": cfg.get("auth") or "auto", "key_env": cfg.get("api_key_env"),
             "effort": cfg.get("reasoning_effort") or "medium"}
    return hashlib.sha256(json.dumps(route, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()


def _normalize_binding(binding):
    """Validate an optional previewed auth route binding before Send."""
    if binding is None:
        return None
    if not isinstance(binding, dict):
        raise Refused("The previewed sign-in route is invalid. Check the preview and retry.")
    route = binding.get("route")
    if not isinstance(route, str) or not re.fullmatch(r"[0-9a-f]{64}", route):
        raise Refused("The previewed connection route is invalid. Check the preview and retry.")
    extra = {"route": route}
    kind = binding.get("kind")
    if kind == "chatgpt":
        account = binding.get("account")
        if not isinstance(account, str) or not account:
            raise Refused("The previewed ChatGPT sign-in route is invalid. " + SIGN_IN_AGAIN)
        return {"kind": "chatgpt", "account": account, **extra}
    if kind in ("api_key", "none"):
        return {"kind": kind, **extra}
    raise Refused("The previewed sign-in route is invalid. Check the preview and retry.")


def _validate_http_connection(cfg):
    """Validate the review connection offline. Returns (url, mode)."""
    if cfg.get("reasoning_effort") == "persistent":
        raise Refused("Persistent reasoning is not supported for bounded Delivery Guard review. Choose a bounded effort.")
    mode = str(cfg.get("auth") or "auto")
    url = urlsplit(str(cfg.get("api_base") or ""))
    if (str(cfg.get("provider") or providers.RESPONSES) != providers.RESPONSES
            or url.scheme not in ("https", "http") or not url.hostname
            or url.username or url.password or url.query or url.fragment):
        raise Refused("This connection is not a supported Responses HTTP connection.")
    return url, mode


def _chatgpt_endpoint_ok(url):
    return url.scheme == "https" and url.hostname in ("chatgpt.com", "api.openai.com")


def _token_current(acct):
    """Whether the saved ChatGPT plan access token is non-empty and stays valid beyond the refresh margin."""
    if not acct or not acct.get("plan_usage"):
        return False
    token = acct.get("access_token")
    if not isinstance(token, str) or not token.strip():
        return False
    try:
        expires = float(acct.get("expires_at") or 0)
    except (TypeError, ValueError):
        return False
    return expires - auth.REFRESH_MARGIN_S > time.time()


def _refreshable(acct):
    """The same saved-login test Settings uses for Ready: a refresh token and ChatGPT plan usage."""
    return bool(acct and acct.get("refresh_token") and acct.get("plan_usage"))


def _key_credentials(cfg, url, mode):
    token = None if mode == "none" else providers.request_key(providers.key_env(cfg, ReviewTransport.provider))
    if token and url.scheme != "https" and url.hostname not in ("localhost", "127.0.0.1", "::1"):
        raise Refused("This review will not send an API key over unencrypted remote HTTP.")
    return token, "api_key" if token else "none"


def _load_active(store):
    """Read auth.json and return (active_subject, account_record), failing closed on unreadable data."""
    try:
        data = store.load()
    except (OSError, ValueError, TypeError):
        return None, None
    active = data.get("active")
    accounts = data.get("accounts")
    if not active or not isinstance(accounts, dict):
        return None, None
    acct = accounts.get(active)
    return (active, acct) if isinstance(acct, dict) else (None, None)


def _preview_credentials(cfg):
    """Offline admission check for preview; returns (token, kind, binding) without refreshing or writing auth.json."""
    url, mode = _validate_http_connection(cfg)
    from freehand.runtime.agent import plan_signs
    if plan_signs(cfg):
        if not _chatgpt_endpoint_ok(url):
            raise Refused("A current ChatGPT sign-in is required; no refresh was attempted.")
        active, acct = _load_active(auth.Store())
        if not active or not acct or not (_token_current(acct) or _refreshable(acct)):
            raise Refused("A current ChatGPT sign-in is required; no refresh was attempted.")
        return acct.get("access_token"), "chatgpt", {"kind": "chatgpt", "account": _account_fingerprint(active),
                                                    "route": _route_fingerprint(cfg)}
    if mode in ("auto", "api_key", "none"):
        token, kind = _key_credentials(cfg, url, mode)
        return token, kind, {"kind": kind, "route": _route_fingerprint(cfg)}
    raise Refused("The selected sign-in method is unsupported for bounded review.")


def review_credentials(cfg):
    """The offline admission check for preview; never refreshes credentials or writes auth.json.

    A ChatGPT plan connection is ready when the saved access token is still current, or when a refreshable
    ChatGPT sign-in is saved; Send refreshes the latter."""
    token, kind, _ = _preview_credentials(cfg)
    return token, kind


def _remaining_seconds(transport):
    run = transport.state.run
    left = (run.deadline - run.clock()) / 1_000_000_000
    if left <= 0:
        transport.state.stop("TIMEOUT", "Wall deadline elapsed.")
        raise Refused("Deadline elapsed.")
    return left


REFRESH_LOCK_NAME = "auth-refresh.lock"  # serializes renewals (ordinary chat and Delivery Guard); held across the token request


class _AuthFileLock:
    """One advisory lock file, taken with non-blocking attempts so a waiter can check cancellation and time."""

    def __init__(self, path):
        self.path = path
        self.file = None
        self.held = False

    def open(self):
        self.file = open(self.path, "a")

    def try_acquire(self):
        if not osutil.can_lock():
            raise OSError("Credential locking unavailable")
        try:
            osutil.lock(self.file, blocking=False)
        except BlockingIOError:
            return False
        self.held = True
        return True

    def release(self):
        if self.held and self.file is not None:
            try:
                osutil.unlock(self.file)
            except OSError:
                pass
        self.held = False

    def close(self):
        self.release()
        if self.file is not None:
            self.file.close()
            self.file = None


def _acquire_before_admission(lock, transport):
    """Wait for *lock* with non-blocking polls, aborting on cancellation or the review's wall deadline."""
    while True:
        transport._check_cancel()
        left = _remaining_seconds(transport)
        try:
            if lock.try_acquire():
                return
        except OSError:
            raise Refused(REFRESH_FAILED) from None
        if transport._cancel.wait(min(AUTH_LOCK_POLL_S, left)):
            raise Refused("Cancelled locally.")


def _acquire_for_commit(lock):
    """Take the store lock after an admitted renewal, waiting as long as it takes, regardless of cancellation.

    auth.lock is only ever held for a short local read-modify-write of auth.json, never across network I/O, so
    this wait is short. Rotated credentials are never abandoned because of a local lock wait. Raises OSError if
    the lock cannot be used."""
    if not osutil.can_lock():
        raise OSError("Credential locking unavailable")
    osutil.lock(lock.file)
    lock.held = True


def _load_matching_session(store, active, expected_account, used_refresh_token):
    """Re-read auth.json and return (data, acct) only if the exact same signed-in session is still active.

    Called while holding auth.lock, which sign-in, sign-out, refreshes and API-key saves also take, so the
    check and the following save are one atomic store transaction."""
    try:
        fresh = store.load()
    except (OSError, ValueError, TypeError):
        return None, None
    fresh_active = fresh.get("active")
    fresh_accounts = fresh.get("accounts")
    fresh_acct = fresh_accounts.get(fresh_active) if fresh_active and isinstance(fresh_accounts, dict) else None
    if (fresh_active != active
            or not isinstance(fresh_acct, dict)
            or _account_fingerprint(fresh_active) != expected_account
            or fresh_acct.get("refresh_token") != used_refresh_token):
        return None, None
    return fresh, fresh_acct


def _refresh_chatgpt_token(store, transport, expected_account):
    """Refresh the saved ChatGPT sign-in with bounded, cancellation-aware locking.

    Two locks are used, in a strict order shared with ordinary chat renewals (Store.access_token). The outer
    lock, auth-refresh.lock, serializes every OAuth renewal, ordinary or Delivery Guard, and is held across the
    token request, so no two renewals ever spend the same rotating refresh token. The inner lock, auth.lock,
    is the store lock shared with sign-in, sign-out, refreshes and API-key saves; it is held only for the
    short local read-modify-write of auth.json, never while waiting on the network, so signing out never
    waits for a token request. auth-refresh.lock is never requested while auth.lock is held.

    Before network admission (while waiting for either lock or before auth.post_form starts), cancellation or
    wall-deadline expiry aborts with zero network refresh and zero writes to auth.json. Once an OAuth renewal
    request has been admitted and returns rotated credentials, the session is re-checked and, if it is still
    the same signed-in session (active account and refresh token), the rotated credentials are saved, both
    under auth.lock; cancellation or deadline expiry still blocks model dispatch afterward. If the user signed
    out or replaced the session while renewal was in flight, the stale result is discarded without writing
    auth.json."""
    transport._check_cancel()
    _remaining_seconds(transport)
    renewal = _AuthFileLock(store.root / REFRESH_LOCK_NAME)
    store_lock = _AuthFileLock(store.root / "auth.lock")
    try:
        store.root.mkdir(parents=True, exist_ok=True, mode=0o700)
        renewal.open()
        store_lock.open()
    except OSError:
        renewal.close()
        store_lock.close()
        raise Refused(REFRESH_FAILED) from None
    try:
        _acquire_before_admission(renewal, transport)
        _acquire_before_admission(store_lock, transport)
        # Re-check cancellation and wall deadline after acquiring the locks, before any I/O.
        transport._check_cancel()
        _remaining_seconds(transport)
        try:
            data = store.load()
        except (OSError, ValueError, TypeError):
            raise Refused(REFRESH_FAILED) from None
        active = data.get("active")
        accounts = data.get("accounts")
        acct = accounts.get(active) if active and isinstance(accounts, dict) else None
        if not active or not isinstance(acct, dict) or _account_fingerprint(active) != expected_account:
            raise Refused("The previewed ChatGPT sign-in is no longer active. " + SIGN_IN_AGAIN)
        if _token_current(acct):
            return acct["access_token"]
        if not _refreshable(acct) or not acct.get("client_id"):
            raise Refused("A current ChatGPT sign-in is required. " + SIGN_IN_AGAIN)
        used_refresh_token = str(acct["refresh_token"])
        client_id = str(acct["client_id"])
        # Final pre-network gate so cancellation or deadline expiry never starts a refresh.
        transport._check_cancel()
        left = _remaining_seconds(transport)
        store_lock.release()  # never hold the shared store lock while the token request is in flight
        try:
            token = auth.post_form(
                f"{auth.auth_base()}/api/accounts/oauth/token",
                {"grant_type": "refresh_token", "client_id": client_id,
                 "refresh_token": used_refresh_token, "resource": auth.RESOURCE},
                timeout=min(60.0, left),
            )
        except urllib.error.HTTPError as exc:
            code = auth.error_code(exc.read().decode("utf-8", "replace"))
            if code in auth.TERMINAL_REFRESH_ERRORS:
                try:
                    _acquire_for_commit(store_lock)
                    try:
                        fresh, fresh_acct = _load_matching_session(store, active, expected_account,
                                                                   used_refresh_token)
                        if fresh is not None and fresh_acct is not None:
                            auth._clear_tokens(fresh_acct)
                            store.save(fresh)
                    finally:
                        store_lock.release()
                except Exception:
                    pass
                raise Refused("The saved ChatGPT sign-in could not be renewed. " + SIGN_IN_AGAIN) from None
            raise Refused(REFRESH_FAILED) from None
        except Exception:  # network, timeout, malformed response or unreadable store: fail closed, never echo details
            raise Refused(REFRESH_FAILED) from None
        # Commit atomically with the session check: sign-out and sign-in take the same store lock.
        try:
            _acquire_for_commit(store_lock)
        except OSError:
            raise Refused(REFRESH_FAILED) from None
        try:
            fresh, fresh_acct = _load_matching_session(store, active, expected_account, used_refresh_token)
            if fresh is None or fresh_acct is None:
                raise Refused("The previewed ChatGPT sign-in is no longer active. " + SIGN_IN_AGAIN)
            try:
                # Persist rotated credentials for the still-active session even if the review was cancelled
                # mid-request, then re-check cancellation/deadline below so no model dispatch follows.
                auth._apply_token_response(fresh_acct, token)
                store.save(fresh)
            except auth.AuthError:
                raise Refused("The saved ChatGPT sign-in could not be renewed. " + SIGN_IN_AGAIN) from None
            except Exception:
                raise Refused(REFRESH_FAILED) from None
        finally:
            store_lock.release()
        if not fresh_acct.get("plan_usage"):
            raise Refused("The refreshed ChatGPT sign-in no longer includes ChatGPT plan access. " + SIGN_IN_AGAIN)
        if not _token_current(fresh_acct):
            raise Refused("The saved ChatGPT sign-in could not be renewed. " + SIGN_IN_AGAIN)
        transport._check_cancel()
        _remaining_seconds(transport)
        return fresh_acct["access_token"]
    finally:
        store_lock.close()
        renewal.close()


def send_credentials(transport, auth_binding=None):
    """Credentials for an explicit Send of a standalone review.

    When an auth_binding from preview is present, Send must use that exact auth route (and ChatGPT account),
    revalidate that the current connection policy still selects it, and never fall back from a ChatGPT
    sign-in to an API key. A current cached ChatGPT access token is used as is; when missing, empty or within
    the refresh margin of expiry, the saved sign-in is refreshed under a bounded, cancellation-aware lock and
    revalidated for ChatGPT plan entitlement before dispatch."""
    cfg = transport.cfg
    binding = _normalize_binding(auth_binding if auth_binding is not None else getattr(transport, "auth_binding", None))
    url, mode = _validate_http_connection(cfg)
    from freehand.runtime.agent import plan_signs
    if binding is not None:
        if binding["route"] != _route_fingerprint(cfg):
            raise Refused("The connection settings changed since preview. Check the preview and retry.")
        if binding["kind"] == "chatgpt":
            if mode not in ("auto", "chatgpt") or not _chatgpt_endpoint_ok(url):
                raise Refused("The previewed ChatGPT connection is no longer valid. " + SIGN_IN_AGAIN)
            store = auth.Store()
            active, acct = _load_active(store)
            if not active or not acct or _account_fingerprint(active) != binding["account"]:
                raise Refused("The previewed ChatGPT sign-in is no longer active. " + SIGN_IN_AGAIN)
            if not (_token_current(acct) or _refreshable(acct)):
                raise Refused("A current ChatGPT sign-in is required. " + SIGN_IN_AGAIN)
            if not plan_signs(cfg):
                raise Refused("The connection settings changed since preview. Check the preview and retry.")
            if _token_current(acct):
                return acct["access_token"], "chatgpt"
            return _refresh_chatgpt_token(store, transport, binding["account"]), "chatgpt"
        if plan_signs(cfg):
            raise Refused("The connection sign-in changed since preview. Check the preview and retry.")
        if mode not in ("auto", "api_key", "none"):
            raise Refused("The selected sign-in method is unsupported for bounded review.")
        token, kind = _key_credentials(cfg, url, mode)
        if kind != binding["kind"]:
            raise Refused("The previewed connection credentials changed. Check the preview and retry.")
        return token, kind

    if not plan_signs(cfg):
        if mode in ("auto", "api_key", "none"):
            return _key_credentials(cfg, url, mode)
        raise Refused("The selected sign-in method is unsupported for bounded review.")
    if not _chatgpt_endpoint_ok(url):
        raise Refused("A current ChatGPT sign-in is required; no refresh was attempted.")
    store = auth.Store()
    active, acct = _load_active(store)
    if not active or not acct:
        raise Refused("A current ChatGPT sign-in is required. " + SIGN_IN_AGAIN)
    if _token_current(acct):
        return acct["access_token"], "chatgpt"
    if not _refreshable(acct):
        raise Refused("A current ChatGPT sign-in is required. " + SIGN_IN_AGAIN)
    return _refresh_chatgpt_token(store, transport, _account_fingerprint(active)), "chatgpt"


def preview(text, *, cfg, cwd, idle=True, attachments=False):
    """Advisory, read-only route decision; never reserve, journal, create a session or dispatch."""
    if not dg.possible_intent(text):
        later = any(dg.possible_intent(line) for line in text.splitlines()[1:])
        return {"route": "NORMAL", "later_header": later}
    request = dg.parse(text, direct=True)
    if request.kind in ("NORMAL", "HOLD"):
        return {"route": "HOLD", "reason": "Start the valid Delivery Guard command at character one of line one."}
    if attachments:
        return {"route": "HOLD", "reason": "Delivery Guard does not accept attachments. Remove them to continue."}
    if not idle:
        return {"route": "HOLD", "reason": "The session is busy; the guarded request cannot be queued."}
    decision = dg.admit(request, core=dg.load_core(), idle=idle,
                        shadowed=shadowed(cwd, cfg.get("project_instructions", True) is not False))
    if decision.kind == "HOLD":
        return {"route": "HOLD", "reason": decision.reason}
    if decision.kind == "PROBE":
        return {"route": "PROBE"}
    if decision.kind == "EVIDENCE":
        return {"route": "EVIDENCE", "action": decision.mode}
    if decision.kind == "ADMIT_INLINE":
        return {"route": decision.mode.upper(), "body": decision.body, "limits": asdict(decision.limits)}
    if decision.kind not in ("ADVICE", "ADMIT_REVIEW"):
        return {"route": "HOLD", "reason": "This guarded operation is unavailable."}
    try:
        _, _, binding = _preview_credentials(cfg)
    except Refused as exc:
        return {"route": "HOLD", "reason": str(exc)}
    from freehand import ui
    return {"route": "REVIEW", "body": decision.body, "limits": asdict(decision.limits),
            "connection": ui.service_text(cfg), "model": cfg.get("model"),
            "advice": decision.kind == "ADVICE", "auth": binding}


class ReviewTransport:
    """Only Responses over HTTP. No normal task loop, tools, hooks, fallbacks or auxiliary inference."""
    provider = providers.Responses()
    tools: tuple = ()
    steerable = False
    user_agent = "Freehand-Delivery-Guard/" + dg.VERSION

    def __init__(self, cfg, state, *, auth_binding=None):
        self.cfg = {**cfg, "mid_turn_steering": False, "parallel_tool_calls": False,
                    "prompt_cache_key": False, "reasoning_summary": None,
                    "cache_keepalive_s": 0, "cache_keepalive_max": 0}
        self.state = state
        self.auth_binding = auth_binding
        self.items = []
        self.prompt = ""
        self._cancel = threading.Event()
        self._abort = None
        self._abort_lock = threading.Lock()

    def _set_abort(self, fn):
        with self._abort_lock:
            self._abort = fn
            cancelled = self._cancel.is_set()
        if fn is not None and cancelled:
            fn()

    def cancel(self):
        with self._abort_lock:
            self._cancel.set()
            fn = self._abort
        if fn:
            # Interrupting a socket is best effort. It must not delay the host event.
            try:
                threading.Thread(target=fn, name="freehand-review-abort", daemon=True).start()
            except RuntimeError:
                pass  # local cancellation is already set; remote completion is unknown

    def _check_cancel(self):
        if self._cancel.is_set():
            raise Refused("Cancelled locally.")

    def _on_stream(self, kind, data):
        self._check_cancel()  # no publication of partial or late text

    def sending(self, body, key):
        if body.get("tools") or body.get("previous_response_id"):
            self.state.stop("HOLD", "The provider request was not isolated.")
            raise Refused("Non-isolated request.")
        # The Responses provider may insert a developer message for Astra. Only the
        # single outbound user text is the operator's submitted review content.
        inputs = body.get(key)
        if not isinstance(inputs, list) or any(not isinstance(i, dict) or i.get("type") != "message"
                                               or i.get("role") not in ("user", "developer") for i in inputs):
            raise Refused("Non-isolated review input.")
        users = [i for i in inputs if i.get("role") == "user"]
        parts = users[0].get("content") if len(users) == 1 else None
        if (not isinstance(parts, list) or len(parts) != 1 or not isinstance(parts[0], dict)
                or parts[0].get("type") != "input_text" or parts[0].get("text") != self.state.p.body):
            raise Refused("The outbound review text did not match the submitted input.")
        self.state.outbound_input_sha256 = hashlib.sha256(parts[0]["text"].encode("utf-8")).hexdigest()

    def _dg_before_dispatch(self):
        self._check_cancel()
        with self.state.c.lock:
            if (self.state.c.delivery_guard is not self.state or self.state.c.cwd != self.state.cwd
                    or self.state.c.dir != self.state.directory or not self.state.run.reserve("calls")):
                raise Refused("Dispatch was denied by Delivery Guard.")
        left = self.state.run.deadline - self.state.run.clock()
        if left <= 0:
            self.state.stop("TIMEOUT", "Wall deadline elapsed.")
            raise Refused("Deadline elapsed.")
        existing_ms = providers.response_timeout(self) * 1000
        self.cfg["stream_idle_timeout_ms"] = min(max(1, left / 1_000_000), existing_ms, 300000)

    def _dg_dispatching(self):
        self._check_cancel()
        with self.state.c.lock:
            if (self.state.c.delivery_guard is not self.state or self.state.c.cwd != self.state.cwd
                    or self.state.c.dir != self.state.directory or not self.state.run.mark_dispatch()):
                raise Refused("Transport dispatch was denied by Delivery Guard.")
            self.state.note_dispatch()

    def reply(self, core, text, advice=False):
        token, kind = send_credentials(self)
        self.prompt = core + ("\n\nHost facts: text-only advice, no authority or release acceptance."
                              if advice else "\n\nHost facts: standalone review, no tools, no children, release acceptance HOLD.")
        self.items = [self.provider.user([{"type": "input_text", "text": text}])]
        result = self.provider.send(self, token, kind)
        output = result.get("output") or []
        # Fail closed on function, hosted/implicit tool, or unknown output item types. No action ever runs.
        if any(item.get("type") not in ("message", "reasoning") or
               (item.get("type") == "message" and item.get("role", "assistant") != "assistant")
               for item in output):
            self.state.stop("HOLD", "The provider returned an unsupported tool or output item.")
            return ""
        _, _, answer = self.provider.digest(result, keep_reasoning=False)
        u = result.get("usage") or {}
        usage = {k: v for k, v in dict(input_tokens=u.get("input_tokens"), output_tokens=u.get("output_tokens"),
                                      cached_input=(u.get("input_tokens_details") or {}).get("cached_tokens"),
                                      reasoning=(u.get("output_tokens_details") or {}).get("reasoning_tokens")).items()
                 if type(v) is int and v >= 0}
        if "input_tokens" in usage and "output_tokens" in usage:
            usage["gross_tokens"] = usage["input_tokens"] + usage["output_tokens"]
        with self.state.run.lock:
            if self.state.run.outcome is None:
                self.state.run.usage = usage
        if result.get("status") != "completed" or not answer.strip():
            raise Refused("The provider did not return a complete text reply.")
        return answer


def summary(receipt):
    status = receipt.get("outcome")
    if status == "PROBE":
        controls = "; ".join(k + "=" + v for k, v in receipt["controls"].items())
        return (f"Delivery Guard host | DG/1 {dg.VERSION} | {receipt['status']} | SHA-256 {dg.ZIP_SHA256}. "
                + "bounded review: " + controls + ". Inline Work/Verify: deterministic text only; "
                "stall and budget rules apply to one order in one conversation. "
                "General project Work/Verify and project-wide budgets are unsupported. No inference.")
    details = (f" | {receipt['elapsed_ms']} ms / {receipt['limit_ms']} ms | "
               f"{receipt['calls_started']} model attempt(s)" if "limit_ms" in receipt else "")
    if "limit_ms" in receipt and "calls_reserved" in receipt:
        clock_label = "request " if receipt.get("scope") == local.SCOPE else ""
        details = (f" | {clock_label}{receipt['elapsed_ms']} ms / {receipt['limit_ms']} ms | "
                   f"{receipt['calls_reserved']} model call(s) reserved; {receipt['calls_dispatched']} dispatched")
    accounting = receipt.get("local_accounting") or {}
    if accounting.get("reservation") == "not_reserved":
        details += " | no new local operation reserved"
    elif accounting.get("reservation") == "unknown":
        details += " | local reservation status unknown"
    if accounting.get("totals") == "unknown":
        details += " | allocation totals unavailable"
    elif accounting.get("totals") == "unchanged":
        details += " | allocation unchanged"
    local_op = receipt.get("local_operation") or {}
    budget = receipt.get("allocation")
    if budget:
        details += (f" | allocation {budget['percent']}% ({budget['charged']} / {budget['operations']} operations,"
                    f" {budget['elapsed']} / {budget['wall']} ms,"
                    f" {budget['batches_used']} / {budget['batches']} batches)")
    op = receipt.get("candidate_result") or local_op
    candidate = op.get("candidate")
    if candidate:
        details += " | candidate " + candidate
        if "passed" in op:
            details += (" | check PASS" if op["passed"] else " | check FAIL")
        if op.get("check_run"):
            details += " (reused existing host evidence)"
    if budget and budget.get("warning"):
        details += " | allocation reached 70%; protect time for verification and handoff"
    if receipt.get("stall"):
        details += " | stall: " + receipt["stall"]
    ev = receipt.get("evidence")
    if isinstance(ev, dict) and ev.get("action"):
        details += " | evidence " + str(ev["action"])
        fp = ev.get("fingerprints") or {}
        if fp.get("seal"):
            details += " | seal " + fp["seal"]
        if ev.get("seal"):
            details += " | for seal run " + str(ev["seal"])
        if ev.get("kind") == "state_capture":
            details += " | state capture"
        elif ev.get("kind") == "bound_review":
            details += " | bound to review " + str((ev.get("review") or {}).get("receipt_id"))
        if ev.get("host_outcome"):
            details += " | host outcome " + str(ev["host_outcome"])
        if isinstance(ev.get("incomplete"), dict) and ev["incomplete"].get("incomplete"):
            details += " | incomplete"
        if isinstance(ev.get("human_approval"), dict):
            human = ev["human_approval"]
            details += " | human approval " + str(human.get("state"))
            if human.get("state") != "pending":
                details += (" | local operator record; identity not independently authenticated"
                            if human.get("attribution") == "local_operator_record" or
                            (ev.get("action") == "approve" and receipt.get("outcome") == "FINISHED"
                             and human.get("schema") == "delivery-guard.local-decision/1")
                            else " | historical decision; attribution unverified")
        if isinstance(ev.get("acknowledgment"), dict):
            details += " | finding acknowledged, not resolved"
        if isinstance(ev.get("stale"), dict) and ev["action"] != "seal":
            details += " | stale" if ev["stale"].get("stale") else " | current"
        if isinstance(ev.get("checkwash"), dict):
            details += " | local test-integrity checks (experimental) " + str(ev["checkwash"].get("result"))
        if isinstance(ev.get("offscript"), dict):
            details += " | operator-supplied OffScript record " + str(ev["offscript"].get("result"))
        if isinstance(ev.get("export"), dict):
            details += " | local PR-ready report " + ("preview " if ev["export"].get("preview") else "") \
                + str(ev["export"].get("file"))
    cleanup = f" Local cleanup: {receipt['local_cleanup']}." if "local_cleanup" in receipt else ""
    remote = " Remote usage: unknown." if receipt.get("remote_usage") == "unknown" else ""
    persistence = " Receipt persistence failed; no success accepted." if receipt.get("persistence") == "failed" else ""
    return (f"Delivery Guard host | {status}{details}. {receipt.get('reason', '')}"
            f"{cleanup}{remote}{persistence} Acceptance: HOLD.").replace(".  ", ". ")


def evidence_request(c, p, *, attachments=False, origin=None, passive_status=False):
    """Reject overlapping mutations; status lookups serialize under the existing controller/session locks."""
    from freehand.control import ControlError
    if p.mode == "status":
        # Selecting a different seal is not a duplicate mutation. The drawer drops
        # superseded responses, while the host serializes these scoped readbacks.
        return _coordinate_evidence(c, p, attachments=attachments, origin=origin, passive_status=passive_status)
    if not c.dg_evidence_lock.acquire(blocking=False):
        raise ControlError("Delivery Guard host | HOLD. The session is busy; nothing was recorded.")
    try:
        return _coordinate_evidence(c, p, attachments=attachments, origin=origin)
    finally:
        c.dg_evidence_lock.release()


def _coordinate_evidence(c, p, *, attachments=False, origin=None, passive_status=False):
    """Shared typed/drawer path. No controller lock across the bounded end-readiness wait."""
    from freehand import delivery_guard_evidence as evidence
    from freehand.control import ControlError

    def idle():
        return not (c.busy or c.shell_proc is not None or c.locked_elsewhere() or c.closed)

    if p.mode == "checkwashrun" and not attachments:
        return _coordinate_external_check(c,p,origin=origin)

    with c.lock:
        if not idle() or c.dg_evidence_pending is not None:
            raise ControlError("Delivery Guard host | HOLD. The session is busy; nothing was recorded.")
        if attachments or p.mode != "seal":
            return evidence_receipt(c, p, attachments=attachments, origin=origin, passive_status=passive_status)
        event = None
        try:
            payload = evidence.parse_body(p.body, {"requirement", "scope", "exclusions", "files", "review"})
            if "review" in payload:
                receipt, review = evidence.find_review(c.dir, payload["review"])
                observed = evidence.review_captures(c.dir, receipt, review)
                # Do not wait on an unverified or ineligible opening or on a historical missing sidecar.
                if (receipt.get("mode") == "review" and receipt.get("outcome") == "FINISHED"
                        and evidence.completion_verified(receipt, observed)
                        and evidence.start_capture_verified(observed, observed.get("snapshot"))[0]
                        and observed.get("snapshot_end") is None):
                    with c.dg_capture_lock:
                        event = c.dg_end_pending.get(receipt["run"])
        except (evidence.EvidenceHold, OSError, ValueError, TypeError, KeyError):
            pass  # The ordinary evidence path returns the precise refusal.
        if event is None:
            return evidence_receipt(c, p, attachments=attachments, origin=origin)
        token = object()
        def selected_identity():
            return (c.dir, c.cwd, c.agent, c.worker, c.guard_history_floor, c._journal_size(), p.body)

        identity = selected_identity()
        c.dg_evidence_pending = token

    try:
        # A session can change or close while waiting; don't hold it hostage.
        end = time.monotonic() + SEAL_END_WAIT_S
        while not event.is_set():
            remaining = end - time.monotonic()
            if remaining <= 0:
                break
            event.wait(min(remaining, 0.05))
            with c.lock:
                if (c.dg_evidence_pending is not token or not idle()
                        or identity != selected_identity()):
                    raise ControlError("Delivery Guard host | HOLD. The session changed; nothing was recorded.")
        with c.lock:
            if (c.dg_evidence_pending is not token or not idle()
                    or identity != selected_identity()):
                raise ControlError("Delivery Guard host | HOLD. The session changed; nothing was recorded.")
            return evidence_receipt(c, p, attachments=attachments, origin=origin)
    finally:
        with c.lock:
            if c.dg_evidence_pending is token:
                c.dg_evidence_pending = None


def _coordinate_external_check(c,p,*,origin):
    """Record incomplete admission before dispatch; never wait under controller/session locks."""
    from freehand import delivery_guard_external as external, delivery_guard_evidence as evidence
    from freehand.control import ControlError
    deadline=time.monotonic()+external.WALL
    token=object()
    def idle():
        return not (c.busy or c.shell_proc is not None or c.locked_elsewhere() or c.closed)
    def identity():
        return (c.dir,c.cwd,c.agent,c.worker,c.guard_history_floor,c._journal_size(),p.body)
    with c.lock:
        if not idle() or c.dg_evidence_pending is not None:
            raise ControlError("Delivery Guard host | HOLD. The session is busy; nothing was recorded.")
        admitted,markdown=evidence_receipt(c,p,origin=origin)
        pending=(admitted.get("evidence") or {}).get("external_check") or {}
        if not pending.get("pending"):
            return admitted,markdown
        try:
            root=external.find_root(c.cwd)
        except (OSError, ValueError):
            return admitted,markdown
        selected=identity()
        body=evidence.parse_body(p.body,{"seal","base","head","request"},{"seal","base","head"})
        token=("checkwashrun",body.get("seal"),body.get("request"),object())
        c.dg_evidence_pending=token
    def cancelled():
        with c.lock:
            return c.dg_evidence_pending is not token or not idle() or selected!=identity()
    try:
        sealed=admitted["evidence"]
        inventory=(sealed.get("review_binding") or {}).get("seal_time") or {}
        result=external.execute(root,pending["base"],pending["head"],end=deadline,cancelled=cancelled,
                                sealed_files=sealed["reviewed"].get("files",[]),sealed_inventory=inventory.get("files_sha256"))
        with c.lock:
            if cancelled():
                # The durable pending record remains incomplete; no late result can attach.
                return admitted,markdown
            if time.monotonic()>=deadline and result.get("result")!="INCOMPLETE":
                result={"schema":"delivery-guard.checkwash-native/1","engine_version":external.VERSION,
                        "engine_sha256":external.PIN,"base":pending["base"],"head":pending["head"],
                        "result":"INCOMPLETE","finding_count":0,"findings":[],"input_sha256":None,
                        "incomplete_reasons":["CheckWash shared deadline expired"],"target_examination":"NOT_PROVEN"}
            return evidence_receipt(c,p,origin=origin,external_result=result,external_deadline=deadline)
    finally:
        with c.lock:
            if c.dg_evidence_pending is token:
                c.dg_evidence_pending=None


def cancel_external_check(c,seal,request):
    """Only cancel the exact outstanding drawer action, never an unrelated turn."""
    from freehand.delivery_guard_evidence import RUN
    if not isinstance(seal,str) or not RUN.fullmatch(seal) or not isinstance(request,str) or not RUN.fullmatch(request):
        return False
    with c.lock:
        pending=c.dg_evidence_pending
        if isinstance(pending,tuple) and len(pending)==4 and pending[:3]==("checkwashrun",seal,request):
            c.dg_evidence_pending=None
            return True
    return False


def evidence_receipt(c, p, *, attachments=False, origin=None, external_result=None,external_deadline=None, passive_status=False):
    """Hold the advisory session lock across readback and durable local receipt recording."""
    from freehand.control import ControlError
    from freehand.runtime.agent import SessionBusy
    try:
        with c.agent._session_lock():
            return _evidence_receipt_locked(c, p, attachments=attachments, origin=origin, external_result=external_result,external_deadline=external_deadline, passive_status=passive_status)
    except SessionBusy as exc:
        raise ControlError("Delivery Guard host | HOLD. The session is busy; nothing was recorded.") from exc


def _evidence_receipt_locked(c, p, *, attachments=False, origin=None, external_result=None,external_deadline=None, passive_status=False):
    """Opt-in verifiable-delivery evidence. Local and deterministic: never calls a model or the network."""
    from freehand import delivery_guard_evidence as evidence
    if attachments:
        return (local_receipt(c, "HOLD", "Delivery Guard does not accept attachments; your input was preserved.", mode="evidence"), None)
    decision = dg.admit(p, core=dg.load_core(), idle=True,
                        shadowed=shadowed(c.cwd, c.agent.cfg.get("project_instructions", True) is not False))
    if decision.kind != "EVIDENCE":
        return (local_receipt(c, "HOLD", decision.reason or "The evidence command was not admitted.",
                             mode="evidence"), None)
    receipt_run = uuid.uuid4().hex
    try:
        outcome, reason, ev = evidence.run(p.mode, p.body, directory=c.dir, cwd=c.cwd,
                                           origin=origin, receipt_run=receipt_run, external_result=external_result,external_deadline=external_deadline)
    except evidence.EvidenceHold as exc:
        outcome, reason, ev = "HOLD", str(exc), {"schema": evidence.SCHEMA, "action": p.mode}
    except (OSError, ValueError, TypeError, KeyError, UnicodeError, RecursionError):
        outcome, reason, ev = "HOLD", "Invalid evidence request or unavailable local evidence.",             {"schema": evidence.SCHEMA, "action": p.mode}
    if external_deadline is not None and time.monotonic()>=external_deadline and (ev.get("external_check") or {}).get("result") not in (None,"INCOMPLETE"):
        # The already-persisted incomplete admission remains authoritative, rather than accepting a late result.
        outcome,reason,ev="HOLD","CheckWash shared deadline expired before final receipt admission.",{"schema":evidence.SCHEMA,"action":p.mode}
    markdown = (ev.get("export") or {}).get("markdown") if isinstance(ev.get("export"), dict) else None
    if "export" in ev:  # the Markdown itself is the file; the receipt keeps its name and digest
        ev = {**ev, "export": {k: v for k, v in ev["export"].items() if k != "markdown"}}
    receipt = dict(protocol="DG/1", version=dg.VERSION, run=receipt_run, session=c.dir.name,
                   outcome=outcome, reason=reason, acceptance="HOLD", calls_started=0, calls_reserved=0,
                   calls_dispatched=0, package_sha256=dg.ZIP_SHA256, schema="delivery-guard.receipt/0.3",
                   tools_started=0, agents_started=0, remote_usage="not_dispatched", mode="evidence",
                   evidence=ev)
    # Mark successful passive readback or the expected empty state; keep every journal entry.
    if passive_status and p.mode == "status" and origin == "same_origin_drawer":
        receipt["passive_status"] = True
    write_receipt(c, receipt)
    return receipt, markdown


def local_receipt(c, outcome, reason="", **fields):
    receipt = dict(protocol="DG/1", version=dg.VERSION, run=uuid.uuid4().hex,
                   outcome=outcome, reason=reason, acceptance="HOLD", calls_started=0,
                   package_sha256=dg.ZIP_SHA256, schema="delivery-guard.receipt/0.3",
                   tools_started=0, agents_started=0, remote_usage="not_dispatched",
                   calls_reserved=0, calls_dispatched=0, **fields)
    write_receipt(c, receipt)
    return receipt


def write_receipt(c, receipt, answer=""):
    text = summary(receipt)
    c.agent.journal("delivery_guard_receipt", source="freehand-host", receipt=receipt, summary=text, reply=answer)
    c.mine()
    if answer:
        c.emit({"type": "assistant", "text": answer, "plain": True})
    c.emit({"type": "turn_end", "status": "dg_receipt", "summary": text,
            "source": "freehand-host", "receipt": receipt, "state": c.state()})


class Review:
    def __init__(self, c, p, received_ns, received_utc, cfg, *, auth_binding=None):
        self.c, self.p, self.received_utc = c, p, received_utc
        self.directory, self.cwd = c.dir, c.cwd
        self.run = dg.Run(p.limits, received_ns, lock=c.lock)
        self.transport = ReviewTransport(cfg, self, auth_binding=auth_binding)
        self.timer = None
        self.receipt = None
        self.announced = threading.Event()
        self.local_context = None
        self.local_prior = None
        self.local_result = None
        # Workspace capture never runs here: the constructor runs under the controller lock before the timer is
        # armed, and a slow workspace scan must not delay the Delivery Guard deadline. See capture().
        self.capture_started = set()
        self.captures_enabled = p.kind in ("REVIEW", "BOUND", "ADVICE")
        # Capture timing relative to the first dispatch, recorded on the review receipt (see note_dispatch()).
        self.dispatch_timing = None
        self.outbound_input_sha256 = None
        self.start_ready = threading.Event()
        self.start_observation = None
        self.opening_latch = None
        self.capture_lock = threading.Lock()

    def arm(self):
        delay = max(0, (self.run.deadline - self.run.clock()) / 1_000_000_000)
        self.timer = threading.Timer(delay, self.expire)
        self.timer.daemon = True
        self.timer.start()

    def capture(self, phase):
        """Observe the workspace state in the background (phase "start" after the timer is armed, "end" after the
        receipt is visible). The scan runs on its own daemon thread and writes a sidecar file; it never takes the
        controller lock and never delays arming, cancellation or the receipt. A capture that fails, or has not
        finished when evidence is sealed, leaves the review binding unverified."""
        if not self.captures_enabled or phase in self.capture_started:
            return
        self.capture_started.add(phase)
        directory, cwd, run = self.directory, self.cwd, self.run.id
        # The registry contains only live end scans, not Review or transport objects.
        done = self.start_ready if phase == "start" else threading.Event()
        if phase == "end":
            with self.c.dg_capture_lock:
                self.c.dg_end_pending[run] = done

        def scan():
            try:
                from freehand import delivery_guard_evidence as evidence
                try:
                    snap = evidence.workspace_snapshot(cwd)
                except Exception:
                    snap = {"incomplete": ["project state could not be captured by the host"]}
                timing = evidence.save_capture(directory, run, phase, snap, cwd=cwd)
                if phase == "start" and evidence.complete_snapshot(snap):
                    with self.capture_lock:
                        self.start_observation = timing
            except Exception:
                pass  # failure wakes the waiter, but never grants eligibility
            finally:
                done.set()
                if phase == "end":
                    with self.c.dg_capture_lock:
                        self.c.dg_end_pending.pop(run, None)

        try:
            threading.Thread(target=scan, name="freehand-dg-workspace-" + phase, daemon=True).start()
        except RuntimeError:
            done.set()
            if phase == "end":
                with self.c.dg_capture_lock:
                    self.c.dg_end_pending.pop(run, None)

    def await_opening(self):
        """One bounded wait before credentials and call reservation, never under the controller lock."""
        if not self.captures_enabled:
            return
        wall = self.run.limits.wall_ms * 1_000_000
        reserve = min(PROVIDER_RESERVE_NS, wall // 3)
        remaining = self.run.deadline - self.run.clock()
        wait_ns = max(0, min(OPENING_MAX_NS, wall // 2, remaining - reserve))
        before = self.run.clock()
        self.start_ready.wait(wait_ns / 1_000_000_000)
        with self.capture_lock:
            observation = self.start_observation
            # A callback after this wait's deadline cannot become eligible during sign-in.
            if (observation is not None and observation["published_monotonic_ns"] <= before + wait_ns
                    and self.run.outcome is None):
                self.opening_latch = dict(observation)

    def note_dispatch(self):
        """Latch admission using validated in-memory evidence; no file I/O at transport entry."""
        if self.dispatch_timing is not None or not self.captures_enabled:
            return
        from freehand import delivery_guard_evidence as evidence
        now = self.run.clock()
        opening = self.opening_latch
        self.dispatch_timing = {"clock": evidence.PROCESS_CLOCK,
                                "dispatched_monotonic_ns": now,
                                "deadline_monotonic_ns": self.run.deadline,
                                "received_monotonic_ns": self.run.received_ns,
                                "start_capture_complete_before_dispatch": bool(
                                    opening and opening["published_monotonic_ns"] <= now),
                                "start_capture_completed_monotonic_ns": opening["completed_monotonic_ns"]
                                if opening else None,
                                "start_capture_publication_monotonic_ns": opening["published_monotonic_ns"]
                                if opening else None,
                                "start_capture_sha256": opening["snapshot_sha256"] if opening else None,
                                "outbound_user_sha256": self.outbound_input_sha256}

    def expire(self):
        if not self.stop("TIMEOUT"):
            with self.c.lock:
                if self.c.delivery_guard is self and self.run.outcome is None:
                    self.arm()  # coarse scheduler woke early

    def event(self, receipt, update=False):
        self.c.emit({"type": "dg_receipt_update" if update else "turn_end",
                     "status": "dg_receipt", "summary": summary(receipt),
                     "source": "freehand-host", "receipt": receipt})

    def stop(self, kind, reason=""):
        c = self.c
        with c.lock:
            if c.delivery_guard is not self:
                return False
            if self.run.outcome is None and not self.run.finish(kind, reason):
                return False
            if self.receipt is not None:
                return True
            r = self.run.receipt()
            waiting = r["outcome"] in ("TIMEOUT", "CANCELLED")
            r.update(session=c.dir.name, turn=self.run.id, mode=self.p.kind.lower(),
                     start_utc=self.received_utc, controls=dict(dg.CONTROLS),
                     limits=asdict(self.run.limits), cancel="requested" if waiting else "not_requested",
                     local_cleanup="pending" if waiting else "finished")
            if self.p.kind == "INLINE":
                r.update(scope=local.SCOPE, remote_usage="not_dispatched")
            if self.p.kind in ("REVIEW", "BOUND", "ADVICE") and isinstance(self.p.body, str):
                # Record the exact review input so evidence=seal can bind to this review receipt.
                r["review"] = {"input": self.p.body,
                               "input_sha256": hashlib.sha256(self.p.body.encode("utf-8")).hexdigest(),
                               "requirement": self.p.body}
                # No workspace scan under the controller lock: host-observed workspace state is captured in the
                # background (capture()) and kept apart from the exact review input recorded above.
                timing = dict(self.dispatch_timing) if isinstance(self.dispatch_timing, dict) else \
                    {"start_capture_complete_before_dispatch": False, "dispatched_monotonic_ns": None}
                from freehand import delivery_guard_evidence as evidence
                timing["completed_monotonic_ns"] = self.run.decided_ns
                timing["project_sha256"] = evidence.project_identity(self.cwd)
                r["review"]["capture_timing"] = timing
            c.stopping = waiting
            self.receipt = r
            if self.timer:
                self.timer.cancel()
        try:
            if waiting:
                self.start_ready.set()  # Stop/expiry wins without waiting for a disk scan.
                # The correct transport is already bound to this Review. Setting its event is
                # synchronous; socket abort, journal I/O and cleanup cannot delay the visible timeout.
                self.transport.cancel()
                self.event(r)
        finally:
            self.announced.set()
        return True

    def run_local(self):
        c, p = self.c, self.p
        order, batch = p.assignment.split(".")
        context = dict(source="freehand-host", schema=1, order=order, batch=batch,
                       policy=p.allocation, run=self.run.id, session=c.dir.name)
        try:
            prior = local.Progress.read(local.entries(c.dir, order), p.allocation)
            if prior.pending:
                raise local.PolicyHold("An interrupted operation has unreconciled usage; no new action was admitted. "
                                       "Review the saved reservation before continuing this order.")
            self.local_prior = prior
            if p.mode == "work" and prior.percent() >= 85:
                self.stop("BUDGET_STOP", f"Allocation is at {min(100, prior.percent())}%; no new batch was admitted.")
                return
            result = local.operation(p, prior, batch)
        except local.PolicyHold as exc:
            self.stop("HOLD", str(exc))
            return
        except (ValueError, TypeError, KeyError, AttributeError, OSError, UnicodeError, RecursionError):
            self.stop("HOLD", "Invalid inline operation or unavailable conversation evidence.")
            return
        if result["action"] == "reuse":
            self.local_result = result
            self.stop("FINISHED", "Existing exact-candidate check reused. Independent acceptance remains open.")
            return
        fraction = prior.percent()
        if prior.wall_ms >= p.allocation[0] or prior.spent >= p.allocation[1]:
            self.stop("BUDGET_STOP", f"Allocation is at {min(100, fraction)}%; no new {p.mode} operation was admitted.")
            return
        with c.lock:
            if self.run.outcome is not None:
                return
            remaining = p.allocation[0] - prior.wall_ms
            self.run.deadline = min(self.run.deadline, self.run.received_ns + remaining * 1_000_000)
            self.timer.cancel()
            self.arm()
            if not self.run.reserve("tools"):
                return
        warning = prior.warning_due(reserved=1)
        c.agent.journal(local.EVENT, phase="reserve", action=p.mode, warning=warning, **context)
        self.local_context = context, prior, warning
        self.local_result = result
        self.stop("FINISHED", "Inline candidate sealed." if p.mode == "work" else
                  "Exact candidate checked against the operator-supplied expected text.")

    @staticmethod
    def allocation(prior, *, reserved=0, elapsed=0, new_batch=0, warning=False):
        wall, operations, batches = prior.policy
        return dict(percent=min(100, prior.percent(reserved=reserved, elapsed=elapsed, new_batch=new_batch)),
                    warning=warning, wall=wall, elapsed=prior.wall_ms + elapsed,
                    operations=operations, charged=prior.spent + reserved,
                    batches=batches, batches_used=len(prior.work) + new_batch)

    def persist(self, answer):
        self.announced.wait()
        c, r = self.c, self.receipt
        waiting = r["outcome"] in ("TIMEOUT", "CANCELLED")
        answer = answer if r["outcome"] == "FINISHED" else ""
        extra = {}
        if self.local_context:
            context, prior, announced = self.local_context
            result = (self.local_result or {}) if r["outcome"] == "FINISHED" else {}
            charged_ms = min((self.run.decided_ns - self.run.received_ns + 999999) // 1000000,
                             context["policy"][0] - prior.wall_ms)
            new_batch = int(result.get("action") == "work")
            if new_batch:
                extra["local_candidate"] = result.pop("text")
            if new_batch and sum(batch not in prior.checked for batch in prior.work) == 1:
                r = {**r, "stall": "two batches await checks; verify those candidates before more edits"}
            if (result.get("action") == "verify" and not result["passed"]
                    and sum(not e["passed"] for e in prior.checked.values()) == 1
                    and not any(e["passed"] for e in prior.checked.values())):
                r = {**r, "stall": "two distinct repairs failed; review the criterion and evidence before another edit"}
            warning = announced or prior.warning_due(reserved=1, elapsed=charged_ms, new_batch=new_batch)
            r = {**r, "allocation": self.allocation(prior, reserved=1, elapsed=charged_ms,
                                                    new_batch=new_batch, warning=warning),
                 "local_accounting": {"reservation": "reserved", "totals": "charged"},
                 "local_operation": {**context, "phase": "result", "action": "aborted",
                                     "elapsed_ms": charged_ms, "warning": warning, **result}}
        elif self.p.kind == "INLINE":
            unreserved = r["tools_started"] == 0
            known = unreserved and self.local_prior is not None
            r = {**r, "local_accounting": {"reservation": "not_reserved" if unreserved else "unknown",
                                           "totals": "unchanged" if known else "unknown"}}
            if known:
                r["allocation"] = self.allocation(self.local_prior)
            if self.local_result and r["outcome"] == "FINISHED":
                r["candidate_result"] = self.local_result
        try:
            c.agent.journal("delivery_guard_receipt", source="freehand-host",
                            receipt=r, summary=summary(r), reply=answer, **extra)
        except (OSError, ValueError):
            failed = {k: v for k, v in r.items() if k not in ("local_operation", "candidate_result")}
            failed["persistence"] = "failed"
            if "local_accounting" in failed:
                failed.pop("allocation", None)
                failed["local_accounting"] = {**failed["local_accounting"], "totals": "unknown"}
            if waiting:
                failed["local_cleanup"] = "finished"
            elif r["outcome"] == "FINISHED":
                failed.update(outcome="ERROR", reason="The reply was not saved.")
            self.event(failed, update=waiting)
            return
        self.capture("end")  # after the receipt is journaled and, for a timeout, after the visible timeout receipt
        if waiting:
            elapsed = (self.run.clock() - self.run.received_ns) // 1_000_000
            finished = {**r, "local_cleanup": "finished", "cleanup_elapsed_ms": elapsed}
            try:
                c.agent.journal("delivery_guard_cleanup", source="freehand-host", run=self.run.id,
                                local_cleanup="finished", remote_usage="unknown", elapsed_ms=elapsed)
            except (OSError, ValueError):
                finished["persistence"] = "failed"
            self.event(finished, update=True)
        else:
            if answer:
                c.emit({"type": "assistant", "text": answer, "plain": True})
            self.event(r)

    def work(self):
        c = self.c
        try:
            with c.agent._session_lock():
                answer = ""
                try:
                    # Cancelling a stale suggestion and clearing its marker may touch disk.
                    # Ownership and the deadline are already set; never hold the controller lock here.
                    c.invalidate_suggestion()
                    if self.run.outcome is None:
                        c.agent.journal("delivery_guard_started", source="freehand-host", run=self.run.id,
                                        start_utc=self.received_utc, session=c.dir.name)
                    if self.run.outcome is None:
                        core = dg.load_core()
                        project = self.transport.cfg.get("project_instructions", True) is not False
                        conflict = shadowed(c.cwd, project)
                        decision = dg.admit(self.p, core=core, idle=True, shadowed=conflict)
                        if decision.kind == "ADMIT_INLINE":
                            self.run_local()
                        elif decision.kind not in ("ADVICE", "ADMIT_REVIEW"):
                            self.stop("HOLD", decision.reason)
                        elif self.run.clock() >= self.run.deadline:
                            self.stop("TIMEOUT")
                        elif self.run.outcome is None:
                            self.await_opening()
                            if self.run.outcome is None:
                                answer = self.transport.reply(core, decision.body, decision.kind == "ADVICE")
                                self.stop("FINISHED")
                except Refused as exc:
                    self.stop("HOLD", str(exc))
                except Exception as exc:
                    self.stop("ERROR", f"Bounded review could not complete ({type(exc).__name__}).")
                self.stop("ERROR", "Review worker stopped before completion.")
                self.persist(answer)
        except Exception as exc:
            # Do not write without the advisory session lock. Surface the original timeout if any.
            self.stop("ERROR", f"Bounded review could not complete ({type(exc).__name__}).")
            self.announced.wait()
            r = self.receipt
            self.event({**r, "persistence": "failed"}, update=r["outcome"] in ("TIMEOUT", "CANCELLED"))
        finally:
            c.mine()
            with c.lock:
                if c.delivery_guard is self:
                    c.delivery_guard = None
                    c.busy = c.stopping = False
                    problem = c.apply_pending()
                    c.emit({"type": "idle", "state": c.state(), **({"problem": problem} if problem else {})})


def dispatch(c, p, *, received_ns, received_utc, attachments=False, auth_binding=None):
    """Called only on the authenticated existing composer route, never from model or replay."""
    from freehand.control import ControlError
    if p.kind == "EVIDENCE":
        evidence_request(c, p, attachments=attachments, origin="direct_composer")
        return
    with c.lock:
        active = c.delivery_guard
        if p.kind == "PROBE":
            if attachments:
                raise ControlError("Delivery Guard host | HOLD. Remove attachments to probe.")
            if c.busy or c.shell_proc is not None or c.locked_elsewhere() or c.closed:
                status = "one review active" if active else "off; session busy"
                raise ControlError(summary({"outcome": "PROBE", "status": status, "controls": dg.CONTROLS}))
            core = dg.load_core()
            decision = dg.admit(p, core=core, idle=not c.busy,
                                shadowed=shadowed(c.cwd, c.agent.cfg.get("project_instructions", True) is not False))
            if decision.kind == "HOLD":
                return local_receipt(c, "HOLD", decision.reason)
            return local_receipt(c, "PROBE", status="off", controls=dict(dg.CONTROLS))
        if c.busy or c.shell_proc is not None or c.locked_elsewhere() or c.closed:
            raise ControlError("Delivery Guard host | HOLD. The session is busy; your input was not sent.")
        if attachments:
            raise ControlError("Delivery Guard host | HOLD. Attachments are not accepted; your input was preserved.")
        if p.kind in ("HOLD", "INERT", "BOUND") or (p.mode in ("work", "verify") and p.kind != "INLINE"):
            reason = p.reason or ("Direct composer input is required." if p.kind == "INERT" else
                                  "Private candidate scope is not enforced; no work or verification was dispatched.")
            return local_receipt(c, "HOLD", reason, mode=p.mode,
                                 reason_code="DIRECT_REQUIRED" if p.kind == "INERT" else "SCOPE_UNAVAILABLE")
        if not p.limits:
            return local_receipt(c, "HOLD", "The request has no enforceable limits.")
        # Revoke suggestion authority in memory before any worker or disk operation.
        c.suggestion_turn = None
        review = Review(c, p, received_ns, received_utc, copy.deepcopy(c.agent.cfg), auth_binding=auth_binding)
        c.delivery_guard, c.busy, c.stopping = review, True, False
        c.asked_at = received_utc
        c.worker = threading.Thread(target=review.work, name="freehand-bounded-review", daemon=True)
        # Prime the composer state before the worker can emit a fast terminal event.
        c.emit({"type": "dg_state"})
    try:
        review.arm()
        review.capture("start")
        c.worker.start()
    except (RuntimeError, OSError):
        review.stop("ERROR", "Could not start the review worker.")
        review.event({**review.receipt, "persistence": "failed"},
                     update=review.receipt["outcome"] in ("TIMEOUT", "CANCELLED"))
        with c.lock:
            c.delivery_guard, c.busy, c.stopping = None, False, False
            c.emit({"type": "idle", "state": c.state()})
    return "started"



def recover(c):
    """Reconcile an orphan admission on next open, never restore its timer or authority."""
    from freehand import export
    from freehand.runtime.agent import SessionBusy
    pending = {}
    try:
        for entry in export.journal(c.dir):
            if entry.get("source") != "freehand-host":
                continue
            if entry.get("kind") == "delivery_guard_started":
                pending[entry["run"]] = entry
            elif entry.get("kind") == "delivery_guard_receipt":
                pending.pop((entry.get("receipt") or {}).get("run"), None)
        if not pending:
            return
        with c.agent._session_lock():
            # A live worker might have completed while the journal was being read.
            finished = {(e.get("receipt") or {}).get("run") for e in export.journal(c.dir)
                        if e.get("kind") == "delivery_guard_receipt" and e.get("source") == "freehand-host"}
            for run, event in pending.items():
                if run not in finished:
                    receipt = dict(protocol="DG/1", version=dg.VERSION, run=run, outcome="INCOMPLETE",
                                   acceptance="HOLD", start_utc=event.get("start_utc"), session=c.dir.name,
                                   reason="The host restarted; no guarded turn was resumed.",
                                   local_cleanup="unknown", remote_usage="unknown")
                    c.agent.journal("delivery_guard_receipt", source="freehand-host", receipt=receipt,
                                    summary=summary(receipt))
            c.mine()
    except (OSError, ValueError, SessionBusy):
        pass
