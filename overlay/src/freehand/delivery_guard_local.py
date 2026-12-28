# SPDX-FileCopyrightText: 2026 ADADP AI LTD
# SPDX-License-Identifier: MIT
"""Deterministic inline candidates; existing conversation journal is the only store.

This does not open an operator-supplied path, execute code, or call a provider.
Journal history belongs to the trusted local Windows profile, not to the model.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field

EVENT = "delivery_guard_local"
MAX_TEXT = 8192
MAX_JOURNAL = 16 * 1024 * 1024
SCOPE = "inline_text"


class PolicyHold(ValueError):
    pass


def fingerprint(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def fields(body, names):
    def unique(pairs):
        obj = {}
        for k, v in pairs:
            if k in obj:
                raise ValueError
            obj[k] = v
        return obj
    if len(body) > 6 * MAX_TEXT:
        raise ValueError
    values = json.loads(body, object_pairs_hook=unique)
    if type(values) is not dict or values.keys() != set(names):
        raise ValueError
    if any(type(v) is not str or len(v.encode("utf-8")) > MAX_TEXT for v in values.values()):
        raise ValueError
    return values


def copy_fork_journal(source, target):
    """Copy complete visible records atomically, without private inline execution state or live admissions."""
    import os
    import uuid
    from freehand.runtime import osutil

    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_name(f".{target.name}.{os.getpid()}.{uuid.uuid4().hex[:6]}.tmp")
    try:
        with source.open("rb") as src, tmp.open("xb") as dst:
            for raw in src:
                if not raw.endswith(b"\n"):
                    continue  # a writer may still be finishing this record
                try:
                    event = json.loads(raw)
                except (ValueError, UnicodeError):
                    continue
                if not isinstance(event, dict):
                    continue
                kind = event.get("kind")
                if kind in (EVENT, "delivery_guard_started"):
                    continue
                if kind == "delivery_guard_receipt":
                    receipt = event.get("receipt")
                    if (event.get("local_candidate") is not None
                            or isinstance(receipt, dict)
                            and (receipt.get("scope") == SCOPE or receipt.get("local_operation") is not None)):
                        continue
                dst.write(raw)
        osutil.replace(tmp, target)
    finally:
        tmp.unlink(missing_ok=True)


def entries(directory, order):
    path = directory / "log" / "journal.jsonl"
    try:
        with path.open("rb") as f:
            raw = f.read(MAX_JOURNAL + 1)
    except FileNotFoundError:
        return []
    if len(raw) > MAX_JOURNAL:
        raise PolicyHold("History exceeds the bounded read limit.")
    # Do not turn corrupt accounting into a fresh allocation.
    result, admissions = [], {}
    for line in raw.splitlines():
        outer = json.loads(line)
        kind = outer.get("kind")
        inline_text = None
        if kind == "delivery_guard_started":
            if outer.get("source") == "freehand-host":
                admissions[outer.get("run")] = outer.get("session")
            continue
        if kind == "delivery_guard_receipt":
            receipt = outer.get("receipt") or {}
            inline_text = outer.get("local_candidate")
            entry = receipt.get("local_operation") or {}
            claimed_session = receipt.get("session")
        elif kind == EVENT:
            entry = outer
            claimed_session = None
        else:
            continue
        if entry.get("order") != order:
            continue
        if entry.get("source") != "freehand-host" or entry.get("schema") != 1:
            raise PolicyHold("Unrecognized local evidence.")
        admitted = admissions.get(entry.get("run"))
        origin = entry.get("session") or admitted
        if not origin or any(value is not None and value != origin for value in (admitted, claimed_session)):
            raise PolicyHold("Local evidence has missing or conflicting conversation origin.")
        if origin != directory.name:
            continue  # imported or copied history has no authority here
        if entry.get("phase") == "result" and entry.get("action") == "work":
            if type(inline_text) is not str or fingerprint(inline_text) != entry.get("candidate"):
                raise PolicyHold("Candidate evidence is unavailable or does not match its digest.")
            entry = {**entry, "text": inline_text}
        result.append(entry)
    return result


@dataclass
class Progress:
    policy: tuple[int, int, int]
    work: dict = field(default_factory=dict)
    checked: dict = field(default_factory=dict)
    wall_ms: int = 0
    spent: int = 0
    warned: bool = False
    pending: bool = False
    subject: tuple | None = None
    reserved: dict | None = None

    @classmethod
    def read(cls, history, policy):
        p = cls(policy)
        seen_runs = set()
        for event in history:
            if tuple(event["policy"]) != policy:
                raise PolicyHold("The allocation is fixed for this order in this conversation.")
            batch, action, run_id = event["batch"], event["action"], event["run"]
            if type(event["warning"]) is not bool:
                raise PolicyHold("Invalid allocation warning evidence.")
            if event["phase"] == "reserve":
                if p.reserved is not None:
                    raise PolicyHold("Unreconciled reservation.")
                if (run_id in seen_runs or action not in ("work", "verify")
                        or p.spent >= policy[1] or p.wall_ms >= policy[0]
                        or action == "work" and p.percent() >= 85):
                    raise PolicyHold("Invalid or over-budget reservation.")
                if action == "work":
                    p.require_work_progress()
                if event["warning"] != p.warning_due(reserved=1):
                    raise PolicyHold("Invalid allocation warning evidence.")
                seen_runs.add(run_id)
                p.reserved = event
                p.spent += 1
            elif event["phase"] == "result":
                reservation = p.reserved
                if (reservation is None or reservation["run"] != run_id or reservation["batch"] != batch
                        or action not in (reservation["action"], "aborted")):
                    raise PolicyHold("Result does not match its reservation.")
                elapsed = event["elapsed_ms"]
                if type(elapsed) is not int or not 0 <= elapsed <= policy[0] - p.wall_ms:
                    raise PolicyHold("Invalid cumulative time evidence.")
                # The reserve was counted above, but the result has not yet charged
                # wall time or a batch. A reserved warning is echoed by its result.
                result_warning = reservation["warning"] or p.warning_due(
                    elapsed=elapsed, new_batch=int(action == "work"))
                if event["warning"] != result_warning:
                    raise PolicyHold("Invalid allocation warning evidence.")
                if action == "work":
                    subject = event["baseline"], event["criterion"]
                    if (batch in p.work or p.subject not in (None, subject)
                            or any(w["candidate"] == event["candidate"] for w in p.work.values())):
                        raise PolicyHold("Conflicting or duplicate candidate evidence.")
                    p.work[batch], p.subject = event, subject
                elif action == "verify":
                    work = p.work.get(batch)
                    if (work is None or batch in p.checked or event["candidate_batch"] != batch
                            or event["candidate"] != work["candidate"]
                            or event["passed"] is not (work["candidate"] == work["criterion"])):
                        raise PolicyHold("Result is not an exact check of the recorded candidate.")
                    p.checked[batch] = event
                p.wall_ms += elapsed
                p.reserved = None
            else:
                raise PolicyHold("Unknown local evidence event.")
            p.warned |= event["warning"]
        p.pending = p.reserved is not None
        return p

    def percent(self, *, reserved=0, elapsed=0, new_batch=0):
        total_ms, operations, batches = self.policy
        return max((self.wall_ms + elapsed) * 100 // total_ms,
                   (self.spent + reserved) * 100 // operations,
                   (len(self.work) + new_batch) * 100 // batches)

    def warning_due(self, **consumption):
        return not self.warned and self.percent(**consumption) >= 70

    def require_work_progress(self):
        if any(v["passed"] for v in self.checked.values()):
            raise PolicyHold("This exact criterion already passed; independent acceptance remains separate.")
        if self.stalled():
            raise PolicyHold("Stall: two failed repairs or two unclosed batches. "
                             "Verify existing evidence or review the order.")

    def stalled(self):
        # A reproduced baseline is not a failed repair. A check is counted once.
        failed = sum(not v["passed"] for v in self.checked.values())
        unclosed = sum(b not in self.checked for b in self.work)
        return (failed >= 2 and not any(v["passed"] for v in self.checked.values())) or unclosed >= 2


def operation(p, state, batch):
    """Choose one bounded action. No file locations supplied by input are ever interpreted."""
    if p.mode == "work":
        v = fields(p.body, ("baseline", "find", "replace", "expected"))
        b, find, repl, expected = (v[k] for k in ("baseline", "find", "replace", "expected"))
        start = b.find(find)
        if not find or start < 0 or b.find(find, start + 1) >= 0 or find == repl or b == expected:
            raise PolicyHold("Expected one literal change to a failing baseline.")
        candidate = b[:start] + repl + b[start + len(find):]
        if len(candidate.encode("utf-8")) > MAX_TEXT:
            raise PolicyHold("Candidate exceeds the inline text limit.")
        subject = fingerprint(b), fingerprint(expected)
        if state.subject not in (None, subject):
            raise PolicyHold("The baseline or criterion changed. Open a new order after review.")
        identity = fingerprint(candidate)
        if batch in state.work or any(w["candidate"] == identity for w in state.work.values()):
            raise PolicyHold("Unchanged candidate or reused batch; no operation was reserved.")
        state.require_work_progress()
        return {"action": "work", "baseline": subject[0], "criterion": subject[1],
                "candidate": identity, "text": candidate}
    v = fields(p.body, ("candidate",))
    work = state.work.get(batch)
    if not work or work["candidate"] != v["candidate"] or fingerprint(work["text"]) != v["candidate"]:
        raise PolicyHold("No exact candidate in this conversation for that batch.")
    # Reopening an exact check reuses the durable result without another operation.
    if batch in state.checked:
        return {"action": "reuse", "candidate": v["candidate"], "passed": state.checked[batch]["passed"],
                "check_run": state.checked[batch]["run"]}
    return {"action": "verify", "candidate_batch": batch, "candidate": v["candidate"],
            "passed": fingerprint(work["text"]) == work["criterion"]}
