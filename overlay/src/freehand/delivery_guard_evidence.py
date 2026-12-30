# SPDX-FileCopyrightText: 2026 ADADP AI LTD
# SPDX-License-Identifier: MIT
"""Delivery Guard verifiable-delivery evidence: opt-in, local, deterministic. No model call, no network.

Commands (explicitly typed or pasted by the operator, like every Delivery Guard command):

  /adadp-delivery-guard DG/1 evidence=seal       {"requirement": ..., "scope": ..., "exclusions": ..., "files": [...],
                                                 "review": "<run of a Delivery Guard review receipt>"}
  /adadp-delivery-guard DG/1 evidence=status     {"seal": "<run>"}            (or {} for the latest seal)
  /adadp-delivery-guard DG/1 evidence=approve    {"seal": "<run>", "decision": "approved" | "rejected", "note": ...}
  /adadp-delivery-guard DG/1 evidence=checkwash  {"seal": "<run>"}            (or {}); local test-integrity checks
                                                                            (experimental)
  /adadp-delivery-guard DG/1 evidence=offscript  {"seal": "<run>", "path": "relative/record.json"}  (or "record": {...})
  /adadp-delivery-guard DG/1 evidence=export     {"seal": "<run>", "pull_request": 12, "preview": true}

Each command writes an ordinary host receipt (acceptance stays HOLD) with an "evidence" object. Evidence lives in the
conversation journal only; later commands read it back from there, bound to this conversation.

A seal that names a review receipt ("review") is bound review evidence: it records that receipt's ID, the exact
review input and the host's review outcome. A seal without one is a standalone state capture: its host outcome is
CAPTURED, never FINISHED, so it never claims that a model reviewed the content. Either way the host outcome is
separate from the human decision (pending, approved or rejected). Evidence that could not be read completely is
recorded as incomplete and never looks clean.
"""
from __future__ import annotations

import ast
import hashlib
import json
import os
import re
import subprocess
import time
import uuid
from pathlib import Path

SCHEMA = "delivery-guard.evidence/1"
ACTIONS = ("seal", "status", "approve", "checkwash", "offscript", "export")
MAX_TEXT = 64 * 1024
MAX_FILES = 200
MAX_FILE_BYTES = 8 * 1024 * 1024
MAX_JOURNAL = 16 * 1024 * 1024
MAX_RECORD = 256 * 1024
RUN = re.compile(r"[0-9a-f]{32}")
SHA256 = re.compile(r"[0-9a-fA-F]{64}")
COMMIT = re.compile(r"[0-9a-fA-F]{40}|[0-9a-fA-F]{64}")
EXPORT_DIR = "delivery-guard-evidence"


class EvidenceHold(ValueError):
    pass


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canonical(value) -> bytes:
    """Deterministic JSON: sorted keys, no insignificant whitespace, UTF-8."""
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def parse_body(body: str, allowed, required=frozenset()) -> dict:
    def unique(pairs):
        obj = {}
        for k, v in pairs:
            if k in obj:
                raise EvidenceHold("The evidence body repeats a field.")
            obj[k] = v
        return obj
    if len(body.encode("utf-8", "surrogatepass")) > 4 * MAX_TEXT:
        raise EvidenceHold("The evidence body is too large.")
    try:
        value = json.loads(body, object_pairs_hook=unique)
    except (ValueError, RecursionError):
        raise EvidenceHold("The evidence body must be one JSON object.") from None
    if type(value) is not dict:
        raise EvidenceHold("The evidence body must be one JSON object.")
    unknown = sorted(set(value) - set(allowed))
    if unknown:
        raise EvidenceHold("Unknown evidence field: " + ", ".join(unknown) + ".")
    missing = sorted(set(required) - set(value))
    if missing:
        raise EvidenceHold("Missing evidence field: " + ", ".join(missing) + ".")
    return value


def text_field(value, name, *, limit=MAX_TEXT, allow_empty=True) -> str:
    if type(value) is not str or len(value.encode("utf-8", "surrogatepass")) > limit:
        raise EvidenceHold("The " + name + " must be text of at most " + str(limit) + " bytes.")
    if not allow_empty and not value.strip():
        raise EvidenceHold("The " + name + " must not be empty.")
    return value


# ---- git and files (read-only) ------------------------------------------------------------------------------------

def _git(cwd: Path, *args: str):
    env = {**os.environ, "GIT_OPTIONAL_LOCKS": "0", "GIT_TERMINAL_PROMPT": "0", "LC_ALL": "C"}
    from freehand.runtime import oscompat
    try:  # oscompat.hidden(): no console window flashes on Windows
        done = subprocess.run(["git", "--no-optional-locks", "-C", str(cwd), *args], capture_output=True, timeout=20,
                              env=env, stdin=subprocess.DEVNULL, **oscompat.hidden())
    except (OSError, subprocess.TimeoutExpired):
        return None
    return done.stdout if done.returncode == 0 else None


def _git_ok(cwd: Path, *args: str, allowed=(0,)):
    """(ok, stdout). ok is False when Git could not run or exited with a status outside allowed."""
    env = {**os.environ, "GIT_OPTIONAL_LOCKS": "0", "GIT_TERMINAL_PROMPT": "0", "LC_ALL": "C"}
    from freehand.runtime import oscompat
    try:  # oscompat.hidden(): no console window flashes on Windows
        done = subprocess.run(["git", "--no-optional-locks", "-C", str(cwd), *args], capture_output=True, timeout=20,
                              env=env, stdin=subprocess.DEVNULL, **oscompat.hidden())
    except (OSError, subprocess.TimeoutExpired):
        return False, b""
    return done.returncode in allowed, done.stdout


def _git_stderr(cwd: Path, *args: str):
    """(git ran, stderr)."""
    env = {**os.environ, "GIT_OPTIONAL_LOCKS": "0", "GIT_TERMINAL_PROMPT": "0", "LC_ALL": "C"}
    from freehand.runtime import oscompat
    try:  # oscompat.hidden(): no console window flashes on Windows
        done = subprocess.run(["git", "--no-optional-locks", "-C", str(cwd), *args], capture_output=True, timeout=20,
                              env=env, stdin=subprocess.DEVNULL, **oscompat.hidden())
    except (OSError, subprocess.TimeoutExpired):
        return False, b""
    return True, done.stderr


def repository(cwd) -> dict:
    """HEAD and a digest of the working tree changes (staged, unstaged and untracked files).

    A Git read that fails is recorded in "incomplete"; the digest is then None, so a failed read can never look
    like an unchanged, clean tree."""
    if cwd is None:
        return {"available": False, "reason": "no project folder", "incomplete": []}
    cwd = Path(cwd)
    ok, top = _git_ok(cwd, "rev-parse", "--show-toplevel")
    if not ok:
        # "not a repository" is a normal answer; Git that cannot run, or a broken repository, is incomplete.
        ran, err = _git_stderr(cwd, "rev-parse", "--show-toplevel")
        if ran and (b"not a git repository" in err.lower()):
            return {"available": False, "reason": "not a Git repository", "incomplete": []}
        return {"available": False, "reason": "Git could not read the repository",
                "incomplete": ["git rev-parse failed"]}
    root = Path(top.decode("utf-8", "surrogateescape").strip())
    incomplete = []
    ok, head_raw = _git_ok(root, "rev-parse", "--verify", "-q", "HEAD", allowed=(0, 1))
    if not ok:
        incomplete.append("git rev-parse HEAD failed")
    head = head_raw.decode().strip().lower() if ok and head_raw.strip() else None
    reads = {}
    for key, args in (("staged", ("diff", "--cached", "--no-color", "--no-ext-diff", "--binary")),
                      ("unstaged", ("diff", "--no-color", "--no-ext-diff", "--binary")),
                      ("untracked", ("ls-files", "--others", "--exclude-standard", "-z"))):
        ok, out = _git_ok(root, *args)
        if not ok:
            incomplete.append("git " + args[0] + " failed")
        reads[key] = out if ok else b""
    staged, unstaged, untracked = reads["staged"], reads["unstaged"], reads["untracked"]
    parts = [b"staged\0", staged, b"\0unstaged\0", unstaged, b"\0untracked\0"]
    for name in sorted(n for n in untracked.split(b"\0") if n):
        path = root / name.decode("utf-8", "surrogateescape")
        try:
            digest = sha256(path.read_bytes()) if path.is_file() and not path.is_symlink() else "not-a-regular-file"
        except OSError:
            digest = "unreadable"
            incomplete.append("untracked file could not be read")
        parts += [name, b"\0", digest.encode(), b"\0"]
    return {"available": True, "root": root, "head": head if head and COMMIT.fullmatch(head) else None,
            "changes_sha256": None if incomplete else sha256(b"".join(parts)),
            "dirty": bool(staged or unstaged or untracked.strip(b"\0")), "incomplete": incomplete}


def project_root(cwd):
    repo = repository(cwd)
    if repo["available"]:
        return repo["root"], repo
    return (Path(cwd) if cwd is not None else None), repo


def safe_relative(root: Path, rel) -> Path:
    if type(rel) is not str or not rel or len(rel) > 1024 or "\0" in rel:
        raise EvidenceHold("Each file must be a relative path inside the project.")
    p = Path(rel.replace("\\", "/"))
    if p.is_absolute() or re.match(r"^[A-Za-z]:", rel) or any(part in ("..", "") for part in p.parts):
        raise EvidenceHold("Each file must be a relative path inside the project: " + rel[:120])
    try:
        resolved = (root / p).resolve(strict=True)
        resolved.relative_to(root.resolve())
    except (OSError, ValueError):
        raise EvidenceHold("File not found inside the project: " + rel[:120]) from None
    if not resolved.is_file():
        raise EvidenceHold("Not a regular file: " + rel[:120])
    if resolved.stat().st_size > MAX_FILE_BYTES:
        raise EvidenceHold("File is too large to fingerprint: " + rel[:120])
    return resolved


def file_hashes(root, files) -> list:
    if type(files) is not list or len(files) > MAX_FILES:
        raise EvidenceHold("files must be a list of at most " + str(MAX_FILES) + " relative paths.")
    if files and root is None:
        raise EvidenceHold("Files can be fingerprinted only inside a project folder.")
    out, seen = [], set()
    for rel in files:
        path = safe_relative(root, rel)
        name = Path(rel.replace("\\", "/")).as_posix()
        if name in seen:
            raise EvidenceHold("files repeats " + name)
        seen.add(name)
        out.append({"path": name, "sha256": sha256(path.read_bytes())})
    return out


MAX_SNAPSHOT_FILES = 5000
MAX_SNAPSHOT_BYTES = 256 * 1024 * 1024


def workspace_snapshot(cwd) -> dict:
    """Observe project state: Git HEAD, the working-tree change digest and a digest of every project file.

    Recorded on a review receipt when the review starts (review time) and again when it ends, and compared with the
    seal-time state later. A read that fails is listed in "incomplete"; such a snapshot never compares as equal."""
    root, repo = project_root(cwd)
    snap = {"git_available": bool(repo["available"]), "commit": repo.get("head"),
            "changes_sha256": repo.get("changes_sha256") if repo["available"] else None,
            "dirty": repo.get("dirty") if repo["available"] else None}
    incomplete = list(repo.get("incomplete") or [])
    if not repo["available"]:
        snap["git_reason"] = repo.get("reason")
    entries = []
    if root is not None and repo["available"]:
        ok, listed = _git_ok(root, "ls-files", "--cached", "--others", "--exclude-standard", "-z")
        if not ok:
            incomplete.append("git ls-files failed")
            listed = b""
        names = sorted(set(n for n in listed.split(b"\0") if n))
    elif root is not None and root.is_dir():
        names = []
        count = 0
        for base, dirs, files in os.walk(root):
            dirs[:] = sorted(d for d in dirs if d not in (".git", "node_modules", "__pycache__", ".venv"))
            for f in sorted(files):
                names.append(os.path.relpath(os.path.join(base, f), root).encode("utf-8", "surrogateescape"))
                count += 1
                if count > MAX_SNAPSHOT_FILES:
                    break
            if count > MAX_SNAPSHOT_FILES:
                break
        names.sort()
    else:
        names = []
    if len(names) > MAX_SNAPSHOT_FILES:
        incomplete.append("too many project files to fingerprint at review time")
        names = names[:MAX_SNAPSHOT_FILES]
    total = 0
    for raw in names:
        rel = raw.decode("utf-8", "surrogateescape")
        path = root / rel
        try:
            if path.is_symlink():
                digest = "symlink:" + sha256(os.fsencode(os.readlink(path)))
            elif not path.exists():
                digest = "missing"  # tracked file deleted in the working tree
            elif not path.is_file():
                digest = "not-a-regular-file"
            else:
                size = path.stat().st_size
                total += size
                if total > MAX_SNAPSHOT_BYTES:
                    incomplete.append("project files too large to fingerprint at review time")
                    break
                digest = sha256(path.read_bytes())
        except OSError:
            digest = "unreadable"
            incomplete.append("project file could not be read at review time: " + rel[:120])
        entries.append([rel, digest])
    # A capture is an observation over an interval, not an atomic workspace snapshot.
    # In particular the Git change digest is read before the aggregate file digest. A
    # concurrent edit can otherwise produce a mixed-time identity. Re-read the Git
    # state and inventory at the end; any observed drift makes this capture ineligible
    # for review binding. Do not wait for capture in the dispatch/timer path.
    if root is not None and repo["available"]:
        final_root, final_repo = project_root(cwd)
        if (not final_repo.get("available") or final_root != root
                or final_repo.get("head") != repo.get("head")
                or final_repo.get("changes_sha256") != repo.get("changes_sha256")
                or final_repo.get("dirty") != repo.get("dirty")):
            incomplete.append("project Git state changed during workspace capture")
        if final_repo.get("incomplete"):
            incomplete.append("final Git state could not be read during workspace capture")
        ok, final_listed = _git_ok(root, "ls-files", "--cached", "--others", "--exclude-standard", "-z")
        final_names = sorted(set(n for n in final_listed.split(b"\0") if n)) if ok else None
        if not ok or final_names != names:
            incomplete.append("project file inventory changed or could not be read during workspace capture")
    snap["files_count"] = len(entries)
    snap["files_sha256"] = None if incomplete else sha256(canonical(entries))
    snap["files"] = {rel: digest for rel, digest in entries}
    if incomplete:
        snap["incomplete"] = sorted(set(incomplete))
    return snap



def capture_path(directory, run, phase) -> Path:
    """Sidecar file of a background workspace capture (phase: start or end) of one review run."""
    return Path(directory) / EXPORT_DIR / ("workspace-" + str(run) + "-" + phase + ".json")


# Identifies this host process, so capture completion and review dispatch can be ordered on one monotonic clock.
PROCESS_CLOCK = uuid.uuid4().hex


def save_capture(directory, run, phase, snap) -> None:
    """Record a finished background capture atomically. Never touches the journal or the controller lock."""
    snap = {**snap, "capture_timing": {"clock": PROCESS_CLOCK, "completed_monotonic_ns": time.monotonic_ns()}}
    path = capture_path(directory, run, phase)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + "." + str(os.getpid()) + ".tmp")
    tmp.write_text(json.dumps(snap, ensure_ascii=False), "utf-8")
    os.replace(tmp, path)


def load_capture(directory, run, phase):
    try:
        data = json.loads(capture_path(directory, run, phase).read_text("utf-8"))
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def start_capture_timing(directory, run) -> dict:
    """Whether the start-of-review background capture had finished (sidecar written) when the review was dispatched.
    Called at the first transport dispatch; only a capture already on disk then can be review-time state."""
    done = load_capture(directory, run, "start") if isinstance(run, str) and RUN.fullmatch(run) else None
    timing = done.get("capture_timing") if isinstance(done, dict) else None
    return {"clock": PROCESS_CLOCK,
            "dispatched_monotonic_ns": time.monotonic_ns(),
            "start_capture_complete_before_dispatch": isinstance(done, dict),
            "start_capture_completed_monotonic_ns": timing.get("completed_monotonic_ns")
            if isinstance(timing, dict) else None}


def start_capture_verified(review: dict, start) -> tuple:
    """(verified, reason). A start capture is review-time state only if the host recorded that it had finished
    before the review was dispatched, in this same process, no later than the recorded dispatch."""
    timing = review.get("capture_timing")
    if not isinstance(timing, dict):
        return False, ("the host did not record whether the start-of-review workspace capture had finished before "
                       "the review was dispatched")
    if timing.get("start_capture_complete_before_dispatch") is not True:
        return False, ("the start-of-review workspace capture had not finished before the review was dispatched, so "
                       "it is a later observation, not verified review-time state")
    cap = start.get("capture_timing") if isinstance(start, dict) else None
    if isinstance(cap, dict):
        dispatched = timing.get("dispatched_monotonic_ns")
        completed = cap.get("completed_monotonic_ns")
        if cap.get("clock") != timing.get("clock") or not isinstance(dispatched, int) \
                or not isinstance(completed, int) or completed > dispatched:
            return False, ("the start-of-review workspace capture finished after the review was dispatched or in "
                           "another host process, so it is a later observation, not verified review-time state")
    return True, ""


def review_captures(directory, receipt: dict, review: dict) -> dict:
    """The review receipt's review dict with host-observed workspace captures filled in from the background
    capture sidecars when the receipt itself does not carry them. Missing captures stay missing (unverified)."""
    out = dict(review)
    run = receipt.get("run")
    if not isinstance(run, str) or not RUN.fullmatch(run):
        return out
    for key, phase in (("snapshot", "start"), ("snapshot_end", "end")):
        if not isinstance(out.get(key), dict):
            got = load_capture(directory, run, phase)
            if got is not None:
                out[key] = got
    return out


def snapshot_summary(snap) -> dict:
    """The snapshot without its per-file map (kept small for receipts and reports)."""
    return {k: v for k, v in snap.items() if k != "files"}


def compare_snapshots(review_time: dict, seal_time: dict, listed=()) -> list:
    """Reasons why the seal-time project state differs from the review-time snapshot (empty: same state)."""
    reasons = []
    if bool(review_time.get("git_available")) != bool(seal_time.get("git_available")):
        reasons.append("Git repository availability changed between the review and the seal")
    elif review_time.get("git_available"):
        if review_time.get("commit") != seal_time.get("commit"):
            reasons.append("Git HEAD changed between the review and the seal")
        if review_time.get("changes_sha256") != seal_time.get("changes_sha256"):
            reasons.append("Working tree changes differ between the review and the seal")
    if review_time.get("files_sha256") != seal_time.get("files_sha256"):
        reasons.append("Project files differ between the review and the seal")
        before, after = review_time.get("files") or {}, seal_time.get("files") or {}
        changed = sorted(p for p in set(before) | set(after) if before.get(p) != after.get(p))
        if changed:
            reasons[-1] += ": " + ", ".join(changed[:10]) + (" ..." if len(changed) > 10 else "")
    for item in listed:
        path = item["path"]
        before = (review_time.get("files") or {}).get(path)
        if before is not None and before != item.get("sha256"):
            reasons.append("Reviewed file differs from its review-time content: " + path)
    return reasons


def current_file_hashes(root, recorded) -> list:
    out = []
    for item in recorded:
        try:
            digest = sha256(safe_relative(root, item["path"]).read_bytes()) if root is not None else None
        except (EvidenceHold, OSError):
            digest = None
        out.append({"path": item["path"], "sha256": digest})
    return out


# ---- journal --------------------------------------------------------------------------------------------------------

def evidence_receipts(directory) -> list:
    directory = Path(directory)
    path = directory / "log" / "journal.jsonl"
    try:
        with path.open("rb") as f:
            raw = f.read(MAX_JOURNAL + 1)
    except FileNotFoundError:
        return []
    if len(raw) > MAX_JOURNAL:
        raise EvidenceHold("History exceeds the bounded read limit.")
    out = []
    for line in raw.splitlines():
        try:
            event = json.loads(line)
        except (ValueError, UnicodeError):
            continue
        if not isinstance(event, dict) or event.get("kind") != "delivery_guard_receipt" \
                or event.get("source") != "freehand-host":
            continue
        receipt = event.get("receipt")
        ev = receipt.get("evidence") if isinstance(receipt, dict) else None
        if isinstance(ev, dict) and ev.get("schema") == SCHEMA and receipt.get("session") == directory.name:
            out.append(receipt)
    return out


def host_receipts(directory) -> list:
    """Every Delivery Guard host receipt in this conversation, in journal order."""
    directory = Path(directory)
    path = directory / "log" / "journal.jsonl"
    try:
        with path.open("rb") as f:
            raw = f.read(MAX_JOURNAL + 1)
    except FileNotFoundError:
        return []
    if len(raw) > MAX_JOURNAL:
        raise EvidenceHold("History exceeds the bounded read limit.")
    out = []
    for line in raw.splitlines():
        try:
            event = json.loads(line)
        except (ValueError, UnicodeError):
            continue
        if not isinstance(event, dict) or event.get("kind") != "delivery_guard_receipt" \
                or event.get("source") != "freehand-host":
            continue
        receipt = event.get("receipt")
        if isinstance(receipt, dict) and receipt.get("session") == directory.name:
            out.append(receipt)
    return out


REVIEW_MODES = ("review", "bound", "advice")


def find_review(directory, run):
    """The named Delivery Guard review receipt, with the exact review input the host recorded."""
    if type(run) is not str or not RUN.fullmatch(run):
        raise EvidenceHold("review must be the run ID of a Delivery Guard review receipt in this conversation.")
    for r in host_receipts(directory):
        if r.get("run") != run:
            continue
        if isinstance(r.get("evidence"), dict) or r.get("mode") not in REVIEW_MODES:
            raise EvidenceHold("That receipt is not a Delivery Guard review receipt. Seal without review for a "
                               "state capture.")
        review = r.get("review")
        if not isinstance(review, dict) or type(review.get("input")) is not str:
            raise EvidenceHold("That review receipt does not record its review input, so the seal cannot bind the "
                               "exact review inputs.")
        if sha256(review["input"].encode("utf-8")) != review.get("input_sha256"):
            raise EvidenceHold("That review receipt's recorded input does not match its fingerprint.")
        return r, review
    raise EvidenceHold("No Delivery Guard receipt with that run ID in this conversation.")


def find_seal(history, run) -> dict:
    seals = [r for r in history if r["evidence"].get("action") == "seal" and r.get("outcome") == "FINISHED"]
    if run is None:
        if not seals:
            raise EvidenceHold("No sealed evidence in this conversation. Seal the requirement first.")
        return seals[-1]
    if type(run) is not str or not RUN.fullmatch(run):
        raise EvidenceHold("seal must be the run ID of a sealed receipt in this conversation.")
    for r in seals:
        if r.get("run") == run:
            return r
    raise EvidenceHold("No sealed evidence with that run ID in this conversation.")


def latest_for(history, seal_run, action):
    found = None
    for r in history:
        ev = r["evidence"]
        if ev.get("seal") == seal_run and ev.get("action") == action and r.get("outcome") == "FINISHED":
            found = {**ev, "_run": r.get("run")}
    return found


# ---- staleness ------------------------------------------------------------------------------------------------------

def staleness(seal_ev: dict, cwd, requirement=None) -> dict:
    """Compare what was sealed with the project as it is now."""
    sealed = seal_ev["reviewed"]
    reasons = []
    root, repo = project_root(cwd)
    if bool(sealed.get("git_available")) != bool(repo["available"]):
        reasons.append("Git repository availability changed")
    elif repo["available"]:
        if sealed.get("commit") != repo.get("head"):
            reasons.append("Git HEAD changed")
        if repo.get("changes_sha256") is not None and sealed.get("changes_sha256") != repo.get("changes_sha256"):
            reasons.append("Working tree changes differ from the sealed state")
    incomplete = list(repo.get("incomplete") or [])
    if sealed.get("incomplete"):
        incomplete.append("The seal itself was recorded with incomplete Git state")
    if repo["available"] and repo.get("changes_sha256") is None and not incomplete:
        incomplete.append("Working tree state unavailable")
    now = current_file_hashes(root, sealed.get("files", []))
    changed = [a["path"] for a, b in zip(sealed.get("files", []), now) if a["sha256"] != b["sha256"]]
    if changed:
        reasons.append("Reviewed files changed or are missing: " + ", ".join(changed))
    if any(b["sha256"] is None for b in now):
        incomplete.append("A reviewed file is missing or unreadable now")
    if requirement is not None and sha256(requirement.encode("utf-8")) != seal_ev["fingerprints"]["requirement"]:
        reasons.append("Requirement differs from the sealed requirement")
    binding = seal_ev.get("review_binding")
    diverged = isinstance(binding, dict) and bool(binding.get("diverged_from_review"))
    if diverged:
        # The seal captured the project after the review, and it had changed: never current for that review.
        reasons = ["Diverged from the review: " + x for x in binding.get("reasons") or []] + reasons
    return {"stale": bool(reasons), "reasons": reasons, "incomplete": bool(incomplete),
            "diverged_from_review": diverged,
            "incomplete_reasons": sorted(set(incomplete)),
            "current": {"commit": repo.get("head"),
                        "changes_sha256": repo.get("changes_sha256") if repo["available"] else None, "files": now}}


# ---- CheckWash: deterministic test-integrity smells ----------------------------------------------------------------

TEST_FILE = re.compile(r"(^|/)(tests?|__tests__|spec)/|(^|/)(test_[^/]+|[^/]+_test|[^/]+\.(test|spec))\.[A-Za-z0-9]+$|"
                       r"(^|/)conftest\.py$")
SKIP_PATTERNS = [
    (re.compile(r"@\s*(?:pytest\.mark\.(?:skip|skipif|xfail)|unittest\.skip|unittest\.skipIf|unittest\.skipUnless|"
                r"unittest\.expectedFailure|Ignore\b)"), "skipped or disabled test"),
    (re.compile(r"\bpytest\.(?:skip|xfail|importorskip)\s*\("), "skipped test"),
    (re.compile(r"\b(?:it|test|describe|context|suite)\.(?:skip|todo|failing)\s*\(|\b(?:xit|xtest|xdescribe)\s*\("),
     "skipped or disabled test"),
    (re.compile(r"\b(?:t|b)\.Skip(?:Now|f)?\s*\("), "skipped test"),
    (re.compile(r"#\[\s*ignore\s*\]"), "skipped test"),
]
TAUTOLOGY_PATTERNS = [
    (re.compile(r"^\s*assert\s+(?:True|1)\s*(?:,.*)?$"), "always-true assertion"),
    (re.compile(r"^\s*assert\s+(.+?)\s*==\s*\1\s*(?:,.*)?$"), "tautological assertion"),
    (re.compile(r"\bassert(?:True)?\s*\(\s*(?:true|True|1)\s*\)"), "always-true assertion"),
    (re.compile(r"\bexpect\s*\(\s*(true|1)\s*\)\s*\.\s*(?:toBe|toEqual|toStrictEqual)\s*\(\s*\1\s*\)"),
     "tautological assertion"),
    (re.compile(r"\bexpect\s*\(\s*true\s*\)\s*\.\s*toBeTruthy\s*\(\s*\)"), "always-true assertion"),
]
def tautology(line: str) -> str | None:
    for pattern, what in TAUTOLOGY_PATTERNS:
        if pattern.search(line):
            return what
    # Recognize literal True in a top-level Python assert disjunction, not strings or nested ANDs.
    if not line.lstrip().startswith("assert "):
        return None
    try:
        statements = ast.parse(line.strip()).body
    except SyntaxError:
        return None
    if len(statements) == 1 and isinstance(statements[0], ast.Assert):
        test = statements[0].test
        if isinstance(test, ast.BoolOp) and isinstance(test.op, ast.Or) and any(
                isinstance(value, ast.Constant) and value.value is True for value in test.values):
            return "always-true assertion"
    return None


EMPTY_BODY = re.compile(r"^\s*(?:pass|\.\.\.)\s*$")
TEST_DEF = re.compile(r"^\s*(?:async\s+)?def\s+(test\w*)\s*\(")
ASSERT_LINE = re.compile(r"\bassert\b|\bexpect\s*\(|\bshould\b|\.to(?:Be|Equal|Throw)|Assert\.")
STRENGTH = [
    (3, re.compile(r"==|!=|\btoBe\b|\btoEqual\b|\btoStrictEqual\b|\bassertEqual\b|\bassertEquals\b|toMatchSnapshot|"
                   r"\bassertRaises\b|\btoThrow\b|\bpytest\.raises\b")),
    (2, re.compile(r"<=|>=|<|>|\bin\b|toBeGreaterThan|toBeLessThan|toContain|assertIn\b|Contains")),
    (1, re.compile(r"is\s+not\s+None|is\s+None|toBeTruthy|toBeDefined|toBeFalsy|assertIsNotNone|assertTrue\b|"
                   r"assertFalse\b|assertIsNone|isinstance")),
]


def strength(line: str) -> int:
    for level, pattern in STRENGTH:
        if pattern.search(line):
            return level
    return 0


def is_test_file(path: str) -> bool:
    return bool(TEST_FILE.search(path.replace("\\", "/")))


def parse_diff(diff: str) -> list:
    """Unified diff -> [(path, removed lines, added lines)] for test files only."""
    files, path, removed, added = [], None, [], []
    for line in diff.splitlines():
        if line.startswith("diff --git "):
            if path is not None:
                files.append((path, removed, added))
            m = re.match(r"diff --git a/(.*) b/(.*)$", line)
            path, removed, added = (m.group(2) if m else line), [], []
        elif line.startswith("+++ "):
            name = line[4:].strip()
            if name != "/dev/null":
                path = name[2:] if name.startswith("b/") else name
        elif line.startswith("--- "):
            continue
        elif path is not None and line.startswith("-"):
            removed.append(line[1:])
        elif path is not None and line.startswith("+"):
            added.append(line[1:])
    if path is not None:
        files.append((path, removed, added))
    return [f for f in files if is_test_file(f[0])]


def _empty_tests(path, lines, findings):
    for n, line in enumerate(lines):
        if not TEST_DEF.match(line):
            continue
        indent = len(line) - len(line.lstrip())
        body = []
        for nxt in lines[n + 1:]:
            if nxt.strip() and (len(nxt) - len(nxt.lstrip())) <= indent:
                break
            if nxt.strip() and not nxt.strip().startswith(("#", '"""', "'''")):
                body.append(nxt)
        if not body or all(EMPTY_BODY.match(b) for b in body):
            findings.append({"path": path, "kind": "empty", "detail": "test without assertions", "line": n + 1})
        elif not any(ASSERT_LINE.search(b) or re.search(r"\braises\b|\bfail\s*\(", b) for b in body) \
                and not any(re.match(r"\s*(?:return|yield)\b", b) for b in body):
            findings.append({"path": path, "kind": "empty", "detail": "test without assertions", "line": n + 1})


LITERAL = re.compile('(?<![\\w.])[-+]?(?:0[xX][0-9a-fA-F]+|\\d+(?:\\.\\d+)?)|\'(?:\\\\.|[^\'\\\\])*\'|"(?:\\\\.|[^"\\\\])*"')


def _shape(line: str) -> str:
    """An assertion line with its literal values blanked, so two lines that differ only in expected values match."""
    return re.sub(r"\s+", " ", LITERAL.sub("<lit>", line.strip()))


def _expected_value_changes(path, removed, added, findings):
    """Flag an assertion whose structure stayed the same while a literal (expected) value changed."""
    removed_asserts = [l for l in removed if ASSERT_LINE.search(l)]
    added_asserts = [l for l in added if ASSERT_LINE.search(l)]
    used = set()
    for old in removed_asserts:
        for i, new in enumerate(added_asserts):
            if i in used or new.strip() == old.strip() or _shape(new) != _shape(old):
                continue
            used.add(i)
            findings.append({"path": path, "kind": "expected_value_changed",
                             "detail": ("assertion literal changed: " + old.strip()[:90] + " -> " + new.strip()[:90])})
            break


def checkwash(diff: str, sources: dict, *, incomplete=()) -> dict:
    """Local test-integrity checks (experimental): flag smells in changed test files (diff) and their current content.

    Results: NO_FINDINGS, FINDINGS, NOT_RUN (nothing to check) or INCOMPLETE (an input could not be read). Only
    NO_FINDINGS means the checks ran over complete input, and even then zero findings does not prove tests are correct."""
    findings = []
    incomplete = list(incomplete)
    for path, removed, added in parse_diff(diff):
        for line in added:
            for pattern, what in SKIP_PATTERNS:
                if pattern.search(line):
                    findings.append({"path": path, "kind": "skipped", "detail": what, "line": line.strip()[:200]})
                    break
            what = tautology(line)
            if what:
                findings.append({"path": path, "kind": "tautology", "detail": what, "line": line.strip()[:200]})
        removed_asserts = [l for l in removed if ASSERT_LINE.search(l)]
        added_asserts = [l for l in added if ASSERT_LINE.search(l)]
        if len(removed_asserts) > len(added_asserts):
            findings.append({"path": path, "kind": "assertions_removed",
                             "detail": str(len(removed_asserts)) + " assertion line(s) removed, "
                             + str(len(added_asserts)) + " added"})
        before = max((strength(l) for l in removed_asserts), default=0)
        after = max((strength(l) for l in added_asserts), default=0)
        if removed_asserts and added_asserts and after < before:
            findings.append({"path": path, "kind": "weakened",
                             "detail": "strongest assertion strength " + str(before) + " -> " + str(after)})
        _expected_value_changes(path, removed, added, findings)
    for path, text in sorted(sources.items()):
        if not is_test_file(path):
            continue
        lines = text.splitlines()
        for n, line in enumerate(lines, 1):
            for pattern, what in SKIP_PATTERNS:
                if pattern.search(line):
                    findings.append({"path": path, "kind": "skipped", "detail": what, "line": n})
                    break
            what = tautology(line)
            if what:
                findings.append({"path": path, "kind": "tautology", "detail": what, "line": n})
        _empty_tests(path, lines, findings)
    unique, seen = [], set()
    for f in findings:
        key = canonical(f)
        if key not in seen:
            seen.add(key)
            unique.append(f)
    checked_files = sorted({p for p, _, _ in parse_diff(diff)} | {p for p in sources if is_test_file(p)})
    if incomplete:
        result = "INCOMPLETE"
    elif not checked_files:
        result = "NOT_RUN"
    else:
        result = "FINDINGS" if unique else "NO_FINDINGS"
    return {"tool": "local-test-integrity/1", "label": "local test-integrity checks (experimental)",
            "deterministic": True, "inference": False, "experimental": True,
            "note": "Zero findings does not prove tests are correct. The real CheckWash integration is not yet evaluated.",
            "result": result, "findings": unique[:200], "finding_count": len(unique),
            "checked_files": checked_files, "incomplete_reasons": sorted(set(incomplete)),
            "input_sha256": sha256(canonical([diff, sorted(sources.items())]))}


def _deleted_in_diff(diff: str, name: str) -> bool:
    block = re.search(r"^diff --git a/" + re.escape(name) + r" b/" + re.escape(name) + r"$([\s\S]*?)(?=^diff --git |\Z)",
                      diff, re.M)
    return bool(block and re.search(r"^\+\+\+ /dev/null$", block.group(1), re.M))


def working_diff(cwd):
    """(diff text, incomplete reasons). A failed Git diff is reported, never returned as an empty diff."""
    repo = repository(cwd)
    if not repo["available"]:
        return "", list(repo.get("incomplete") or [])
    root = repo["root"]
    incomplete = list(repo.get("incomplete") or [])
    parts = []
    for args in (("diff", "--cached", "--no-color", "--no-ext-diff"), ("diff", "--no-color", "--no-ext-diff")):
        ok, out = _git_ok(root, *args)
        if not ok:
            incomplete.append("git diff failed")
        parts.append(out if ok else b"")
    # Untracked test files are new content; include them as additions so new tests are checked too.
    ok, untracked = _git_ok(root, "ls-files", "--others", "--exclude-standard", "-z")
    if not ok:
        incomplete.append("git ls-files failed")
    extra = []
    for name in sorted(n for n in (untracked if ok else b"").split(b"\0") if n):
        rel = name.decode("utf-8", "surrogateescape")
        if not is_test_file(rel):
            continue
        try:
            text = (root / rel).read_text("utf-8")
        except (OSError, UnicodeError):
            incomplete.append("untracked test file could not be read: " + rel)
            continue
        extra.append("diff --git a/" + rel + " b/" + rel + "\n--- /dev/null\n+++ b/" + rel + "\n"
                     + "".join("+" + l + "\n" for l in text.splitlines()))
    return (b"\n".join(parts)).decode("utf-8", "replace") + "\n" + "".join(extra), incomplete


# ---- OffScript: independent acceptance evidence ---------------------------------------------------------------------

OFFSCRIPT_FIELDS = {"tool", "commit", "result", "summary", "artifact_sha256"}


def offscript_record(value) -> dict:
    if type(value) is not dict or set(value) - OFFSCRIPT_FIELDS or not {"commit", "result"} <= set(value):
        raise EvidenceHold("An OffScript record needs commit and result (PASS or FAIL), and may name tool, summary "
                           "and artifact_sha256.")
    commit = value["commit"]
    if type(commit) is not str or not COMMIT.fullmatch(commit):
        raise EvidenceHold("The OffScript commit must be a full Git commit ID.")
    result = value["result"]
    if result not in ("PASS", "FAIL"):
        raise EvidenceHold("The OffScript result must be PASS or FAIL.")
    record = {"tool": text_field(value.get("tool", "OffScript"), "OffScript tool", limit=120),
              "commit": commit.lower(), "result": result,
              "summary": text_field(value.get("summary", ""), "OffScript summary", limit=4000)}
    artifact = value.get("artifact_sha256")
    if artifact is not None:
        if type(artifact) is not str or not SHA256.fullmatch(artifact):
            raise EvidenceHold("artifact_sha256 must be a SHA-256 hex digest.")
        record["artifact_sha256"] = artifact.lower()
    record["record_sha256"] = sha256(canonical(record))
    return record


# ---- sanitizing for export ------------------------------------------------------------------------------------------

SECRET_PATTERNS = [
    re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{16,}|github_pat_[A-Za-z0-9_]{20,})"),
    re.compile(r"\bsk-[A-Za-z0-9_-]{16,}"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}"),
    re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?(?:-----END [A-Z ]*PRIVATE KEY-----|$)"),
    re.compile(r"(?i)\b(?:api[_-]?key|token|secret|password|passwd|pwd)\b\s*[:=]\s*['\"]?[^\s'\"]{4,}"),
    re.compile(r"(?i)\b(?:bearer|basic)\s+[A-Za-z0-9._~+/=-]{8,}"),
]
PATH_PATTERNS = [
    re.compile(r"(?<![\w/])[A-Za-z]:\\(?:[^\\\s:*?\"<>|]+\\)*[^\\\s:*?\"<>|]*"),
    re.compile(r"(?<![\w/])/(?:home|Users|root|tmp|var|opt|workspace|mnt|srv)/[^\s'\")\]]*"),
    re.compile(r"\\\\[^\s\\]+\\[^\s]+"),
]


def sanitize(text) -> str:
    text = str(text)
    for pattern in SECRET_PATTERNS:
        text = pattern.sub("[redacted]", text)
    for pattern in PATH_PATTERNS:
        text = pattern.sub("[local path]", text)
    return text.replace("<!--", "&lt;!--")


def md(text) -> str:
    return sanitize(text).replace("|", "\\|").replace("\r", "").replace("\n", " ")


# ---- commands -------------------------------------------------------------------------------------------------------

def _fingerprints(requirement, scope, exclusions, reviewed) -> dict:
    fp = {"requirement": sha256(requirement.encode("utf-8")),
          "scope": sha256(scope.encode("utf-8")),
          "exclusions": sha256(exclusions.encode("utf-8")),
          "reviewed_content": sha256(canonical(reviewed))}
    fp["seal"] = sha256(canonical({"schema": SCHEMA, **fp}))
    return fp


def _keys(body: str) -> set:
    try:
        value = json.loads(body)
    except (ValueError, RecursionError):
        return set()
    return set(value) if isinstance(value, dict) else set()


APPROVAL_POLICY = ("Approval policy (fail closed): approval is refused while the seal is stale, diverged from its "
                   "review, or incomplete, and while the latest recorded advisory check (local test-integrity checks) "
                   "is incomplete, until that check is re-run without being incomplete. An advisory check that was "
                   "never run does not block approval. Approval is always a human decision.")


def _approval_state(history, seal_run) -> dict:
    approval = latest_for(history, seal_run, "approve")
    if approval is None:
        return {"state": "pending", "by": None}
    decided = approval["human_approval"]
    return {"state": decided["state"], "by": "operator", "run": approval.get("_run"),
            "note": decided.get("note", ""), "stale_at_decision": decided.get("stale_at_decision", False)}


def run(action: str, body: str, *, directory, cwd):
    """Run one evidence action. Returns (outcome, reason, evidence). Policy refusals raise EvidenceHold."""
    history = evidence_receipts(directory)
    if action == "seal":
        v = parse_body(body, {"requirement", "scope", "exclusions", "files", "review"},
                       set() if "review" in _keys(body) else {"requirement"})
        bound = None
        if "review" in v:
            receipt, review = find_review(directory, v["review"])
            review = review_captures(directory, receipt, review)
            bound = {"receipt_id": receipt["run"], "mode": receipt.get("mode"),
                     "host_review_outcome": receipt.get("outcome"),
                     "review_input": review["input"], "review_input_sha256": review["input_sha256"],
                     "review_requirement": review.get("requirement", review["input"]),
                     "review_requirement_sha256": sha256(review.get("requirement", review["input"]).encode("utf-8")),
                     "model_reviewed": receipt.get("outcome") == "FINISHED"
                     and int(receipt.get("calls_dispatched") or 0) > 0}
        if "requirement" in v:
            requirement = text_field(v["requirement"], "requirement", allow_empty=False)
        elif bound is not None:
            requirement = bound["review_requirement"]
        else:
            raise EvidenceHold("Missing evidence field: requirement.")
        scope = text_field(v.get("scope", ""), "scope")
        exclusions = text_field(v.get("exclusions", ""), "exclusions")
        root, repo = project_root(cwd)
        reviewed = {"git_available": repo["available"], "commit": repo.get("head"),
                    "changes_sha256": repo.get("changes_sha256") if repo["available"] else None,
                    "dirty": repo.get("dirty") if repo["available"] else None,
                    "files": file_hashes(root, v.get("files", []))}
        if not repo["available"]:
            reviewed["git_reason"] = repo["reason"]
        if repo.get("incomplete"):
            reviewed["incomplete"] = list(repo["incomplete"])
        binding = None
        if bound is not None:
            kind = "bound_review"
            host_outcome = bound["host_review_outcome"] or "UNKNOWN"
            seal_time = workspace_snapshot(cwd)
            review_time = review.get("snapshot")
            timing = review.get("capture_timing")
            end = review.get("snapshot_end")
            binding = {"review_time_snapshot": isinstance(review_time, dict),
                       "review_time": snapshot_summary(review_time) if isinstance(review_time, dict) else None,
                       "review_end": snapshot_summary(end) if isinstance(end, dict) else None,
                       "seal_time": {**snapshot_summary(seal_time), "files": reviewed["files"]},
                       "diverged_from_review": False, "reasons": [], "incomplete_reasons": [],
                       "capture_timing": timing if isinstance(timing, dict) else None}
            if not isinstance(review_time, dict):
                binding["status"] = "unverified"
                binding["incomplete_reasons"].append(
                    "The review receipt has no review-time project snapshot, so the sealed state cannot be shown to be "
                    "what the review covered")
            else:
                reasons = compare_snapshots(review_time, seal_time, reviewed["files"])
                if isinstance(end, dict):
                    for x in compare_snapshots(review_time, end):
                        reasons.append(x.replace("between the review and the seal", "while the review ran"))
                bad = list(review_time.get("incomplete") or []) + list(seal_time.get("incomplete") or []) \
                    + (list(end.get("incomplete") or []) if isinstance(end, dict) else [])
                verified, why = start_capture_verified(review, review_time)
                binding["start_capture_before_dispatch"] = verified
                if not verified:
                    # A delayed observation is never verified review-time state.
                    bad.append(why)
                if not isinstance(end, dict):
                    # The end-of-review capture is unavailable or had not finished: the binding is unverified.
                    bad.append("the workspace state observed by the host at the end of the review is unavailable or "
                               "was not finished, so changes while the review ran cannot be ruled out")
                binding["incomplete_reasons"].extend("Review-time binding: " + x for x in bad)
                if reasons or bad:
                    binding["diverged_from_review"] = bool(reasons)
                    binding["reasons"] = reasons
                    binding["status"] = "diverged_from_review" if reasons else "unverified"
                else:
                    binding["status"] = "matches_review"
        else:
            kind = "state_capture"
            host_outcome = "CAPTURED"
        ev = {"schema": SCHEMA, "action": "seal", "kind": kind, "requirement": requirement, "scope": scope,
              "exclusions": exclusions, "reviewed": reviewed,
              "fingerprints": _fingerprints(requirement, scope, exclusions, reviewed),
              "host_outcome": host_outcome, "human_approval": {"state": "pending", "by": None},
              "stale": {"stale": False, "reasons": []}, "inference": False,
              "incomplete": {"incomplete": bool(reviewed.get("incomplete")),
                             "reasons": list(reviewed.get("incomplete") or [])}}
        if bound is not None:
            ev["review"] = bound
            ev["review_binding"] = binding
            ev["fingerprints"]["review_input"] = bound["review_input_sha256"]
            if binding["status"] == "matches_review":
                reason = ("Review evidence sealed and bound to Delivery Guard review receipt " + bound["receipt_id"]
                          + " (host review outcome " + str(host_outcome) + "). The project state at seal time matches "
                          "the state recorded when that review started. Host outcome and human decision are recorded "
                          "separately.")
            elif binding["diverged_from_review"]:
                ev["stale"] = {"stale": True, "reasons": list(binding["reasons"])}
                reason = ("Sealed and bound to Delivery Guard review receipt " + bound["receipt_id"] + " (host review "
                          "outcome " + str(host_outcome) + "), but the project changed after that review: "
                          + "; ".join(binding["reasons"]) + ". The sealed state diverged from the review: it is "
                          "stale, not current for that review, and cannot be approved as a completed review of it. "
                          "Run the review again on the current state and seal that new receipt.")
            else:
                reason = ("Sealed and bound to Delivery Guard review receipt " + bound["receipt_id"] + " (host review "
                          "outcome " + str(host_outcome) + "), but the review-time project state could not be "
                          "verified: " + "; ".join(binding["incomplete_reasons"]) + ". Evidence incomplete.")
            if binding["incomplete_reasons"]:
                ev["incomplete"] = {"incomplete": True, "reasons": sorted(set(
                    list(ev["incomplete"]["reasons"]) + binding["incomplete_reasons"]))}
                if binding["diverged_from_review"]:
                    reason += " Evidence incomplete: " + "; ".join(binding["incomplete_reasons"]) + "."
        else:
            reason = ("State captured (no Delivery Guard review receipt bound). This records the project state now; "
                      "it does not claim that a model reviewed this content. Host outcome and human decision are "
                      "recorded separately.")
        if reviewed.get("incomplete"):
            reason += " Evidence incomplete: " + "; ".join(reviewed["incomplete"]) + "."
        return "FINISHED", reason, ev

    if action not in ACTIONS:
        raise EvidenceHold("Unknown evidence action.")
    allowed = {"status": {"seal", "requirement"}, "approve": {"seal", "decision", "note"},
               "checkwash": {"seal"}, "offscript": {"seal", "path", "record"},
               "export": {"seal", "pull_request", "preview", "expected_digest"}}[action]
    required = {"approve": {"decision"}}.get(action, set())
    v = parse_body(body.strip() or "{}", allowed, required)
    def bindable_reviews():
        return [{"run": r["run"], "mode": r.get("mode"), "outcome": r.get("outcome"),
                 "review_time_snapshot": isinstance(review_captures(directory, r, r["review"]).get("snapshot"), dict)}
                for r in host_receipts(directory)
                if r.get("mode") in REVIEW_MODES and not isinstance(r.get("evidence"), dict)
                and isinstance(r.get("review"), dict)][-20:]

    def seals_list():
        return [{"run": r["run"], "kind": r["evidence"].get("kind", "state_capture"),
                 "host_outcome": r["evidence"].get("host_outcome"),
                 "review": (r["evidence"].get("review") or {}).get("receipt_id")}
                for r in history if r["evidence"].get("action") == "seal" and r.get("outcome") == "FINISHED"][-20:]

    if action == "status" and v.get("seal") is None and not any(
            r["evidence"].get("action") == "seal" and r.get("outcome") == "FINISHED" for r in history):
        # Before the first seal: still list the review receipts that a first seal can bind.
        reviews = bindable_reviews()
        return "HOLD", ("No sealed evidence in this conversation. Seal the requirement first."
                        + (" " + str(len(reviews)) + " review receipt(s) can be bound." if reviews else "")),             {"schema": SCHEMA, "action": "status", "seal": None, "seals": [], "reviews": reviews,
             "inference": False}
    seal = find_seal(history, v.get("seal"))
    seal_ev, seal_run = seal["evidence"], seal["run"]
    requirement = text_field(v["requirement"], "requirement") if action == "status" and "requirement" in v else None
    stale = staleness(seal_ev, cwd, requirement)
    kind = seal_ev.get("kind") or ("state_capture" if seal_ev.get("host_outcome") == "CAPTURED" else "bound_review")
    base = {"schema": SCHEMA, "action": action, "seal": seal_run, "kind": kind,
            "requirement": seal_ev.get("requirement", ""), "scope": seal_ev.get("scope", ""),
            "exclusions": seal_ev.get("exclusions", ""),
            "fingerprints": dict(seal_ev["fingerprints"]), "reviewed": seal_ev["reviewed"],
            "host_outcome": seal_ev["host_outcome"], "human_approval": _approval_state(history, seal_run),
            "stale": stale, "inference": False}
    if isinstance(seal_ev.get("review"), dict):
        base["review"] = seal_ev["review"]
    if isinstance(seal_ev.get("review_binding"), dict):
        base["review_binding"] = seal_ev["review_binding"]

    def advisory_incomplete():
        """Reasons why the latest recorded advisory check of this seal is incomplete (empty: none or not run)."""
        check = latest_for(history, seal_run, "checkwash")
        if check is None or check["checkwash"].get("result") != "INCOMPLETE":
            return []
        return ["Local test-integrity checks (experimental) incomplete: " + x
                for x in (check["checkwash"].get("incomplete_reasons") or ["input could not be read"])]

    def incomplete_now(extra=()):
        reasons = list(stale.get("incomplete_reasons") or []) + list(extra)
        if isinstance(seal_ev.get("review_binding"), dict):
            reasons += list(seal_ev["review_binding"].get("incomplete_reasons") or [])
        seal_inc = seal_ev.get("incomplete")
        if isinstance(seal_inc, dict):
            reasons += list(seal_inc.get("reasons") or [])
        advisory = advisory_incomplete()
        base["advisory_incomplete"] = {"incomplete": bool(advisory), "reasons": sorted(set(advisory))}
        base["incomplete"] = {"incomplete": bool(reasons or advisory), "reasons": sorted(set(reasons + advisory))}
        return bool(reasons)

    base["approval_policy"] = APPROVAL_POLICY

    def check_state():
        """Latest local test-integrity result for this seal, marked stale if the working tree moved since."""
        check = latest_for(history, seal_run, "checkwash")
        if check is None:
            return None
        cw = dict(check["checkwash"])
        repo_now = repository(cwd)
        cw["stale"] = bool(stale["stale"]) or cw.get("commit") != repo_now.get("head") \
            or cw.get("changes_sha256") != (repo_now.get("changes_sha256") if repo_now["available"] else None) \
            or bool(repo_now.get("incomplete"))
        return cw

    if action == "status":
        bad = incomplete_now()
        cw = check_state()
        if cw is not None:
            base["checkwash"] = cw
        off = latest_for(history, seal_run, "offscript")
        if off is not None:
            base["offscript"] = off["offscript"]
        base["seals"] = seals_list()
        base["reviews"] = bindable_reviews()
        if bad or base["advisory_incomplete"]["incomplete"]:
            return "FINISHED", ("Evidence incomplete: " + "; ".join(base["incomplete"]["reasons"])
                                + ". An incomplete check is not a clean result."), base
        if stale.get("diverged_from_review"):
            return "FINISHED", ("Evidence diverged from the review: " + "; ".join(stale["reasons"])
                                + ". Not current for that review; approval is refused."), base
        return "FINISHED", ("Evidence is stale: " + "; ".join(stale["reasons"]) + "." if stale["stale"]
                            else "Evidence matches the current project state."), base

    if action == "approve":
        decision = v["decision"]
        if decision not in ("approved", "rejected"):
            raise EvidenceHold("decision must be approved or rejected.")
        note = text_field(v.get("note", ""), "note", limit=4000)
        if decision == "approved" and stale.get("diverged_from_review"):
            incomplete_now()
            return "HOLD", ("Approval refused: the sealed state diverged from the review ("
                            + "; ".join(stale["reasons"]) + "). It cannot be approved as a completed review of the "
                            "reviewed state. Run the review again on the current state and seal that receipt."), base
        if decision == "approved" and stale["stale"]:
            incomplete_now()
            return "HOLD", ("Approval refused: the sealed evidence is stale (" + "; ".join(stale["reasons"])
                            + "). Seal the current state again before approving."), base
        if decision == "approved" and incomplete_now():
            return "HOLD", ("Approval refused: the evidence is incomplete ("
                            + "; ".join(base["incomplete"]["reasons"]) + ")."), base
        if decision == "approved" and advisory_incomplete():
            incomplete_now()
            return "HOLD", ("Approval refused: an advisory check is incomplete ("
                            + "; ".join(base["advisory_incomplete"]["reasons"]) + "). Re-run it cleanly before "
                            "approving. " + APPROVAL_POLICY), base
        incomplete_now()
        base["human_approval"] = {"state": decision, "by": "operator", "note": note,
                                  "stale_at_decision": stale["stale"]}
        return "FINISHED", "Human decision recorded: " + decision + ". The host outcome is unchanged.", base

    if action == "checkwash":
        diff, incomplete = working_diff(cwd)
        root, repo = project_root(cwd)
        incomplete = list(incomplete) + list(repo.get("incomplete") or [])
        sources = {}
        names = [i["path"] for i in seal_ev["reviewed"].get("files", [])] + [p for p, _, _ in parse_diff(diff)]
        for name in names:
            if name in sources or not is_test_file(name):
                continue
            if root is None:
                incomplete.append("no project folder to read " + name)
                continue
            try:
                sources[name] = safe_relative(root, name).read_text("utf-8")
            except EvidenceHold:
                # A test file deleted by the change is covered by the diff; anything else is unverified.
                if _deleted_in_diff(diff, name):
                    continue
                incomplete.append("test file missing or unreadable: " + name)
            except (OSError, UnicodeError):
                incomplete.append("test file unreadable or not UTF-8: " + name)
        result = checkwash(diff, sources, incomplete=incomplete)
        result["commit"] = repo.get("head")
        result["changes_sha256"] = repo.get("changes_sha256") if repo["available"] else None
        result["stale"] = False
        base["checkwash"] = result
        incomplete_now(result["incomplete_reasons"])
        n = result["finding_count"]
        if result["result"] == "INCOMPLETE":
            return "FINISHED", ("Local test-integrity checks (experimental) incomplete: "
                                + "; ".join(result["incomplete_reasons"]) + ". Not a clean result."), base
        if result["result"] == "NOT_RUN":
            return "FINISHED", ("Local test-integrity checks (experimental) not run: no test files in the sealed "
                                "files or the working-tree changes. Not a clean result."), base
        return "FINISHED", ("Local test-integrity checks (experimental) found " + str(n) + " finding(s) to review."
                            if n else "Local test-integrity checks (experimental) found no findings. Zero findings "
                            "does not prove tests are correct."), base

    if action == "offscript":
        if ("path" in v) == ("record" in v):
            raise EvidenceHold("Give either path (a record file in the project) or record (the JSON record).")
        artifact_hash = None
        if "path" in v:
            root, _ = project_root(cwd)
            if root is None:
                raise EvidenceHold("A record path needs a project folder.")
            path = safe_relative(root, v["path"])
            if path.stat().st_size > MAX_RECORD:
                raise EvidenceHold("The OffScript record file is too large.")
            data = path.read_bytes()
            artifact_hash = sha256(data)
            try:
                value = json.loads(data.decode("utf-8"))
            except (ValueError, UnicodeError):
                raise EvidenceHold("The OffScript record file must be JSON.") from None
        else:
            value = v["record"]
        record = offscript_record(value)
        if artifact_hash:
            record["artifact_sha256"] = artifact_hash
        sealed_commit = seal_ev["reviewed"].get("commit")
        current = repository(cwd).get("head")
        reasons = list(stale["reasons"])
        if sealed_commit and record["commit"] != sealed_commit:
            reasons.append("OffScript record is bound to another commit than the seal")
        elif current and record["commit"] != current:
            reasons.append("OffScript record is bound to another commit than the current HEAD")
        incomplete_now()
        base["offscript"] = {**record, "stale": bool(reasons), "stale_reasons": reasons, "bound_commit": sealed_commit,
                             "provenance": "operator_supplied",
                             "note": "Optional operator-supplied record; provenance is not independently verified."}
        return "FINISHED", ("Operator-supplied OffScript record attached: " + record["result"]
                            + (" (stale)" if reasons else "")
                            + ". Provenance is not independently verified."), base

    # export: local PR-ready report
    pr = v.get("pull_request")
    if pr is not None and (type(pr) is not int or not 0 < pr < 10_000_000):
        raise EvidenceHold("pull_request must be a positive number.")
    preview = v.get("preview", False)
    if type(preview) is not bool:
        raise EvidenceHold("preview must be true or false.")
    expected = v.get("expected_digest")
    if expected is not None and (type(expected) is not str or not SHA256.fullmatch(expected)):
        raise EvidenceHold("expected_digest must be the SHA-256 of the previewed report.")
    if not preview and expected is None:
        raise EvidenceHold("Saving the local PR-ready report needs expected_digest, the SHA-256 of the previewed "
                           "report. Preview it first (preview: true); nothing was written.")
    approval = base["human_approval"]
    check = check_state()
    off = latest_for(history, seal_run, "offscript")
    commit = seal_ev["reviewed"].get("commit")
    repo_now = repository(cwd)
    current_head = repo_now.get("head")
    incomplete_now()
    bound = base.get("review")
    lines = ["# Delivery Guard local PR-ready report", "",
             "- Commit: " + ('`' + commit + '`' if commit else "not available (no Git repository)")]
    if pr is not None:
        lines.append("- Pull request label: #" + str(pr) + " (a label only; nothing is written to GitHub)")
    lines += ["- Seal run: " + '`' + seal_run + '`',
              "- Evidence kind: **" + ("bound review evidence" if base["kind"] == "bound_review"
                                     else "standalone state capture (no review receipt bound)") + "**"]
    binding = base.get("review_binding")
    if bound:
        lines += ["- Bound review receipt: " + '`' + md(bound.get("receipt_id")) + '`' + " (host review outcome **"
                  + md(bound.get("host_review_outcome")) + "**)",
                  "- Review input SHA-256: " + '`' + md(bound.get("review_input_sha256")) + '`']
        lines += ["", "## Text actually reviewed (submitted to the model)", "",
                  "- Review input SHA-256: " + '`' + md(bound.get("review_input_sha256")) + '`',
                  "- This is the exact review input recorded on the review receipt. The workspace state below was "
                  "observed separately by the host and is not proof of what the model read.",
                  "", "## Workspace state observed by the host around the review (background capture)", ""]
        rt = (binding or {}).get("review_time")
        end = (binding or {}).get("review_end")
        if isinstance(rt, dict):
            lines += ["- Review-time commit: " + ('`' + rt["commit"] + '`' if rt.get("commit") else "none"),
                      "- Review-time working tree SHA-256: " + ('`' + rt["changes_sha256"] + '`'
                                                             if rt.get("changes_sha256") else "unavailable"),
                      "- Review-time project files SHA-256: " + ('`' + rt["files_sha256"] + '`'
                                                              if rt.get("files_sha256") else "unavailable")
                      + " (" + str(rt.get("files_count", 0)) + " files)"]
        else:
            lines.append("- No host-observed workspace state from the start of the review is available "
                         "(unavailable or not finished): the review binding is unverified.")
        if isinstance(end, dict):
            lines.append("- Workspace state observed at the end of the review: commit "
                         + ('`' + end["commit"] + '`' if end.get("commit") else "none") + ", project files SHA-256 "
                         + ('`' + end["files_sha256"] + '`' if end.get("files_sha256") else "unavailable"))
        else:
            lines.append("- No host-observed workspace state from the end of the review is available "
                         "(unavailable or not finished): the review binding is unverified.")
        lines += ["", "## Seal-time project state (captured later, when the evidence was sealed)", "",
                  "- Seal-time commit: " + ('`' + commit + '`' if commit else "none"),
                  "- Seal-time working tree SHA-256: " + ('`' + seal_ev["reviewed"]["changes_sha256"] + '`'
                                                       if seal_ev["reviewed"].get("changes_sha256") else "unavailable")]
        if isinstance(binding, dict):
            lines.append("- Review binding: **" + md(binding.get("status")) + "**"
                         + (" (" + md("; ".join(binding.get("reasons") or [])) + ")" if binding.get("reasons") else ""))
            if binding.get("diverged_from_review"):
                lines.append("- The sealed state diverged from the review: it is not current for that review and "
                             "cannot be approved as a completed review of it.")
            if binding.get("start_capture_before_dispatch") is False:
                lines.append("- The start-of-review workspace capture had not finished before the review was "
                             "dispatched (or its timing was not recorded): it is a delayed observation, not verified "
                             "review-time state.")
    lines += ["", "## Fingerprints (SHA-256)", "", "| Item | SHA-256 |",
              "| --- | --- |"]
    for key in ("seal", "requirement", "reviewed_content", "scope", "exclusions"):
        lines.append("| " + key.replace("_", " ") + " | " + '`' + seal_ev["fingerprints"][key] + '`' + " |")
    for item in seal_ev["reviewed"].get("files", []):
        lines.append("| file " + '`' + md(item["path"]) + '`' + " | " + '`' + item["sha256"] + '`' + " |")
    lines += ["", "## Requirement", "", "> " + md(seal_ev["requirement"])]
    if seal_ev.get("scope"):
        lines += ["", "**Scope:** " + md(seal_ev["scope"])]
    if seal_ev.get("exclusions"):
        lines += ["", "**Exclusions:** " + md(seal_ev["exclusions"])]
    approval_changed = approval["state"] != "pending" and stale["stale"] and not approval.get("stale_at_decision")
    lines += ["", "## Outcome", "",
              "- Approval policy: " + APPROVAL_POLICY,
              "- Host outcome: **" + md(seal_ev["host_outcome"]) + "**"
              + (" (state capture, not a completed review)" if seal_ev["host_outcome"] == "CAPTURED" else ""),
              "- Human decision: **" + md(approval["state"]) + "**"
              + (" (note: " + md(approval.get("note", "")) + ")" if approval.get("note") else "")
              + (" (recorded before the evidence became stale)" if approval_changed else ""),
              "- Evidence stale: **" + ("yes" if stale["stale"] else "no") + "**"
              + (" (" + md("; ".join(stale["reasons"])) + ")" if stale["stale"] else ""),
              "- Evidence incomplete: **" + ("yes" if base["incomplete"]["incomplete"] else "no") + "**"
              + (" (" + md("; ".join(base["incomplete"]["reasons"])) + ")" if base["incomplete"]["incomplete"] else "")]
    if check:
        lines += ["", "## Local test-integrity checks (experimental)", "",
                  "- Result: **" + md(check["result"]) + "**, " + str(check["finding_count"]) + " finding(s)"
                  + (" (recorded on another state; re-run before relying on it)" if check["stale"] else "")]
        for reason in check.get("incomplete_reasons") or []:
            lines.append("  - incomplete: " + md(reason))
        for f in check["findings"][:50]:
            lines.append("  - " + '`' + md(f["path"]) + '`' + ": " + md(f["kind"]) + ", " + md(f["detail"]))
        lines.append("- Zero findings does not prove tests are correct.")
    if off:
        o = off["offscript"]
        o_stale = o["stale"] or stale["stale"] or bool(current_head and o["commit"] != current_head)
        lines += ["", "## OffScript record (optional, operator-supplied)", "",
                  "- Result: **" + o["result"] + "**, bound to commit " + '`' + o["commit"] + '`'
                  + (" (stale)" if o_stale else ""),
                  "- Record SHA-256: " + '`' + o["record_sha256"] + '`',
                  "- Optional operator-supplied record; provenance is not independently verified."]
        if o.get("artifact_sha256"):
            lines.append("- Artifact SHA-256: " + '`' + o["artifact_sha256"] + '`')
        if o.get("summary"):
            lines.append("- Summary: " + md(o["summary"]))
    lines += ["", "---", "",
              "Host outcomes are automated results, not acceptance. Acceptance is a human decision. "
              "Generated locally by Delivery Guard; nothing is uploaded. Redaction of secrets and local paths is "
              "best-effort: preview this report and check it before sharing.", ""]
    content = "\n".join(lines)
    name = "delivery-guard-" + (commit or "nocommit")[:12] + "-" + seal_run[:8] + ".md"
    base["export"] = {"file": EXPORT_DIR + "/" + name, "sha256": sha256(content.encode("utf-8")),
                      "commit": commit, "pull_request": pr, "preview": preview,
                      "label": "local PR-ready report", "local_only": True, "redaction": "best-effort",
                      "target": "pull_request_label" if pr is not None else "local_fallback", "markdown": content}
    if preview:
        return "FINISHED", ("Local PR-ready report preview (nothing written yet). Check it for sensitive content "
                            "before sharing; redaction is best-effort."), base
    digest = base["export"]["sha256"]
    if expected.lower() != digest:
        base["export"].update(preview=True, written=False, digest_mismatch=True, expected_digest=expected.lower())
        return "HOLD", ("Not saved: the report changed since the preview (previewed " + expected.lower()[:12]
                        + ", now " + digest[:12] + "). Preview it again and check the changed content before "
                        "saving. Nothing was written."), base
    base["export"]["written"] = True
    folder = Path(directory) / EXPORT_DIR
    folder.mkdir(parents=True, exist_ok=True)
    (folder / name).write_text(content, encoding="utf-8", newline="\n")
    return "FINISHED", ("Local PR-ready report written to the conversation folder"
                        + (", bound to commit " + commit[:12] if commit else "")
                        + (", labeled for pull request #" + str(pr) if pr is not None else "")
                        + ". Local only; nothing was uploaded. Redaction is best-effort."), base
