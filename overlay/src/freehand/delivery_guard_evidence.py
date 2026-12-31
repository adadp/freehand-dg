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
  /adadp-delivery-guard DG/1 evidence=acknowledge {"seal": "<run>", "check": "<check run>", "finding": "<finding ID>", "note": ...}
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
import stat
import threading
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

SCHEMA = "delivery-guard.evidence/1"
ACTIONS = ("seal", "status", "approve", "checkwash", "checkwashrun", "acknowledge", "offscript", "export")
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
# Cold Windows file opens dominate larger captures. Limit the local reader
# fanout; this is host evidence I/O, not a model call, tool or child agent.
PARALLEL_MIN_FILES = 256
CAPTURE_READERS = 4


def project_identity(cwd):
    """Opaque identity of the operator-selected project, never an exported absolute path."""
    if cwd is None:
        return None
    return sha256(os.fsencode(os.path.normcase(os.path.realpath(cwd))))


def non_git_inventory(root, incomplete):
    names = []

    def onerror(_):
        incomplete.append("project directory could not be read")

    for base, dirs, files in os.walk(root, onerror=onerror):
        dirs[:] = sorted(d for d in dirs if d not in (".git", "node_modules", "__pycache__", ".venv"))
        # Do not follow Windows junctions or other reparse-point directories.
        for dirname in dirs[:]:
            try:
                info = (Path(base) / dirname).lstat()
                if (stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0)
                        & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)):
                    dirs.remove(dirname)
                    incomplete.append("project directory link cannot be safely fingerprinted")
            except OSError:
                dirs.remove(dirname)
                incomplete.append("project directory could not be read")
        for name in sorted(files):
            names.append(os.path.relpath(os.path.join(base, name), root).encode("utf-8", "surrogateescape"))
            if len(names) > MAX_SNAPSHOT_FILES:
                break
        if len(names) > MAX_SNAPSHOT_FILES:
            break
    return sorted(names)


def workspace_snapshot(cwd) -> dict:
    """Observe project state: Git HEAD, the working-tree change digest and a digest of every project file.

    Recorded on a review receipt when the review starts (review time) and again when it ends, and compared with the
    seal-time state later. A read that fails is listed in "incomplete"; such a snapshot never compares as equal."""
    started = time.monotonic_ns()
    root, repo = project_root(cwd)
    snap = {"project_sha256": project_identity(cwd), "root_sha256": project_identity(root),
            "observation_clock": PROCESS_CLOCK, "observation_start_ns": started,
            "git_available": bool(repo["available"]), "commit": repo.get("head"),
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
        names = non_git_inventory(root, incomplete)
    else:
        names = []
        incomplete.append("no project folder available for workspace capture")
    if len(names) > MAX_SNAPSHOT_FILES:
        incomplete.append("too many project files to fingerprint at review time")
        names = names[:MAX_SNAPSHOT_FILES]
    total = 0
    observed_stats = {}
    reservation_lock = threading.Lock()
    resolved_root = root.resolve(strict=True) if root is not None and root.is_dir() else None

    def signature(st):
        return (st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns)

    def observe(raw):
        nonlocal total
        rel = raw.decode("utf-8", "surrogateescape")
        path = root / rel
        try:
            if path.is_symlink():
                return rel, "symlink:" + sha256(os.fsencode(os.readlink(path))), None, None
            if not path.exists():
                # A false exists() can also mean access was denied. Do not equate it with deletion.
                try:
                    path.lstat()
                except FileNotFoundError:
                    return rel, "missing", None, None
                raise OSError("project path unavailable")
            if not path.is_file():
                return rel, "not-a-regular-file", None, None
            if resolved_root is None or not path.resolve(strict=True).is_relative_to(resolved_root):
                raise OSError("project path escapes root")
            before = path.stat()
            # Use one reservation across every reader, before opening any regular file.
            with reservation_lock:
                total += before.st_size
                if total > MAX_SNAPSHOT_BYTES:
                    return rel, "unreadable", None, "project files too large to fingerprint at review time"
            with path.open("rb") as stream:
                opened = os.fstat(stream.fileno())
                # Windows handle stat and pathname stat expose different ctime precision.
                # Compare the stable handle fields and preserve the original full path signature checks.
                if signature(before)[:4] != signature(opened)[:4]:
                    raise OSError("file identity changed before read")
                content = stream.read(before.st_size + 1)
                closed = os.fstat(stream.fileno())
            after = path.stat()
            if (len(content) != before.st_size or signature(before) != signature(after)
                    or signature(closed)[:4] != signature(after)[:4]):
                raise OSError("file changed while being fingerprinted")
            return rel, sha256(content), signature(after), None
        except OSError:
            return rel, "unreadable", None, "project file could not be read at review time: " + rel[:120]

    # Bounded local I/O only. Reader results are folded in the original sorted order.
    # Daemon readers preserve the existing shutdown behavior of asynchronous capture.
    parallel = os.name == "nt" and len(names) >= PARALLEL_MIN_FILES
    if parallel:
        results = [None] * len(names)
        next_index = 0
        index_lock = threading.Lock()

        def reader():
            nonlocal next_index
            while True:
                with index_lock:
                    if next_index >= len(names):
                        return
                    index = next_index
                    next_index += 1
                try:
                    results[index] = observe(names[index])
                except Exception:
                    # A failed reader is evidence failure, never an implicit omission.
                    results[index] = (names[index].decode("utf-8", "surrogateescape"), "unreadable", None,
                                      "project file could not be fingerprinted by the local reader")

        readers = []
        try:
            for _ in range(CAPTURE_READERS - 1):
                worker = threading.Thread(target=reader, name="freehand-dg-file-reader", daemon=True)
                worker.start()
                readers.append(worker)
        except RuntimeError:
            incomplete.append("workspace reader could not start")
        reader()  # the scan's own thread is the fourth reader
        for worker in readers:
            worker.join()
    else:
        results = []
        for raw in names:
            result = observe(raw)
            results.append(result)
            if total > MAX_SNAPSHOT_BYTES:
                break

    for result in results:
        if result is None:
            incomplete.append("workspace reader returned no file observation")
            continue
        rel, digest, observed, error = result
        if error:
            incomplete.append(error)
        if observed is not None:
            observed_stats[rel] = observed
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
    elif root is not None and root.is_dir():
        if non_git_inventory(root, incomplete) != names:
            incomplete.append("project file inventory changed or could not be read during workspace capture")
        final_repo = repository(cwd)
        if final_repo.get("available") or final_repo.get("incomplete"):
            incomplete.append("project Git state changed or could not be read during workspace capture")
    # Check sampled file identity again after the full scan, including non-Git workspaces.
    for rel, expected in observed_stats.items():
        try:
            st = (root / rel).stat()
            actual = (st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns)
            if actual != expected:
                incomplete.append("project file changed during workspace capture: " + rel[:120])
        except OSError:
            incomplete.append("project file could not be rechecked: " + rel[:120])
    snap["observation_end_ns"] = time.monotonic_ns()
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


def valid_digest(value):
    return isinstance(value, str) and SHA256.fullmatch(value) is not None


def complete_snapshot(snap):
    """Validate the internal aggregate, not just the existence of a sidecar."""
    if not isinstance(snap, dict) or snap.get("incomplete") or not valid_digest(snap.get("files_sha256")):
        return False
    files = snap.get("files")
    if not isinstance(files, dict) or snap.get("files_count") != len(files) or not valid_digest(
            snap.get("root_sha256")):
        return False
    if snap.get("git_available") and not valid_digest(snap.get("changes_sha256")):
        return False
    if not all(isinstance(k, str) and isinstance(v, str) and v != "unreadable" for k, v in files.items()):
        return False
    entries = sorted(files.items(), key=lambda item: item[0].encode("utf-8", "surrogateescape"))
    return sha256(canonical(entries)) == snap["files_sha256"]


def save_capture(directory, run, phase, snap, *, cwd) -> dict:
    """Publish once, verify readback, and report publication after the atomic rename."""
    timing = {"clock": PROCESS_CLOCK, "session": Path(directory).name, "run": run, "phase": phase,
              "project_sha256": project_identity(cwd), "completed_monotonic_ns": time.monotonic_ns(),
              "snapshot_sha256": sha256(canonical(snap))}
    snap = {**snap, "capture_timing": timing}
    path = capture_path(directory, run, phase)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + "." + uuid.uuid4().hex + ".tmp")
    tmp.write_text(json.dumps(snap, ensure_ascii=False), "utf-8")
    # The run and phase are unique; never rewrite a published capture.
    if path.exists():
        tmp.unlink()
        raise EvidenceHold("Workspace capture was already published.")
    os.replace(tmp, path)
    result = load_capture(directory, run, phase)
    if result != snap:
        raise EvidenceHold("Workspace capture could not be verified after publication.")
    return {**timing, "published_monotonic_ns": time.monotonic_ns()}


def load_capture(directory, run, phase):
    try:
        data = json.loads(capture_path(directory, run, phase).read_text("utf-8"))
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def capture_valid(snap, timing, *, phase, session, run):
    if not isinstance(snap, dict) or not complete_snapshot(snap):
        return False
    cap = snap.get("capture_timing")
    if not isinstance(cap, dict) or not isinstance(timing, dict):
        return False
    began, ended = snap.get("observation_start_ns"), snap.get("observation_end_ns")
    completed = cap.get("completed_monotonic_ns")
    return (cap.get("clock") == timing.get("clock") == snap.get("observation_clock")
            and isinstance(cap.get("clock"), str)
            and cap.get("session") == session and cap.get("run") == run and cap.get("phase") == phase
            and valid_digest(timing.get("project_sha256"))
            and cap.get("project_sha256") == timing["project_sha256"] == snap.get("project_sha256")
            and all(type(v) is int for v in (began, ended, completed)) and began <= ended <= completed
            and cap.get("snapshot_sha256") == sha256(canonical({k: v for k, v in snap.items()
                                                               if k != "capture_timing"})))


def start_capture_verified(review: dict, start) -> tuple:
    timing = review.get("capture_timing")
    if not isinstance(timing, dict) or timing.get("start_capture_complete_before_dispatch") is not True:
        return False, ("the start-of-review workspace capture had not finished before the review was dispatched, so "
                       "it is a later observation, not verified review-time state")
    cap = start.get("capture_timing") if isinstance(start, dict) else None
    if not isinstance(cap, dict) or not capture_valid(start, timing, phase="start",
                                                      session=cap.get("session"), run=cap.get("run")):
        return False, "the opening workspace observation is incomplete or its identity could not be verified"
    completed = cap.get("completed_monotonic_ns")
    published = timing.get("start_capture_publication_monotonic_ns")
    dispatched = timing.get("dispatched_monotonic_ns")
    if (not all(type(v) is int for v in (completed, published, dispatched))
            or not completed <= published <= dispatched
            or timing.get("start_capture_completed_monotonic_ns") != completed
            or timing.get("start_capture_sha256") != cap.get("snapshot_sha256")):
        return False, "the start-of-review workspace capture was not verified before the review was dispatched"
    return True, ""


def completion_verified(receipt, review):
    """Read durable host facts, independent of a seal's derived model_reviewed flag."""
    timing = review.get("capture_timing")
    if receipt.get("mode") != "review" or receipt.get("outcome") != "FINISHED" or not isinstance(timing, dict):
        return False
    dispatched, finished = timing.get("dispatched_monotonic_ns"), timing.get("completed_monotonic_ns")
    deadline = timing.get("deadline_monotonic_ns")
    received, wall_ms = timing.get("received_monotonic_ns"), receipt.get("limit_ms")
    calls, reserved, limit = (receipt.get(x) for x in ("calls_dispatched", "calls_reserved", "calls_limit"))
    return (all(type(v) is int for v in (received, dispatched, finished, deadline, wall_ms, calls, reserved, limit))
            and 0 < calls <= reserved <= limit and received <= dispatched <= finished < deadline
            and deadline == received + wall_ms * 1_000_000
            and receipt.get("elapsed_ms") == (finished - received) // 1_000_000
            and receipt.get("tools_started") == receipt.get("agents_started") == 0
            and receipt.get("persistence") != "failed"
            and valid_digest(review.get("input_sha256"))
            and timing.get("outbound_user_sha256") == review["input_sha256"])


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
    """Separate substantiated differences from unavailable evidence."""
    reasons = []
    if (valid_digest(review_time.get("root_sha256")) and valid_digest(seal_time.get("root_sha256"))
            and review_time["root_sha256"] != seal_time["root_sha256"]):
        reasons.append("Project root changed between the review and the seal")
    if (not review_time.get("incomplete") and not seal_time.get("incomplete")
            and bool(review_time.get("git_available")) != bool(seal_time.get("git_available"))):
        reasons.append("Git repository availability changed between the review and the seal")
    elif review_time.get("git_available") and seal_time.get("git_available"):
        if (not review_time.get("incomplete") and not seal_time.get("incomplete")
                and review_time.get("commit") != seal_time.get("commit")):
            reasons.append("Git HEAD changed between the review and the seal")
        a, b = review_time.get("changes_sha256"), seal_time.get("changes_sha256")
        if valid_digest(a) and valid_digest(b) and a != b:
            reasons.append("Working tree changes differ between the review and the seal")
    a, b = review_time.get("files_sha256"), seal_time.get("files_sha256")
    if valid_digest(a) and valid_digest(b) and a != b:
        reasons.append("Project files differ between the review and the seal")
        before, after = review_time.get("files"), seal_time.get("files")
        if isinstance(before, dict) and isinstance(after, dict):
            changed = sorted(p for p in set(before) | set(after) if before.get(p) != after.get(p))
            if changed:
                reasons[-1] += ": " + ", ".join(changed[:10]) + (" ..." if len(changed) > 10 else "")
    for item in listed:
        path = item["path"]
        before = (review_time.get("files") or {}).get(path)
        if valid_digest(before) and valid_digest(item.get("sha256")) and before != item["sha256"]:
            reasons.append("Sealed file differs from its review-time content: " + path)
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
    found = [r for r in host_receipts(directory) if r.get("run") == run]
    if len(found) > 1:
        raise EvidenceHold("More than one persisted receipt has the selected review identity.")
    for r in found:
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
    found = [r for r in seals if r.get("run") == run]
    if len(found) > 1:
        raise EvidenceHold("More than one persisted seal has the selected identity.")
    if found:
        return found[0]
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
        if (valid_digest(repo.get("changes_sha256")) and valid_digest(sealed.get("changes_sha256"))
                and sealed["changes_sha256"] != repo["changes_sha256"]):
            reasons.append("Working tree changes differ from the sealed state")
    incomplete = list(repo.get("incomplete") or [])
    if sealed.get("incomplete"):
        incomplete.append("The seal itself was recorded with incomplete Git state")
    if repo["available"] and repo.get("changes_sha256") is None and not incomplete:
        incomplete.append("Working tree state unavailable")
    now = current_file_hashes(root, sealed.get("files", []))
    changed = [a["path"] for a, b in zip(sealed.get("files", []), now)
               if valid_digest(a["sha256"]) and valid_digest(b["sha256"]) and a["sha256"] != b["sha256"]]
    if changed:
        reasons.append("Reviewed files changed or are missing: " + ", ".join(changed))
    if any(b["sha256"] is None for b in now):
        incomplete.append("A reviewed file is missing or unreadable now")
    if requirement is not None and sha256(requirement.encode("utf-8")) != seal_ev["fingerprints"]["requirement"]:
        reasons.append("Requirement differs from the sealed requirement")
    binding = seal_ev.get("review_binding")
    if isinstance(binding, dict):
        current = workspace_snapshot(cwd)
        at_seal = binding.get("seal_time") or {}
        if not complete_snapshot(current) or not valid_digest(at_seal.get("files_sha256")):
            incomplete.append("The current or sealed workspace inventory is incomplete")
        if current.get("project_sha256") != at_seal.get("project_sha256"):
            incomplete.append("The current project identity does not match the sealed project")
        reasons.extend(compare_snapshots(at_seal, current))
        if current.get("git_available") and (repo.get("head") != current.get("commit")
                                             or repo.get("changes_sha256") != current.get("changes_sha256")):
            incomplete.append("Git state changed while checking approval freshness")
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


def _offscript_protocol_record(value):
    from freehand.delivery_guard_external import _safe_path
    allowed={"base","head","contract_sha256","exit_code","adapter","artifact_sha256"}
    if type(value) is not dict or set(value)-allowed or not {"base","head","exit_code","adapter"}<=set(value):
        raise EvidenceHold("An OffScript adapter record requires exact base, head, exit code and adapter JSON.")
    base,head=value["base"],value["head"]
    if any(type(x) is not str or not COMMIT.fullmatch(x) for x in (base,head)) or base==head or len(base)!=len(head):
        raise EvidenceHold("OffScript adapter record requires exact distinct Git commits.")
    adapter=value["adapter"];code=value["exit_code"]
    if (type(adapter) is not dict or set(adapter)-{"schema_version","gate","version","verdict","findings","error"}
            or type(adapter.get("schema_version")) is not int or adapter.get("schema_version")!=1 or type(code) is not int or code not in (0,1,2)
            or adapter.get("verdict")!={0:"allow",1:"flag",2:"error"}[code]):
        raise EvidenceHold("OffScript adapter schema or exit/verdict alignment is invalid.")
    gate=text_field(adapter.get("gate"),"OffScript gate",limit=120,allow_empty=False)
    version=adapter.get("version")
    if version is None:
        if code!=2:
            raise EvidenceHold("A completed OffScript gate requires its version.")
    else:
        version=text_field(version,"OffScript gate version",limit=120,allow_empty=False)
    findings=adapter.get("findings")
    if type(findings) is not list or len(findings)>200:
        raise EvidenceHold("OffScript adapter findings must be a bounded array.")
    if code==2:
        if findings or not isinstance(adapter.get("error"),str) or not adapter["error"].strip():
            raise EvidenceHold("OffScript error must have no findings and a diagnostic.")
    elif "error" in adapter:
        raise EvidenceHold("A completed OffScript adapter cannot contain an error.")
    for f in findings:
        if type(f) is not dict or set(f)!={"rule","severity","message","locations"}:
            raise EvidenceHold("Malformed OffScript finding.")
        for key in ("rule","severity","message"):
            text_field(f[key],key,limit=4000,allow_empty=False)
        locations=f["locations"]
        if type(locations) is not list or len(locations)>200:
            raise EvidenceHold("Malformed OffScript locations.")
        for loc in locations:
            if type(loc) is not dict or set(loc)-{"path","start_line","end_line"} or "path" not in loc:
                raise EvidenceHold("Malformed OffScript location.")
            try:
                _safe_path(loc["path"])
            except ValueError:
                raise EvidenceHold("OffScript location must be a supported relative path.") from None
            for key in ("start_line","end_line"):
                if key in loc and (type(loc[key]) is not int or loc[key]<1):
                    raise EvidenceHold("OffScript line locations must be positive integers.")
            if "end_line" in loc and ("start_line" not in loc or loc["end_line"]<loc["start_line"]):
                raise EvidenceHold("OffScript location range is invalid.")
    contract=value.get("contract_sha256")
    artifact=value.get("artifact_sha256")
    if any(x is not None and (type(x) is not str or not SHA256.fullmatch(x)) for x in (contract,artifact)):
        raise EvidenceHold("OffScript artifact and contract digests must be SHA-256.")
    record={"tool":"OffScript","base":base.lower(),"commit":head.lower(),"result":{0:"ALLOW",1:"FLAG",2:"ERROR"}[code],
            "gate":gate,"gate_version":version,"adapter":adapter,"adapter_sha256":sha256(canonical(adapter)),
            "exit_code":code,"contract_sha256":contract.lower() if contract else None,
            "target_examination":"NOT_PROVEN","summary":"Operator-supplied protocol record; native gate verdict is not human approval."}
    if artifact:
        record["artifact_sha256"]=artifact.lower()
    record["record_sha256"]=sha256(canonical(record))
    return record


def offscript_record(value) -> dict:
    if isinstance(value,dict) and "adapter" in value:
        return _offscript_protocol_record(value)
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


LOCAL_ORIGINS = ("direct_composer", "same_origin_drawer")
DECISION_SCHEMA = "delivery-guard.local-decision/1"
CHECK_SCHEMA = "delivery-guard.advisory-check/1"
ACK_SCHEMA = "delivery-guard.advisory-acknowledgment/1"


def _digest(value):
    return sha256(canonical(value))


def _record(value):
    return {**value, "record_sha256": _digest(value)}


def _record_valid(value, schema):
    if not isinstance(value, dict) or value.get("schema") != schema:
        return False
    return valid_digest(value.get("record_sha256")) and value["record_sha256"] == _digest(
        {k: v for k, v in value.items() if k != "record_sha256"})


def _seal_reference(seal):
    ev = seal["evidence"]
    review = ev.get("review") or {}
    return {"session": seal.get("session"), "seal": seal["run"],
            "fingerprints": ev["fingerprints"], "kind": ev.get("kind", "state_capture"),
            "review_receipt": review.get("receipt_id"), "review_input_sha256": review.get("review_input_sha256")}


def _local_actor(origin, run):
    if origin not in LOCAL_ORIGINS or not isinstance(run, str) or not RUN.fullmatch(run):
        raise EvidenceHold("A direct local operator action is required.")
    return {"by": "operator", "identity_authenticated": False, "origin": origin,
            "recorded_at": datetime.now(timezone.utc).isoformat(timespec="milliseconds"), "run": run}


def _actor_valid(value, run):
    if not (value.get("by") == "operator" and value.get("identity_authenticated") is False
            and value.get("origin") in LOCAL_ORIGINS and value.get("run") == run
            and isinstance(run, str) and RUN.fullmatch(run)):
        return False
    try:
        stamp = datetime.fromisoformat(value["recorded_at"])
        return stamp.tzinfo is not None and stamp.utcoffset() == timezone.utc.utcoffset(stamp)
    except (KeyError, ValueError, TypeError):
        return False


def _unique_receipt(history, run, action, seal):
    if not isinstance(run, str) or not RUN.fullmatch(run):
        return None
    found = [r for r in history if r.get("run") == run]
    if len(found) != 1:
        return None
    r = found[0]
    e = r["evidence"]
    return r if r.get("outcome") == "FINISHED" and e.get("action") == action and e.get("seal") == seal else None


def _check_source(check):
    return "checkwashrun" if check and check.get("action") == "checkwashrun" else "checkwash"


def _check_value(check):
    return check.get("external_check" if _check_source(check) == "checkwashrun" else "checkwash") if check else None


def _check_reference(check):
    if check is None:
        return None
    result = _check_value(check)
    if not isinstance(result, dict):
        return None
    return {"run": check.get("_run"), "result": result.get("result"),
            "input_sha256": result.get("input_sha256"), "result_sha256": _digest(result),
            **({"source":"checkwashrun"} if _check_source(check) == "checkwashrun" else {})}


def _check_record_valid(check, seal, history):
    if not check or not _unique_receipt(history, check.get("_run"), _check_source(check), seal["run"]):
        return False
    binding = check.get("check_record")
    ref = _check_reference(check)
    if _check_source(check)=="checkwashrun":
        native=_check_value(check)
        if not isinstance(binding,dict) or not _actor_valid(binding,check.get("_run")):
            return False
        if not isinstance(native,dict) or native.get("head") != seal["evidence"]["reviewed"].get("commit"):
            return False
        if native.get("result") in ("FINDINGS","NO_FINDINGS"):
            from freehand import delivery_guard_external as external
            try:
                raw=native["raw_json"].encode("utf8")
                if (native.get("schema")!="delivery-guard.checkwash-native/1" or native.get("engine_sha256")!=external.PIN or
                        not valid_digest(native.get("input_sha256")) or sha256(raw)!=native.get("raw_stdout_sha256")
                        or native.get("raw_stderr_sha256")!=sha256(b"") or native.get("raw_stderr_bytes")!=0
                        or len(raw)!=native.get("raw_stdout_bytes")
                        or native.get("target_examination")!="NOT_PROVEN" or native.get("advisory_only") is not True):
                    return False
                # Exact original native bytes and finding projection must agree.
                parsed,findings=external._validate_native(native["process"],raw,b"",native["base"],native["head"],
                    lambda short: native["base"] if native["base"].startswith(short) else native["head"])
                if (findings!=native.get("findings") or native.get("finding_count")!=len(findings)
                        or parsed.get("verdict")!=native.get("native_verdict") or
                        native.get("result")!=("FINDINGS" if findings else "NO_FINDINGS")):
                    return False
            except (OSError,ValueError,TypeError,KeyError,UnicodeError,RecursionError):
                return False
    return (ref is not None and _record_valid(binding, CHECK_SCHEMA) and binding.get("reference") == _seal_reference(seal)
            and binding.get("check") == ref
            and type(binding.get("stale_at_check")) is bool
            and type(binding.get("incomplete_at_check")) is bool)


def _finding_ids(check):
    ref = _check_reference(check)
    if not ref or not valid_digest(ref["input_sha256"]):
        return {}
    return {_digest({"check": ref, "finding": f}): f for f in _check_value(check).get("findings", [])
            if isinstance(f, dict)}


def _acknowledgments(history, seal, check, current, source="checkwash"):
    """Read valid, exact recorded acknowledgments. A later check never inherits them."""
    out = []
    for r in history:
        ev = r["evidence"]
        if ev.get("action") != "acknowledge" or ev.get("seal") != seal["run"] or r.get("outcome") != "FINISHED":
            continue
        ack = ev.get("acknowledgment")
        run = r.get("run")
        if not (_record_valid(ack, ACK_SCHEMA) and _actor_valid(ack, run)
                and _unique_receipt(history, run, "acknowledge", seal["run"])
                and ack.get("reference") == _seal_reference(seal)
                and isinstance(ack.get("check"), dict) and type(ack.get("note")) is str
                and valid_digest(ack.get("finding"))
                and ack.get("stale_at_decision") is False and ack.get("incomplete_at_decision") is False):
            continue
        # Resolve the exact earlier check and reject malformed/duplicate IDs or pre-check acknowledgments.
        prior = history[:history.index(r)]
        if ack["check"].get("source", "checkwash") != source:
            continue
        cr = _unique_receipt(history, ack["check"].get("run"), source, seal["run"])
        if cr is None or cr not in prior:
            continue
        old = {**cr["evidence"], "_run": cr["run"]}
        binding = old.get("check_record") or {}
        if (not _check_record_valid(old, seal, history) or binding.get("stale_at_check") is not False
                or binding.get("incomplete_at_check") is not False
                or _check_value(old).get("result") != "FINDINGS" or ack["check"] != _check_reference(old)
                or ack.get("finding") not in _finding_ids(old)
                or _check_reference(latest_for(prior, seal["run"], source)) != ack["check"]):
            continue
        out.append({**ack, "current": bool(current and ack["check"] == _check_reference(check))})
    # No malformed duplicate decision can be presented as a current acknowledgment.
    keys = [(a["check"]["run"], a["finding"]) for a in out]
    return [a for a in out if keys.count((a["check"]["run"], a["finding"])) == 1]


def _approval_state(history, seal):
    approval = latest_for(history, seal["run"], "approve")
    if approval is None:
        return {"state": "pending", "by": None}
    decided = approval.get("human_approval")
    if not isinstance(decided, dict):
        decided = {}
    run = approval.get("_run")
    state = decided.get("state")
    if state not in ("approved", "rejected"):
        state = "unknown"
    legacy = {"state": state, "by": None, "run": run,
              "note": decided.get("note") if type(decided.get("note")) is str else "",
              # The old stored value is a claim, not verified decision-time freshness.
              "stale_at_decision": None, "incomplete_at_decision": None,
              "identity_authenticated": False, "attribution": "legacy_or_unverified"}
    r = _unique_receipt(history, run, "approve", seal["run"])
    if not (r and _record_valid(decided, DECISION_SCHEMA) and _actor_valid(decided, run)
            and decided.get("reference") == _seal_reference(seal) and state != "unknown"
            and decided.get("attribution") == "local_operator_record"
            and type(decided.get("stale_at_decision")) is bool and type(decided.get("incomplete_at_decision")) is bool
            and type(decided.get("note")) is str
            and (state != "approved" or not (decided["stale_at_decision"] or decided["incomplete_at_decision"]))):
        return legacy
    prior = history[:history.index(r)]
    if (seal not in prior or decided.get("advisory") != _check_reference(latest_for(prior, seal["run"], "checkwash"))
            or decided.get("external_advisory") != _check_reference(latest_for(prior, seal["run"], "checkwashrun"))):
        return legacy
    acks = decided.get("acknowledgments")
    if (not isinstance(acks, list) or not all(isinstance(a, str) for a in acks)
            or acks != sorted(set(acks))):
        return legacy
    check = latest_for(prior, seal["run"], "checkwash")
    external = latest_for(prior, seal["run"], "checkwashrun")
    if state=="approved" and external is not None:
        if (not _check_record_valid(external,seal,history) or _check_value(external).get("result") not in ("FINDINGS","NO_FINDINGS")
                or (external.get("check_record") or {}).get("incomplete_at_check") is not False
                or (external.get("check_record") or {}).get("stale_at_check") is not False):
            return legacy
    valid = {a["run"] for a in (_acknowledgments(prior, seal, check, True) +
              _acknowledgments(prior, seal, external, True, "checkwashrun")) if a["current"]
             and _unique_receipt(history, a["run"], "acknowledge", seal["run"])}
    if not set(acks) <= valid:
        return legacy
    return {**decided, "attribution": "local_operator_record"}



def bound_eligibility(directory, seal_ev, cwd):
    """A matching-looking seal is insufficient: revalidate exact persisted review proof."""
    bound = seal_ev.get("review")
    binding = seal_ev.get("review_binding")
    if not isinstance(bound, dict) or not isinstance(binding, dict):
        return False
    try:
        receipt, review = find_review(directory, bound.get("receipt_id"))
        review = review_captures(directory, receipt, review)
        timing = review.get("capture_timing")
        opening, end = review.get("snapshot"), review.get("snapshot_end")
        fingerprints = _fingerprints(seal_ev["requirement"], seal_ev["scope"], seal_ev["exclusions"],
                                     seal_ev["reviewed"])
        fingerprints["review_input"] = review["input_sha256"]
        fingerprints["review_binding"] = sha256(canonical({"binding": binding, "review": bound}))
        at_seal = binding.get("seal_time") or {}
        if not isinstance(opening, dict) or not isinstance(end, dict):
            return False
        differences = compare_snapshots(opening, end) + compare_snapshots(opening, at_seal,
                                                                           seal_ev["reviewed"].get("files", ()))
        if bool(differences) != bool(binding.get("diverged_from_review")):
            return False
        return bool(completion_verified(receipt, review) and bound.get("model_reviewed") is True
                    and bound.get("mode") == "review" and bound.get("host_review_outcome") == "FINISHED"
                    and bound.get("review_input") == review["input"]
                    and bound.get("review_input_sha256") == bound.get("outbound_user_sha256") == review["input_sha256"]
                    and fingerprints == seal_ev.get("fingerprints")
                    and isinstance(timing, dict) and timing.get("project_sha256") == project_identity(cwd)
                    and start_capture_verified(review, opening)[0]
                    and capture_valid(opening, timing, phase="start", session=Path(directory).name, run=receipt["run"])
                    and capture_valid(end, timing, phase="end", session=Path(directory).name, run=receipt["run"])
                    and snapshot_summary(opening) == binding.get("review_time")
                    and snapshot_summary(end) == binding.get("review_end")
                    and timing == binding.get("capture_timing")
                    and end["observation_start_ns"] >= timing["completed_monotonic_ns"]
                    and valid_digest(at_seal.get("files_sha256"))
                    and at_seal.get("project_sha256") == timing["project_sha256"]
                    and at_seal.get("observation_clock") == timing["clock"]
                    and type(at_seal.get("observation_start_ns")) is int
                    and at_seal["observation_start_ns"] >= end["observation_end_ns"]
                    and binding.get("status") == ("diverged_from_review" if differences else "matches_review")
                    and binding.get("start_capture_before_dispatch") is True
                    and not binding.get("incomplete_reasons"))
    except (EvidenceHold, OSError, ValueError, TypeError, KeyError, UnicodeError):
        return False


def _local_check(cwd, seal_ev):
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
    return result


def _external_staleness(seal_ev,cwd,result):
    """The external engine path must not invoke Git with the original project's
    config/hooks or read ignored content. Exact live inventory and staged bytes
    are checked in the isolated worker before a complete result is admitted."""
    from freehand import delivery_guard_external as external
    recorded=seal_ev["reviewed"]; reasons=[]; incomplete=[]; head=None
    try:
        root=external.find_root(cwd)
        head=external._source_head(root)
        binding=seal_ev.get("review_binding")
        if isinstance(binding,dict):
            captured=binding.get("seal_time") or {}
            if (captured.get("project_sha256")!=project_identity(cwd)
                    or captured.get("root_sha256")!=project_identity(root)):
                incomplete.append("The current project identity does not match the sealed project")
    except (OSError,ValueError,TypeError,KeyError,UnicodeError):
        incomplete.append("CheckWash needs a normal local Git project.")
    if recorded.get("commit")!=head:
        reasons.append("Git HEAD changed")
    clean_digest=sha256(b"staged\0\0unstaged\0\0untracked\0")
    if (not recorded.get("git_available") or recorded.get("dirty") is not False
            or recorded.get("changes_sha256")!=clean_digest or recorded.get("incomplete")):
        incomplete.append("CheckWash needs a current clean Git seal at the selected HEAD.")
    binding=seal_ev.get("review_binding") or {}
    diverged=bool(binding.get("diverged_from_review"))
    if diverged:
        reasons.extend(binding.get("reasons") or ["Diverged from the review"])
    complete=(isinstance(result,dict) and result.get("result") in ("FINDINGS","NO_FINDINGS")
              and result.get("head")==head and not reasons and not incomplete)
    return {"stale":bool(reasons),"reasons":reasons,"incomplete":bool(incomplete),
            "incomplete_reasons":incomplete,"diverged_from_review":diverged,
            "current":{"commit":head,"changes_sha256":clean_digest if complete else None,
                       "files":recorded.get("files",[]) if complete else []}}


def run(action: str, body: str, *, directory, cwd, origin=None, receipt_run=None, external_result=None,external_deadline=None):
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
                     "model_reviewed": completion_verified(receipt, review),
                     "outbound_user_sha256": (review.get("capture_timing") or {}).get("outbound_user_sha256")}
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
            # All sealed file hashes must belong to the same captured inventory; an explicitly
            # selected ignored or otherwise uncaptured path cannot be retroactively reviewed.
            for key in ("git_available", "commit", "changes_sha256", "dirty"):
                if reviewed.get(key) != seal_time.get(key):
                    seal_time.setdefault("incomplete", []).append("Git state changed while sealing")
            for item in reviewed["files"]:
                if (seal_time.get("files") or {}).get(item["path"]) != item["sha256"]:
                    seal_time.setdefault("incomplete", []).append("A selected file is outside or differs from the captured inventory")
            if seal_time.get("incomplete"):
                seal_time["files_sha256"] = None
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
                verified = verified and capture_valid(review_time, timing, phase="start",
                                                     session=Path(directory).name, run=receipt["run"])
                binding["start_capture_before_dispatch"] = verified
                if not verified and not why:
                    why = "the opening observation belongs to another session or review"
                if not completion_verified(receipt, review):
                    bad.append("the selected review has no verified completed dispatch")
                if isinstance(end, dict):
                    if (not capture_valid(end, timing, phase="end", session=Path(directory).name, run=receipt["run"])
                            or type(timing.get("completed_monotonic_ns")) is not int
                            or end.get("observation_start_ns", -1) < timing["completed_monotonic_ns"]):
                        bad.append("the end-of-review observation is incomplete or out of order")
                if (not complete_snapshot(seal_time) or not isinstance(timing, dict)
                        or seal_time.get("project_sha256") != timing.get("project_sha256")
                        or seal_time.get("observation_clock") != timing.get("clock")
                        or (isinstance(end, dict) and (type(end.get("observation_end_ns")) is not int
                            or seal_time["observation_start_ns"] < end["observation_end_ns"]))):
                    bad.append("the seal-time project observation is incomplete, out of order or belongs to another project")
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
            ev["fingerprints"]["review_binding"] = sha256(canonical({"binding": binding, "review": bound}))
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
               "checkwash": {"seal"}, "checkwashrun": {"seal", "base", "head", "request"}, "acknowledge": {"seal", "check", "finding", "note"},
               "offscript": {"seal", "path", "record"},
               "export": {"seal", "pull_request", "preview", "expected_digest"}}[action]
    required = {"approve": {"decision"}, "acknowledge": {"seal", "check", "finding"},
                "checkwashrun":{"seal","base","head"}}.get(action, set())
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
    stale = _external_staleness(seal_ev,cwd,external_result) if action=="checkwashrun" else staleness(seal_ev, cwd, requirement)
    kind = seal_ev.get("kind") or ("state_capture" if seal_ev.get("host_outcome") == "CAPTURED" else "bound_review")
    base = {"schema": SCHEMA, "action": action, "seal": seal_run, "kind": kind,
            "requirement": seal_ev.get("requirement", ""), "scope": seal_ev.get("scope", ""),
            "exclusions": seal_ev.get("exclusions", ""),
            "fingerprints": dict(seal_ev["fingerprints"]), "reviewed": seal_ev["reviewed"],
            "host_outcome": seal_ev["host_outcome"], "human_approval": _approval_state(history, seal),
            "stale": stale, "inference": False}
    if isinstance(seal_ev.get("review"), dict):
        base["review"] = seal_ev["review"]
    if isinstance(seal_ev.get("review_binding"), dict):
        base["review_binding"] = seal_ev["review_binding"]

    def advisory_incomplete():
        """Reasons why the latest recorded advisory check of this seal is incomplete (empty: none or not run)."""
        check = latest_for(history, seal_run, "checkwash")
        reasons=[]
        if check is not None and check["checkwash"].get("result")=="INCOMPLETE":
            reasons += ["Local test-integrity checks (experimental) incomplete: "+x
                        for x in (check["checkwash"].get("incomplete_reasons") or ["input could not be read"])]
        external=latest_for(history,seal_run,"checkwashrun")
        if external is not None and not (action=="checkwashrun" and external_result is not None):
            native=external.get("external_check") or {}
            rec=external.get("check_record") or {}
            if (native.get("result") not in ("FINDINGS","NO_FINDINGS") or
                    not _check_record_valid(external,seal,history) or rec.get("stale_at_check") is not False or
                    rec.get("incomplete_at_check") is not False or
                    rec.get("project_sha256") != project_identity(cwd)):
                reasons += ["CheckWash committed-range check incomplete: "+x
                            for x in (native.get("incomplete_reasons") or ["input or recorded check could not be verified"])]
        return reasons

    def incomplete_now(extra=()):
        reasons = list(stale.get("incomplete_reasons") or []) + list(extra)
        if kind == "bound_review" and not bound_eligibility(directory, seal_ev, cwd):
            reasons.append("The selected review does not have complete verified approval evidence")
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
    base["external_approval_policy"]="An incomplete CheckWash run blocks approval until a complete rerun."

    def check_state():
        """Latest local test-integrity result for this seal, marked stale if the working tree moved since."""
        check = latest_for(history, seal_run, "checkwash")
        if check is None:
            return None
        cw = dict(check["checkwash"])
        repo_now = repository(cwd)
        cw["stale"] = bool(cw.get("stale") or stale["stale"] or stale["incomplete"]) or cw.get("commit") != repo_now.get("head") \
            or cw.get("changes_sha256") != (repo_now.get("changes_sha256") if repo_now["available"] else None) \
            or bool(repo_now.get("incomplete"))
        valid = _check_record_valid(check, seal, history)
        rec = check.get("check_record") or {}
        admitted = bool(valid and not cw["stale"] and not rec.get("stale_at_check")
                        and not rec.get("incomplete_at_check") and cw.get("result") == "FINDINGS"
                        and rec.get("project_sha256") == project_identity(cwd)
                        and not base.get("incomplete", {}).get("incomplete"))
        acks = _acknowledgments(history, seal, check, admitted)
        current_ids = {a["finding"] for a in acks if a["current"]}
        cw["run"] = check.get("_run")
        cw["acknowledgeable"] = admitted
        cw["findings"] = [{**f, "id": fid, "acknowledged": fid in current_ids}
                          for fid, f in _finding_ids(check).items()] if valid else cw.get("findings", [])
        cw["recorded_finding_count"] = len(cw["findings"])
        cw["acknowledged_count"] = len(current_ids)
        historical = [a for a in acks if not a["current"]]
        base["acknowledgments"] = [{k: v for k, v in a.items() if k != "reference"}
                                   for a in historical[-200:] + [a for a in acks if a["current"]]]
        base["historical_acknowledgment_count"] = len(historical)
        return cw

    def external_state():
        check=latest_for(history,seal_run,"checkwashrun")
        if check is None:
            return None
        cw={**(check.get("external_check") or {})}
        cw.pop("raw_json",None)
        rec=check.get("check_record") or {}
        cw["stale"]=bool(stale["stale"] or stale["incomplete"] or rec.get("stale_at_check") or
                         cw.get("head")!=stale["current"].get("commit") or
                         rec.get("project_sha256")!=project_identity(cwd))
        valid=_check_record_valid(check,seal,history)
        admitted=bool(valid and not cw["stale"] and not rec.get("incomplete_at_check") and
                      cw.get("result")=="FINDINGS" and not base.get("incomplete",{}).get("incomplete"))
        acks=_acknowledgments(history,seal,check,admitted,"checkwashrun")
        current_ids={a["finding"] for a in acks if a["current"]}
        cw["run"]=check.get("_run");cw["acknowledgeable"]=admitted
        if valid:
            cw.update(recorded_at=rec.get("recorded_at"),origin=rec.get("origin"),identity_authenticated=False)
        cw["findings"]=[{**f,"id":fid,"acknowledged":fid in current_ids}
                         for fid,f in _finding_ids(check).items()] if valid else []
        cw["acknowledged_count"]=len(current_ids);cw["recorded_finding_count"]=len(cw["findings"])
        historical=[a for a in acks if not a["current"]]
        base["external_acknowledgments"]=[{k:v for k,v in a.items() if k!="reference"}
                                           for a in historical[-200:]+[a for a in acks if a["current"]]]
        base["external_historical_acknowledgment_count"]=len(historical)
        return cw

    if action == "status":
        bad = incomplete_now()
        cw = check_state()
        if cw is not None:
            base["checkwash"] = cw
        native=external_state()
        if native is not None:
            base["external_check"]=native
        off = latest_for(history, seal_run, "offscript")
        if off is not None:
            base["offscript"] = off["offscript"]
        base["seals"] = seals_list()
        base["reviews"] = bindable_reviews()
        if stale.get("diverged_from_review") and (bad or base["advisory_incomplete"]["incomplete"]):
            return "FINISHED", ("Evidence diverged from the review: " + "; ".join(stale["reasons"])
                                + ". Evidence incomplete: " + "; ".join(base["incomplete"]["reasons"])), base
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
        if decision == "approved" and (incomplete_now() or (kind == "bound_review"
                and ((seal_ev.get("review_binding") or {}).get("status") != "matches_review"
                     or (seal_ev.get("review_binding") or {}).get("reasons")))):
            return "HOLD", ("Approval refused: the evidence is incomplete ("
                            + "; ".join(base["incomplete"]["reasons"]) + ")."), base
        if decision == "approved" and advisory_incomplete():
            incomplete_now()
            return "HOLD", ("Approval refused: an advisory check is incomplete ("
                            + "; ".join(base["advisory_incomplete"]["reasons"]) + "). Re-run it cleanly before "
                            "approving. " + APPROVAL_POLICY), base
        incomplete_now()
        prior = base["human_approval"]
        if (prior.get("state") == decision and prior.get("note", "") == note
                and prior.get("attribution") == "local_operator_record"):
            return "HOLD", "This human decision was already recorded for the selected seal.", base
        check_state()
        external_state()
        base["human_approval"] = _record({"schema": DECISION_SCHEMA, **_local_actor(origin, receipt_run),
            "state": decision, "note": note, "reference": _seal_reference(seal), "attribution": "local_operator_record",
            "stale_at_decision": stale["stale"], "incomplete_at_decision": base["incomplete"]["incomplete"],
            "advisory": _check_reference(latest_for(history, seal_run, "checkwash")),
            **({"external_advisory": _check_reference(latest_for(history,seal_run,"checkwashrun"))}
               if latest_for(history,seal_run,"checkwashrun") is not None else {}),
            "acknowledgments": sorted(a["run"] for a in base.get("acknowledgments", [])+base.get("external_acknowledgments",[]) if a["current"])})
        return "FINISHED", "Human decision recorded: " + decision + ". The host outcome is unchanged.", base

    if action == "checkwash":
        result = _local_check(cwd, seal_ev)
        after = staleness(seal_ev, cwd)
        result["stale"] = bool(stale["stale"] or after["stale"] or stale["incomplete"] or after["incomplete"]
                               or stale["current"] != after["current"]
                               or result["commit"] != after["current"]["commit"]
                               or result["changes_sha256"] != after["current"]["changes_sha256"])
        base["checkwash"] = result
        base["check_record"] = _record({"schema": CHECK_SCHEMA, "reference": _seal_reference(seal),
                                       "check": _check_reference({"_run": receipt_run, "checkwash": result}),
                                       "project_sha256": project_identity(cwd),
                                       "stale_at_check": result["stale"],
                                       "incomplete_at_check": result["result"] == "INCOMPLETE"})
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

    if action == "checkwashrun":
        from freehand import delivery_guard_external as external
        base_id,head=v["base"],v["head"]
        if "request" in v and (type(v["request"]) is not str or not RUN.fullmatch(v["request"])):
            raise EvidenceHold("Invalid CheckWash request identity.")
        if any(type(x) is not str or not external.OID.fullmatch(x) for x in (base_id,head)):
            raise EvidenceHold("CheckWash requires full exact lowercase base and head commit IDs.")
        reasons=[]
        if base_id==head or len(base_id)!=len(head):
            reasons.append("A nonempty ancestor range is required.")
        if (not seal_ev["reviewed"].get("git_available") or seal_ev["reviewed"].get("dirty") is not False
                or head!=seal_ev["reviewed"].get("commit") or head!=stale["current"].get("commit")
                or stale["stale"] or stale["incomplete"]):
            reasons.append("CheckWash needs a current clean Git seal at the selected HEAD.")
        if external_result is None:
            result={"schema":"delivery-guard.checkwash-native/1","engine_version":external.VERSION,
                    "engine_sha256":external.PIN,"base":base_id,"head":head,"result":"INCOMPLETE",
                    "input_sha256":None,"finding_count":0,"findings":[],"advisory_only":True,
                    "target_examination":"NOT_PROVEN","scope":"committed_git_range",
                    "pending":not bool(reasons),
                    "incomplete_reasons":reasons or ["CheckWash was started; completion has not been recorded."]}
        else:
            result=dict(external_result)
            if external_deadline is not None and time.monotonic()>=external_deadline:
                reasons.append("CheckWash shared deadline expired before final receipt admission.")
            if result.get("base")!=base_id or result.get("head")!=head or result.get("engine_sha256")!=external.PIN:
                reasons.append("CheckWash result identity does not match the selected range.")
            if reasons:
                result={"schema":"delivery-guard.checkwash-native/1","engine_version":external.VERSION,
                        "engine_sha256":external.PIN,"base":base_id,"head":head,"result":"INCOMPLETE",
                        "input_sha256":None,"findings":[],"finding_count":0,
                        "advisory_only":True,"target_examination":"NOT_PROVEN","scope":"committed_git_range",
                        "incomplete_reasons":reasons}
            result["pending"]=False
        result["commit"]=stale["current"].get("commit")
        result["changes_sha256"]=stale["current"].get("changes_sha256")
        result["stale"]=bool(stale["stale"] or stale["incomplete"] or head!=seal_ev["reviewed"].get("commit") or head!=stale["current"].get("commit"))
        base["external_check"]=result
        base["check_record"]=_record({"schema":CHECK_SCHEMA,**_local_actor(origin,receipt_run),"reference":_seal_reference(seal),
            "check":_check_reference({"action":action,"_run":receipt_run,"external_check":result}),
            "project_sha256":project_identity(cwd),"stale_at_check":result["stale"],
            "incomplete_at_check":result["result"] not in ("FINDINGS","NO_FINDINGS")})
        incomplete_now(result.get("incomplete_reasons",[]))
        return "FINISHED", ("CheckWash committed-range check: "+result["result"]+
                            ". Advisory only; no proof of complete target examination."),base

    if action == "acknowledge":
        incomplete_now()
        candidate=latest_for(history,seal_run,"checkwashrun")
        source="checkwashrun" if candidate and candidate.get("_run")==v["check"] else "checkwash"
        cw = external_state() if source=="checkwashrun" else check_state()
        if (not cw or not cw["acknowledgeable"] or v["check"] != cw["run"]
                or not isinstance(v["finding"], str) or not valid_digest(v["finding"])):
            raise EvidenceHold("Acknowledgment requires a current, complete recorded advisory finding.")
        finding = next((f for f in cw["findings"] if f.get("id") == v["finding"]), None)
        if finding is None or finding.get("acknowledged"):
            raise EvidenceHold("The selected finding is unavailable or already acknowledged.")
        exact = latest_for(history, seal_run, source)
        if source=="checkwash":
            actual = _local_check(cwd, seal_ev)
            after = staleness(seal_ev, cwd)
            if (actual["result"] != "FINDINGS" or actual["input_sha256"] != exact["checkwash"]["input_sha256"]
                    or actual["findings"] != exact["checkwash"]["findings"]
                    or stale["current"] != after["current"] or after["stale"] or after["incomplete"]):
                raise EvidenceHold("Advisory inputs changed or could not be verified; run the check again.")
        else:
            after=staleness(seal_ev,cwd)
            if (after["stale"] or after["incomplete"] or stale["current"]!=after["current"]
                    or _check_value(exact).get("head")!=after["current"].get("commit")
                    or not _check_record_valid(exact,seal,history)):
                raise EvidenceHold("CheckWash committed-range evidence is no longer current.")
        base["acknowledgment"] = _record({"schema": ACK_SCHEMA, **_local_actor(origin, receipt_run),
            "reference": _seal_reference(seal), "check": _check_reference(exact), "finding": v["finding"],
            "note": text_field(v.get("note", ""), "note", limit=4000), "stale_at_decision": False,
            "incomplete_at_decision": False})
        return "FINISHED", "Finding acknowledged. This does not resolve the finding or approve delivery.", base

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
        if "adapter" in record and record.get("artifact_sha256"):
            record["claimed_artifact_sha256"]=record.pop("artifact_sha256")
        if artifact_hash:
            record["artifact_sha256"] = artifact_hash
        elif "adapter" in record:
            record["artifact_sha256"]=sha256(canonical(value))
        if "adapter" in record:
            record["record_sha256"]=sha256(canonical({k:v for k,v in record.items() if k!="record_sha256"}))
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
    incomplete_now()
    check = check_state()
    native=external_state()
    off = latest_for(history, seal_run, "offscript")
    commit = seal_ev["reviewed"].get("commit")
    repo_now = repository(cwd)
    current_head = repo_now.get("head")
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
        lines += ["", "## Text actually reviewed (submitted to the model)" if bound.get("model_reviewed")
                  else "## Recorded review input (completed review not verified)", "",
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
        label = "sealed content" if key == "reviewed_content" else key.replace("_", " ")
        lines.append("| " + label + " | " + '`' + seal_ev["fingerprints"][key] + '`' + " |")
    for key, label in (("review_input", "recorded review input"), ("review_binding", "review binding")):
        if valid_digest(seal_ev["fingerprints"].get(key)):
            lines.append("| " + label + " | " + '`' + seal_ev["fingerprints"][key] + '`' + " |")
    for item in seal_ev["reviewed"].get("files", []):
        lines.append("| file " + '`' + md(item["path"]) + '`' + " | " + '`' + item["sha256"] + '`' + " |")
    if seal_ev["reviewed"].get("files"):
        lines += ["", "File entries are host fingerprints at sealing, not proof of files inspected by the model."]
    lines += ["", "## Requirement", "", "> " + md(seal_ev["requirement"])]
    if seal_ev.get("scope"):
        lines += ["", "**Scope:** " + md(seal_ev["scope"])]
    if seal_ev.get("exclusions"):
        lines += ["", "**Exclusions:** " + md(seal_ev["exclusions"])]
    approval_changed = approval["state"] != "pending" and stale["stale"] and approval.get("stale_at_decision") is False
    lines += ["", "## Outcome", "",
              "- Approval policy: " + APPROVAL_POLICY,
              "- An incomplete CheckWash run blocks approval until a complete rerun.",
              "- Host outcome: **" + md(seal_ev["host_outcome"]) + "**"
              + (" (state capture, not a completed review)" if seal_ev["host_outcome"] == "CAPTURED" else ""),
              "- Human decision: **" + md(approval["state"]) + "**"
              + (" (note: " + md(approval.get("note", "")) + ")" if approval.get("note") else "")
              + (" (recorded before the evidence became stale)" if approval_changed else ""),
              "- Evidence stale: **" + ("yes" if stale["stale"] else "no") + "**"
              + (" (" + md("; ".join(stale["reasons"])) + ")" if stale["stale"] else ""),
              "- Evidence incomplete: **" + ("yes" if base["incomplete"]["incomplete"] else "no") + "**"
              + (" (" + md("; ".join(base["incomplete"]["reasons"])) + ")" if base["incomplete"]["incomplete"] else "")]
    if approval["state"] != "pending":
        if approval.get("attribution") == "local_operator_record":
            lines += ["- Attribution: locally recorded operator decision; identity not independently authenticated.",
                      "- Decision receipt: `" + md(approval["run"]) + "`",
                      "- Recorded at (UTC): " + md(approval["recorded_at"]),
                      "- Local entry point: " + md(approval["origin"]),
                      "- Decision record SHA-256: `" + md(approval["record_sha256"]) + "`",
                      "- Stale at decision: " + ("yes" if approval["stale_at_decision"] else "no"),
                      "- Incomplete at decision: " + ("yes" if approval["incomplete_at_decision"] else "no")]
            if approval.get("advisory"):
                lines.append("- Advisory receipt at decision: `" + md(approval["advisory"]["run"]) + "`")
            if approval.get("external_advisory"):
                lines.append("- CheckWash native advisory receipt at decision: "+md(approval["external_advisory"]["run"]))
            for ack_id in approval["acknowledgments"]:
                lines.append("- Finding acknowledgment at decision: `" + md(ack_id) + "`")
        else:
            lines.append("- Attribution: historical decision; attribution unavailable or unverified. Identity not independently authenticated.")
            lines.append("- Stale at decision: " + ("yes" if approval.get("stale_at_decision") is True else
                          "no" if approval.get("stale_at_decision") is False else "unknown"))
    if check:
        lines += ["", "## Local test-integrity checks (experimental)", "",
                  "- Result: **" + md(check["result"]) + "**, " + str(check["finding_count"]) + " finding(s)"
                  + (" (recorded on another state; re-run before relying on it)" if check["stale"] else "")]
        for reason in check.get("incomplete_reasons") or []:
            lines.append("  - incomplete: " + md(reason))
        for f in check["findings"][:50]:
            lines.append("  - " + '`' + md(f["path"]) + '`' + ": " + md(f["kind"]) + ", " + md(f["detail"])
                         + (" / finding `" + md(f["id"]) + "`" if f.get("id") else "")
                         + (" (acknowledged, not resolved)" if f.get("acknowledged") else ""))
        lines.append("- Check receipt: `" + md(check.get("run")) + "`")
        lines.append("- Check input SHA-256: `" + md(check.get("input_sha256")) + "`")
        lines.append("- Recorded findings: " + str(check["recorded_finding_count"]) + " of " + str(check["finding_count"]))
        lines.append("- Zero findings does not prove tests are correct.")
        if check["recorded_finding_count"] > 50:
            lines.append("- This report lists the first 50 recorded findings.")
        lines.append("- Historical acknowledgments: " + str(base.get("historical_acknowledgment_count", 0))
                     + " (up to the latest 200 shown).")
        for ack in base.get("acknowledgments", []):
            lines += ["- Finding acknowledgment (not resolution): `" + md(ack["finding"]) + "`"
                      + " / check `" + md(ack["check"]["run"]) + "` / receipt `" + md(ack["run"]) + "`"
                      + (" (current check)" if ack["current"] else " (historical check)"),
                      "  - Locally recorded, identity not independently authenticated; " + md(ack["recorded_at"])
                      + "; record SHA-256 `" + md(ack["record_sha256"]) + "`"]
            if ack["note"]:
                lines.append("  - Note: " + md(ack["note"]))
    if native:
        lines += ["","## CheckWash committed-range advisory (native engine)","",
                  "- Result: **"+md(native.get("result"))+"**; native verdict: "+md(native.get("native_verdict","unavailable")),
                  "- Engine: "+md(native.get("engine_version"))+" SHA-256: "+md(native.get("engine_sha256")),
                  "- Range: "+md(native.get("base"))+".."+md(native.get("head")),
                  "- Check receipt: "+md(native.get("run")),
                  "- Recorded at (UTC): "+md(native.get("recorded_at"))+"; local operator entry point: "+md(native.get("origin")),
                  "- Local operator record; identity not independently authenticated.",
                  "- Input SHA-256: "+md(native.get("input_sha256")),
                  "- Raw native output SHA-256: "+md(native.get("raw_stdout_sha256")),
                  "- Exact committed diff SHA-256: "+md((native.get("input_witness") or {}).get("raw_diff_sha256")),
                  "- Effective policy SHA-256: "+md((native.get("input_witness") or {}).get("effective_policy_sha256")),
                  "- Target examination: NOT_PROVEN. Findings are advisory, not human approval."]
        if native.get("stale"):
            lines.append("- Recorded check is stale.")
        for reason in native.get("incomplete_reasons",[]):
            lines.append("- Incomplete: "+md(reason))
        for f in native.get("findings",[]):
            lines.append("- "+md(f["path"])+": "+md(f["kind"])+", "+md(f["detail"])+" / finding "+md(f["id"])+
                         (" (acknowledged, not resolved)" if f.get("acknowledged") else ""))
        for ack in base.get("external_acknowledgments",[]):
            lines.append("- Finding acknowledgment (not resolution): "+md(ack["finding"])+" / check "+
                         md(ack["check"]["run"])+" / receipt "+md(ack["run"])+" / "+md(ack["recorded_at"]))
    if off:
        o = off["offscript"]
        o_stale = o["stale"] or stale["stale"] or bool(current_head and o["commit"] != current_head)
        lines += ["", "## OffScript record (optional, operator-supplied)", "",
                  "- Result: **" + o["result"] + "**, bound to commit " + '`' + o["commit"] + '`'
                  + (" (stale)" if o_stale else ""),
                  "- Record SHA-256: " + '`' + o["record_sha256"] + '`',
                  "- Optional operator-supplied record; provenance is not independently verified."]
        if "adapter" in o:
            lines += ["- Gate: "+md(o.get("gate"))+" "+md(o.get("gate_version")),
                      "- Base: "+md(o.get("base")),"- Native verdict: "+md(o["adapter"].get("verdict")),
                      "- Adapter JSON SHA-256: "+md(o.get("adapter_sha256")),
                      "- Contract SHA-256: "+md(o.get("contract_sha256") or "not supplied"),
                      "- Target examination: NOT_PROVEN."]
            for f in o["adapter"].get("findings",[]):
                lines.append("- "+md(f["rule"])+" ("+md(f["severity"])+"): "+md(f["message"]))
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
