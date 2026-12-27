# SPDX-FileCopyrightText: 2026 ADADP AI LTD
# SPDX-License-Identifier: MIT
"""Checks the packaged Delivery Guard evidence commands and the Evidence drawer files on an installed Freehand DG.

Usage: python check-packaged-evidence.py <base url> <token> <project folder> <expected version>
Starts nothing itself: the caller runs the installed freehand.exe web server and passes its address and token.
"""
import sys
sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
sys.stderr.reconfigure(encoding="utf-8", errors="backslashreplace")
import hashlib
import json
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

base, token, project, version = sys.argv[1:5]
project = Path(project)
CMD = "/adadp-delivery-guard DG/1 evidence="
checks = []


def call(path, body=None, origin=True):
    headers = {"Authorization": "Bearer " + token}
    if body is not None:
        headers["Content-Type"] = "application/json"
    if origin and body is not None:
        headers.update({"Origin": base, "Sec-Fetch-Site": "same-origin"})
    req = urllib.request.Request(base + path, data=None if body is None else json.dumps(body).encode(),
                                 headers=headers, method="GET" if body is None else "POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return resp.status, resp.read()
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read()


def get_text(path):
    req = urllib.request.Request(base + path, headers={"Authorization": "Bearer " + token})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode("utf-8")


def ok(name, condition, detail=""):
    checks.append((name, bool(condition)))
    print(("PASS " if condition else "FAIL ") + name + ((" - " + str(detail)) if detail else ""), flush=True)


def receipts(sid):
    return sid


status, raw = call("/api/trust", {"cwd": str(project), "trusted": True})
status, raw = call("/api/sessions", {"cwd": str(project)})
sid = json.loads(raw)["id"]


def command(text):
    status, raw = call("/api/sessions/" + sid + "/message", {"text": text, "dg_composer": text})
    if status != 200:
        raise SystemExit("command failed: " + str(status) + " " + raw.decode("utf-8", "replace"))


def last_receipt():
    # receipts are journaled in the conversation folder under FREEHAND_HOME
    import os
    home = Path(os.environ["FREEHAND_HOME"])
    found = list(home.rglob(sid + "/log/journal.jsonl"))
    if not found:
        raise SystemExit("journal not found for " + sid)
    got = None
    for line in found[0].read_text("utf-8").splitlines():
        e = json.loads(line)
        if e.get("kind") == "delivery_guard_receipt":
            got = e["receipt"]
    return got


# packaged evidence commands
command(CMD + "seal\n" + json.dumps({"requirement": "Keep 0042 distinct from 42.", "files": ["tests/test_ids.py"]}))
seal = last_receipt()
ev = seal.get("evidence", {})
ok("evidence=seal without a review is a state capture (CAPTURED)",
   seal["outcome"] == "FINISHED" and ev.get("kind") == "state_capture" and ev.get("host_outcome") == "CAPTURED", seal.get("reason"))
command(CMD + "checkwash")
cw = last_receipt().get("evidence", {}).get("checkwash", {})
ok("evidence=checkwash runs the local test-integrity checks (experimental)",
   cw.get("label") == "local test-integrity checks (experimental)" and cw.get("result") in ("NO_FINDINGS", "FINDINGS"), cw)
(project / "tests" / "test_ids.py").write_text("from ids import fmt\n\ndef test_ids():\n    assert fmt(42) == '42'\n", encoding="utf-8")
command(CMD + "checkwash")
cw = last_receipt().get("evidence", {}).get("checkwash", {})
ok("expected-value change 0042 -> 42 is flagged", "expected_value_changed" in {f["kind"] for f in cw.get("findings", [])}, cw.get("findings"))
command(CMD + "status")
st = last_receipt().get("evidence", {})
ok("evidence=status marks the changed test file stale", st.get("stale", {}).get("stale") is True, st.get("stale"))
command(CMD + "approve\n" + json.dumps({"decision": "approved"}))
ok("approval of stale evidence is refused", last_receipt()["outcome"] == "HOLD")
command(CMD + "seal\n" + json.dumps({"requirement": "Keep 0042 distinct from 42.", "files": ["tests/test_ids.py"]}))
command(CMD + "export\n" + json.dumps({"preview": True}))
prev = last_receipt().get("evidence", {}).get("export", {})
ok("evidence=export preview is a local PR-ready report", prev.get("preview") is True and prev.get("label") == "local PR-ready report", prev)

# the Evidence drawer endpoint
status, raw = call("/api/delivery-evidence", {"session": sid, "action": "status", "body": {}})
got = json.loads(raw) if raw else {}
ok("Evidence drawer endpoint answers status", status == 200 and got.get("receipt", {}).get("outcome") == "FINISHED", status)
status, raw = call("/api/delivery-evidence", {"session": sid, "action": "export", "body": {"preview": True}})
got = json.loads(raw) if raw else {}
ok("Evidence drawer export preview returns the report", status == 200 and "local PR-ready report" in got.get("markdown", ""), status)
status, _ = call("/api/delivery-evidence", {"session": sid, "action": "status", "body": {}}, origin=False)
ok("Evidence drawer endpoint refuses requests outside the app window", status == 409, status)

# packaged UI files, English and Hebrew
index = get_text("/")
ok("packaged page loads the Evidence drawer", "evidence-drawer.js" in index and "evidence-drawer.css" in index)
drawer = get_text("/evidence-drawer.js")
for s in ("Delivery evidence", "View evidence", "Fingerprints & scope details", "Not approval",
          "Local test-integrity checks (experimental)", "Optional operator-supplied record; provenance is not independently verified.",
          "Record approval", "Preview local PR-ready report", "no GitHub write"):
    ok("drawer script has: " + s, s.lower() in drawer.lower())
he = get_text("/i18n-he.js")
for s in ("ראיות למסירה", "טביעות ופרטי היקף", "בדיקות מקומיות לשלמות הבדיקות (ניסיוני)", "דוח מקומי מוכן ל־PR"):
    ok("Hebrew strings have: " + s, s in he)
tag = get_text("/welcome-tagline-he.svg")
ok("Hebrew welcome tagline is the tightened text",
   'aria-label="תנו לסוכני ה\u05beAI שלכם יד חופשית. המילה האחרונה היא שלכם."' in tag)
en = get_text("/welcome-tagline.svg")
ok("English welcome tagline is unchanged", "Give your AI agents a free hand. Keep the final say." in en)
ok("English approved tagline artwork", hashlib.sha256(en.replace("\r\n", "\n").encode()).hexdigest() ==
   "c2cf0d2b5c51051cbfa100cbc296a29b1a9768d9232376816df5b749e85474bf")
ok("Hebrew approved tagline artwork", hashlib.sha256(tag.replace("\r\n", "\n").encode()).hexdigest() ==
   "6a60cbed325799a86e0b5f53e297f8f841da17de2e84163b8ca40774345a40f8")

failed = [n for n, c in checks if not c]
print("Packaged evidence checks: " + str(len(checks) - len(failed)) + " passed, " + str(len(failed)) + " failed")
sys.exit(1 if failed else 0)
