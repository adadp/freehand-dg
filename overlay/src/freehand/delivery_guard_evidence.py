# SPDX-FileCopyrightText: 2026 ADADP AI LTD
# SPDX-License-Identifier: MIT
"""Delivery Guard verifiable-delivery evidence: opt-in, local, deterministic. No model call, no network.

Commands (explicitly typed or pasted by the operator, like every Delivery Guard command):

  /adadp-delivery-guard DG/1 evidence=seal       {"requirement": ..., "scope": ..., "exclusions": ..., "files": [...]}
  /adadp-delivery-guard DG/1 evidence=status     {"seal": "<run>"}            (or {} for the latest seal)
  /adadp-delivery-guard DG/1 evidence=approve    {"seal": "<run>", "decision": "approved" | "rejected", "note": ...}
  /adadp-delivery-guard DG/1 evidence=checkwash  {"seal": "<run>"}            (or {})
  /adadp-delivery-guard DG/1 evidence=offscript  {"seal": "<run>", "path": "relative/record.json"}  (or "record": {...})
  /adadp-delivery-guard DG/1 evidence=export     {"seal": "<run>", "pull_request": 12}

Each command writes an ordinary host receipt (acceptance stays HOLD) with an "evidence" object. Evidence lives in the
conversation journal only; later commands read it back from there, bound to this conversation.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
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


def repository(cwd) -> dict:
    """HEAD and a digest of the working tree changes (staged, unstaged and untracked files)."""
    if cwd is None:
        return {"available": False, "reason": "no project folder"}
    cwd = Path(cwd)
    top = _git(cwd, "rev-parse", "--show-toplevel")
    if top is None:
        return {"available": False, "reason": "not a Git repository or Git unavailable"}
    root = Path(top.decode("utf-8", "surrogateescape").strip())
    head = _git(root, "rev-parse", "--verify", "-q", "HEAD")
    head = head.decode().strip().lower() if head else None
    staged = _git(root, "diff", "--cached", "--no-color", "--no-ext-diff", "--binary") or b""
    unstaged = _git(root, "diff", "--no-color", "--no-ext-diff", "--binary") or b""
    untracked = _git(root, "ls-files", "--others", "--exclude-standard", "-z") or b""
    parts = [b"staged\0", staged, b"\0unstaged\0", unstaged, b"\0untracked\0"]
    for name in sorted(n for n in untracked.split(b"\0") if n):
        path = root / name.decode("utf-8", "surrogateescape")
        digest = sha256(path.read_bytes()) if path.is_file() and not path.is_symlink() else "not-a-regular-file"
        parts += [name, b"\0", digest.encode(), b"\0"]
    return {"available": True, "root": root, "head": head if head and COMMIT.fullmatch(head) else None,
            "changes_sha256": sha256(b"".join(parts)),
            "dirty": bool(staged or unstaged or untracked.strip(b"\0"))}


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
        if sealed.get("changes_sha256") != repo.get("changes_sha256"):
            reasons.append("Working tree changes differ from the sealed state")
    now = current_file_hashes(root, sealed.get("files", []))
    changed = [a["path"] for a, b in zip(sealed.get("files", []), now) if a["sha256"] != b["sha256"]]
    if changed:
        reasons.append("Reviewed files changed or are missing: " + ", ".join(changed))
    if requirement is not None and sha256(requirement.encode("utf-8")) != seal_ev["fingerprints"]["requirement"]:
        reasons.append("Requirement differs from the sealed requirement")
    return {"stale": bool(reasons), "reasons": reasons,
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


def checkwash(diff: str, sources: dict) -> dict:
    """Flag test-integrity smells in changed test files (diff) and in their current content."""
    findings = []
    for path, removed, added in parse_diff(diff):
        for line in added:
            for pattern, what in SKIP_PATTERNS:
                if pattern.search(line):
                    findings.append({"path": path, "kind": "skipped", "detail": what, "line": line.strip()[:200]})
                    break
            for pattern, what in TAUTOLOGY_PATTERNS:
                if pattern.search(line):
                    findings.append({"path": path, "kind": "tautology", "detail": what, "line": line.strip()[:200]})
                    break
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
    for path, text in sorted(sources.items()):
        if not is_test_file(path):
            continue
        lines = text.splitlines()
        for n, line in enumerate(lines, 1):
            for pattern, what in SKIP_PATTERNS:
                if pattern.search(line):
                    findings.append({"path": path, "kind": "skipped", "detail": what, "line": n})
                    break
            for pattern, what in TAUTOLOGY_PATTERNS:
                if pattern.search(line):
                    findings.append({"path": path, "kind": "tautology", "detail": what, "line": n})
                    break
        _empty_tests(path, lines, findings)
    unique, seen = [], set()
    for f in findings:
        key = canonical(f)
        if key not in seen:
            seen.add(key)
            unique.append(f)
    return {"tool": "checkwash-local/1", "deterministic": True, "inference": False,
            "result": "PASS" if not unique else "SMELLS_FOUND", "findings": unique[:200],
            "finding_count": len(unique), "input_sha256": sha256(canonical([diff, sorted(sources.items())]))}


def working_diff(cwd) -> str:
    repo = repository(cwd)
    if not repo["available"]:
        return ""
    root = repo["root"]
    staged = _git(root, "diff", "--cached", "--no-color", "--no-ext-diff") or b""
    unstaged = _git(root, "diff", "--no-color", "--no-ext-diff") or b""
    return (staged + b"\n" + unstaged).decode("utf-8", "replace")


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
        v = parse_body(body, {"requirement", "scope", "exclusions", "files"}, {"requirement"})
        requirement = text_field(v["requirement"], "requirement", allow_empty=False)
        scope = text_field(v.get("scope", ""), "scope")
        exclusions = text_field(v.get("exclusions", ""), "exclusions")
        root, repo = project_root(cwd)
        reviewed = {"git_available": repo["available"], "commit": repo.get("head"),
                    "changes_sha256": repo.get("changes_sha256") if repo["available"] else None,
                    "dirty": repo.get("dirty") if repo["available"] else None,
                    "files": file_hashes(root, v.get("files", []))}
        if not repo["available"]:
            reviewed["git_reason"] = repo["reason"]
        ev = {"schema": SCHEMA, "action": "seal", "requirement": requirement, "scope": scope,
              "exclusions": exclusions, "reviewed": reviewed,
              "fingerprints": _fingerprints(requirement, scope, exclusions, reviewed),
              "host_outcome": "FINISHED", "human_approval": {"state": "pending", "by": None},
              "stale": {"stale": False, "reasons": []}, "inference": False}
        return "FINISHED", "Evidence sealed. Host outcome and human approval are recorded separately.", ev

    if action not in ACTIONS:
        raise EvidenceHold("Unknown evidence action.")
    allowed = {"status": {"seal", "requirement"}, "approve": {"seal", "decision", "note"},
               "checkwash": {"seal"}, "offscript": {"seal", "path", "record"},
               "export": {"seal", "pull_request"}}[action]
    required = {"approve": {"decision"}}.get(action, set())
    v = parse_body(body.strip() or "{}", allowed, required)
    seal = find_seal(history, v.get("seal"))
    seal_ev, seal_run = seal["evidence"], seal["run"]
    requirement = text_field(v["requirement"], "requirement") if action == "status" and "requirement" in v else None
    stale = staleness(seal_ev, cwd, requirement)
    base = {"schema": SCHEMA, "action": action, "seal": seal_run,
            "fingerprints": dict(seal_ev["fingerprints"]), "reviewed": seal_ev["reviewed"],
            "host_outcome": seal_ev["host_outcome"], "human_approval": _approval_state(history, seal_run),
            "stale": stale, "inference": False}

    if action == "status":
        return "FINISHED", ("Evidence is stale: " + "; ".join(stale["reasons"]) + "." if stale["stale"]
                            else "Evidence matches the current project state."), base

    if action == "approve":
        decision = v["decision"]
        if decision not in ("approved", "rejected"):
            raise EvidenceHold("decision must be approved or rejected.")
        note = text_field(v.get("note", ""), "note", limit=4000)
        if decision == "approved" and stale["stale"]:
            return "HOLD", ("Approval refused: the sealed evidence is stale (" + "; ".join(stale["reasons"])
                            + "). Seal the current state again before approving."), base
        base["human_approval"] = {"state": decision, "by": "operator", "note": note,
                                  "stale_at_decision": stale["stale"]}
        return "FINISHED", "Human decision recorded: " + decision + ". The host outcome is unchanged.", base

    if action == "checkwash":
        diff = working_diff(cwd)
        root, repo = project_root(cwd)
        sources = {}
        names = [i["path"] for i in seal_ev["reviewed"].get("files", [])] + [p for p, _, _ in parse_diff(diff)]
        for name in names:
            if name in sources or not is_test_file(name) or root is None:
                continue
            try:
                sources[name] = safe_relative(root, name).read_text("utf-8", "replace")
            except (EvidenceHold, OSError):
                pass
        result = checkwash(diff, sources)
        result["commit"] = repo.get("head")
        result["changes_sha256"] = repo.get("changes_sha256") if repo["available"] else None
        base["checkwash"] = result
        n = result["finding_count"]
        return "FINISHED", ("CheckWash found " + str(n) + " test-integrity smell(s) to review." if n
                            else "CheckWash found no test-integrity smells."), base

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
        base["offscript"] = {**record, "stale": bool(reasons), "stale_reasons": reasons, "bound_commit": sealed_commit}
        return "FINISHED", ("OffScript acceptance evidence recorded: " + record["result"]
                            + (" (stale)." if reasons else ".")), base

    # export
    pr = v.get("pull_request")
    if pr is not None and (type(pr) is not int or not 0 < pr < 10_000_000):
        raise EvidenceHold("pull_request must be a positive number.")
    approval = base["human_approval"]
    check = latest_for(history, seal_run, "checkwash")
    off = latest_for(history, seal_run, "offscript")
    commit = seal_ev["reviewed"].get("commit")
    current_head = repository(cwd).get("head")
    lines = ["# Delivery Guard verification summary", "",
             "- Commit: " + ("`" + commit + "`" if commit else "not available (no Git repository)")]
    if pr is not None:
        lines.append("- Pull request: #" + str(pr))
    lines += ["- Seal run: `" + seal_run + "`", "", "## Fingerprints (SHA-256)", "", "| Item | SHA-256 |",
              "| --- | --- |"]
    for key in ("seal", "requirement", "reviewed_content", "scope", "exclusions"):
        lines.append("| " + key.replace("_", " ") + " | `" + seal_ev["fingerprints"][key] + "` |")
    for item in seal_ev["reviewed"].get("files", []):
        lines.append("| file `" + md(item["path"]) + "` | `" + item["sha256"] + "` |")
    lines += ["", "## Requirement", "", "> " + md(seal_ev["requirement"])]
    if seal_ev.get("scope"):
        lines += ["", "**Scope:** " + md(seal_ev["scope"])]
    if seal_ev.get("exclusions"):
        lines += ["", "**Exclusions:** " + md(seal_ev["exclusions"])]
    approval_changed = approval["state"] != "pending" and stale["stale"] and not approval.get("stale_at_decision")
    lines += ["", "## Outcome", "",
              "- Host outcome (automated): **" + md(seal_ev["host_outcome"]) + "**",
              "- Human approval: **" + md(approval["state"]) + "**"
              + (" (note: " + md(approval.get("note", "")) + ")" if approval.get("note") else "")
              + (" (recorded before the evidence became stale)" if approval_changed else ""),
              "- Evidence stale: **" + ("yes" if stale["stale"] else "no") + "**"
              + (" (" + md("; ".join(stale["reasons"])) + ")" if stale["stale"] else "")]
    if check:
        cw = check["checkwash"]
        same = not stale["stale"] and cw.get("commit") == current_head
        lines += ["", "## CheckWash test-integrity check (local, deterministic)", "",
                  "- Result: **" + cw["result"] + "**, " + str(cw["finding_count"]) + " finding(s)"
                  + ("" if same else " (recorded on another state; re-run before relying on it)")]
        for f in cw["findings"][:50]:
            lines.append("  - `" + md(f["path"]) + "`: " + md(f["kind"]) + ", " + md(f["detail"]))
    if off:
        o = off["offscript"]
        o_stale = o["stale"] or stale["stale"] or bool(current_head and o["commit"] != current_head)
        lines += ["", "## OffScript independent acceptance evidence", "",
                  "- Result: **" + o["result"] + "**, bound to commit `" + o["commit"] + "`"
                  + (" (stale)" if o_stale else ""),
                  "- Record SHA-256: `" + o["record_sha256"] + "`"]
        if o.get("artifact_sha256"):
            lines.append("- Artifact SHA-256: `" + o["artifact_sha256"] + "`")
        if o.get("summary"):
            lines.append("- Summary: " + md(o["summary"]))
    lines += ["", "---", "",
              "Host outcomes are automated results, not acceptance. Acceptance is a human decision. "
              "Generated locally by Delivery Guard; secrets and local paths are removed.", ""]
    content = "\n".join(lines)
    folder = Path(directory) / EXPORT_DIR
    folder.mkdir(parents=True, exist_ok=True)
    name = "delivery-guard-" + (commit or "nocommit")[:12] + "-" + seal_run[:8] + ".md"
    (folder / name).write_text(content, encoding="utf-8", newline="\n")
    base["export"] = {"file": EXPORT_DIR + "/" + name, "sha256": sha256(content.encode("utf-8")),
                      "commit": commit, "pull_request": pr,
                      "target": "pull_request" if pr is not None else "local_fallback", "markdown": content}
    return "FINISHED", ("Sanitized Markdown summary written to the conversation folder"
                        + (", bound to commit " + commit[:12] if commit else "")
                        + (" for pull request #" + str(pr) + "." if pr is not None
                           else " (local commit-pinned fallback).")), base
