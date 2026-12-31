# SPDX-FileCopyrightText: 2026 ADADP AI LTD
# SPDX-License-Identifier: MIT
"""Freehand Windows DG/1 data, admission and one-turn accounting. No I/O on import."""
from __future__ import annotations

import hashlib
import re
import threading
import time
import unicodedata
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Protocol

NAME = "adadp-delivery-guard"
VERSION = "0.3.0"
ZIP_SHA256 = "6c17403992ecba63ebb39f91071f9917e83e16157e45ec48ad0e8f1d5abd6dd8"
MEMBERS = {
    "SKILL.md": "d6654e4cc78fa9700918d3ca076664cc52853e941b9fabd742dad54c97b5668d",
    "delivery-guard.json": "7412b5a89722819b8f4c5f718fca666820d1c2c7ec28b3a13e06fb297fb53ec1",
    "references/checks.md": "5008fdf5ab7f7d4ad9f242aaa296819ab3335c97eead16d717e54bcd1b10f015",
    "references/handoff.md": "eed023f7e0044838cf914cb0ef660e69aaaaff672d52308d9ee547a71b2045e5",
    "references/limits.md": "1f81af46849343ee91258f67a1d64a6306dc7e9db0fdccad9f308df022c2d7c9",
}
ROOT = Path(__file__).with_name("delivery_guard_data") / NAME
CONTROLS = dict(timer="enforced", calls="enforced", tools="enforced", agents="enforced",
                scope="unsupported", tokens="observed")
BASE = frozenset(("timer", "calls", "tools", "agents"))
MAXINT = 2_147_483_647
ID = r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}"
BATCH = r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}"
FIELDS = frozenset(("order", "batch", "mode", "wall", "calls", "tools", "agents", "tokens", "require", "allocation"))

def load_core(root: Path = ROOT) -> str | None:
    """Read a single verified snapshot; references and descriptor never become instructions."""
    core = None
    try:
        for name, digest in MEMBERS.items():
            with (root / name).open("rb") as stream:
                data = stream.read(16385)
            if len(data) > 16384 or hashlib.sha256(data).hexdigest() != digest:
                return None
            if name == "SKILL.md":
                core = data.decode("utf-8")
    except (OSError, UnicodeError):
        return None
    return core

@dataclass(frozen=True)
class Limits:
    wall_ms: int
    calls: int
    tools: int
    agents: int
    tokens: int | None = None

    def within(self, other: Limits) -> bool:
        return (self.wall_ms <= other.wall_ms and self.calls <= other.calls
                and self.tools <= other.tools and self.agents <= other.agents
                and (other.tokens is None or self.tokens is not None and self.tokens <= other.tokens))

@dataclass(frozen=True)
class Request:
    kind: str
    body: str = ""
    mode: str | None = None
    assignment: str | None = None
    limits: Limits | None = None
    required: frozenset[str] = frozenset()
    reason: str = ""
    allocation: tuple[int, int, int] | None = None

@dataclass(frozen=True)
class Grant:
    mode: str
    limits: Limits
    objective: str

class Resolver(Protocol):
    """The adapter must validate scope, evidence, issuer and atomic single-use before returning."""
    def reserve(self, name: str, mode: str | None, limits: Limits | None) -> Grant | None: ...

@dataclass(frozen=True)
class Decision:
    kind: str
    reason: str = ""
    mode: str = ""
    body: str = ""
    limits: Limits | None = None

def namespace(line: str) -> bool:
    n = unicodedata.normalize("NFKC", line).casefold()
    return n == "/" + NAME or n.startswith("/" + NAME + " ") or n.startswith("/" + NAME + "\t") or n.startswith("dg/")

def possible_intent(text: str) -> bool:
    """Reserve more spellings than the grammar accepts; never correct them into a command."""
    start = re.match(r"[\s\ufeff]*", text).end()
    n = unicodedata.normalize("NFKC", text[start:start + 128]).casefold()
    return n.startswith("dg/") or bool(re.match(r"/" + NAME + r"(?:[\s\ufeff]|$)", n))


def count(value: str, zero: bool = False) -> int:
    if len(value) > 10 or not re.fullmatch(r"(?:0|[1-9][0-9]*)" if zero else r"[1-9][0-9]*", value):
        raise ValueError
    n = int(value)
    if n > MAXINT:
        raise ValueError
    return n

def parse(text: str, *, direct: bool = True) -> Request:
    header, _, body = text.replace("\r\n", "\n").partition("\n")
    if not namespace(header):
        return Request("NORMAL")
    if not direct:
        return Request("INERT")
    def invalid() -> Request:
        return Request("HOLD", reason="Invalid or unsupported DG/1 header.")
    if (len(header.encode("utf-8", "surrogatepass")) > 1024
            or any(ch != " " and (ch.isspace() or ch == "\ufeff") for ch in header)):
        return invalid()
    if header == "/" + NAME and not body:
        return Request("PROBE")
    slash = re.fullmatch(r"/" + NAME + r" +(.+)", header)
    if slash and not unicodedata.normalize("NFKC", slash[1]).casefold().startswith("dg/"):
        if not slash[1].strip():
            return invalid()
        return Request("ADVICE", body="\n".join(filter(None, (slash[1], body))), mode="review",
                       limits=Limits(30000, 1, 0, 0), required=BASE)
    # Opt-in verifiable-delivery evidence (local, deterministic, no inference): evidence=<action> and a JSON body.
    evidence = re.fullmatch(r"(?:/" + NAME + r" +DG/1|DG/1 +invoke=" + NAME + r") +evidence=([a-z]+)", header)
    if evidence:
        if evidence[1] not in ("seal", "status", "approve", "checkwash", "checkwashrun", "acknowledge", "offscript", "export"):
            return invalid()
        if evidence[1] == "seal" and not body.strip():
            return invalid()
        return Request("EVIDENCE", body=body, mode=evidence[1])
    prefix = re.fullmatch(r"(?:/" + NAME + r" +DG/1|DG/1 +invoke=" + NAME + r") +([!-~ ]+)", header)
    if not prefix:
        return invalid()
    selector = prefix[1]
    if selector == "probe":
        return Request("PROBE") if not body.strip() else invalid()
    shorthand = re.fullmatch(r"use=(" + ID + r"\." + BATCH + r")", selector)
    if shorthand:
        return Request("BOUND", body=body, assignment=shorthand[1], required=BASE | {"scope"})
    fields: dict[str, str] = {}
    for word in re.split(" +", selector):
        key, sep, value = word.partition("=")
        if not sep or not value or key in fields or key not in FIELDS:
            return invalid()
        fields[key] = value
    mode = fields.get("mode")
    if mode not in ("review", "work", "verify") or not body.strip():
        return invalid()
    assignment = None
    if "order" in fields or "batch" in fields:
        if not re.fullmatch(ID, fields.get("order", "")) or not re.fullmatch(BATCH, fields.get("batch", "")):
            return invalid()
        assignment = fields["order"] + "." + fields["batch"]
    required = fields["require"].split(",") if "require" in fields else []
    if len(required) != len(set(required)) or not set(required) <= CONTROLS.keys():
        return invalid()
    try:
        wall = re.fullmatch(r"([1-9][0-9]*)([sm])", fields["wall"])
        if not wall:
            return invalid()
        wall_ms = count(wall[1]) * (1000 if wall[2] == "s" else 60000)
        if wall_ms > MAXINT:
            return invalid()
        limits = Limits(wall_ms, count(fields["calls"], zero="allocation" in fields), count(fields["tools"], True),
                        count(fields["agents"], True), count(fields["tokens"]) if "tokens" in fields else None)
    except (ValueError, KeyError):
        return invalid()
    allocation = None
    if "allocation" in fields:
        try:
            if (not assignment or mode not in ("work", "verify") or required or limits.tokens is not None
                    or limits.calls or limits.agents or limits.tools != 1 or fields["allocation"].count(":") != 2):
                return invalid()
            allocation = tuple(count(part) for part in fields["allocation"].split(":"))
        except ValueError:
            return invalid()
    req = BASE | set(required) | ({"scope"} if mode != "review" or assignment else set())
    if limits.tokens is not None:
        req |= {"tokens"}
    if "tokens" in req and limits.tokens is None:
        return invalid()
    kind = "INLINE" if allocation else "BOUND" if assignment else "REVIEW"
    return Request(kind, body, mode, assignment, limits, frozenset(req), allocation=allocation)

def admit(p: Request, *, core: str | None, idle: bool, shadowed: bool = False,
          controls: dict[str, str] | None = None, resolver: Resolver | None = None) -> Decision:
    def hold(reason: str) -> Decision:
        return Decision("HOLD", reason)
    if p.kind in ("NORMAL", "INERT", "HOLD"):
        return Decision(p.kind, p.reason)
    if core is None:
        return hold("The bundled Delivery Guard could not be verified.")
    if shadowed:
        return hold("A personal or project skill or command has the same name; neither copy ran.")
    if p.kind == "EVIDENCE":
        return Decision("EVIDENCE", mode=p.mode, body=p.body)
    if p.kind == "PROBE":
        return Decision("PROBE")
    if not idle:
        return hold("The session is already busy; this request was not queued.")
    if p.kind == "INLINE":
        if (not p.assignment or not p.allocation or not p.limits or p.mode not in ("work", "verify")
                or p.limits.calls or p.limits.tools != 1 or p.limits.agents or p.limits.tokens is not None):
            return hold("Invalid inline candidate request.")
        return Decision("ADMIT_INLINE", mode=p.mode, body=p.body, limits=p.limits)
    controls = CONTROLS if controls is None else controls
    missing = sorted(x for x in p.required if controls.get(x) != "enforced")
    if missing:
        return hold("Unavailable mandatory controls: " + ", ".join(missing) + ".")
    limits, mode, body = p.limits, p.mode, p.body
    if p.assignment:
        grant = resolver.reserve(p.assignment, mode, limits) if resolver else None
        if not grant:
            return hold("No matching, unconsumed trusted assignment.")
        mode, limits, body = grant.mode, limits or grant.limits, body or grant.objective
    if mode not in ("review", "work", "verify") or not limits or not body.strip():
        return hold("A trusted assignment is required for work and verification.")
    if mode != "review" and p.assignment is None:
        return hold("A trusted assignment is required for work and verification.")
    if limits.agents or (mode == "review" and limits.tools):
        return hold("This operation cannot enforce the requested tool or agent count.")
    return Decision("ADVICE" if p.kind == "ADVICE" else "ADMIT_" + mode.upper(),
                    mode=mode, body=body, limits=limits)

class Run:
    """Reservation and terminal arbitration. All timestamps use unrounded monotonic nanoseconds."""
    def __init__(self, limits: Limits, received_ns: int, *,
                 clock: Callable[[], int] = time.monotonic_ns, lock=None):
        self.limits, self.received_ns, self.clock = limits, received_ns, clock
        self.deadline = received_ns + limits.wall_ms * 1_000_000
        self.id = uuid.uuid4().hex
        self.lock = lock if lock is not None else threading.RLock()
        self.outcome: str | None = None
        self.decided_ns: int | None = None
        self.started = dict(calls=0, tools=0, agents=0)
        self.calls_dispatched = 0
        self.reason = ""
        self.usage: dict = {}

    def reserve(self, control: str) -> bool:
        with self.lock:
            if self.outcome is not None or self.clock() >= self.deadline:
                self.finish("TIMEOUT", "Wall deadline elapsed.")
                return False
            if self.started[control] >= getattr(self.limits, control):
                self.finish("HOLD" if getattr(self.limits, control) == 0 else "BUDGET_STOP",
                            f"{control} limit reached before dispatch.")
                return False
            self.started[control] += 1
            return True

    def mark_dispatch(self) -> bool:
        """Record entry to the transport boundary, not provider acknowledgment."""
        with self.lock:
            if self.outcome is not None or self.clock() >= self.deadline:
                self.finish("TIMEOUT", "Wall deadline elapsed.")
                return False
            if self.calls_dispatched >= self.started["calls"]:
                return False
            self.calls_dispatched += 1
            return True

    def finish(self, outcome: str, reason: str = "") -> bool:
        with self.lock:
            if self.outcome is not None:
                return False
            instant = self.clock()
            if instant >= self.deadline:
                outcome, reason = "TIMEOUT", "Wall deadline elapsed."
            elif outcome == "TIMEOUT":
                return False
            self.outcome, self.decided_ns, self.reason = outcome, instant, reason
            return True

    def receipt(self) -> dict:
        with self.lock:
            instant = self.decided_ns if self.decided_ns is not None else self.clock()
            return dict(protocol="DG/1", version=VERSION, package_sha256=ZIP_SHA256, run=self.id,
                        outcome=self.outcome, reason=self.reason, limit_ms=self.limits.wall_ms,
                        calls_limit=self.limits.calls, tools_limit=self.limits.tools, agents_limit=self.limits.agents,
                        elapsed_ms=(instant - self.received_ns) // 1_000_000,
                        overrun_ms=max(0, instant - self.deadline) // 1_000_000,
                        acceptance="HOLD", remote_usage="observed" if self.usage else "unknown",
                        usage=dict(self.usage), calls_reserved=self.started["calls"], calls_dispatched=self.calls_dispatched,
                        **{k + "_started": v for k, v in self.started.items()})

