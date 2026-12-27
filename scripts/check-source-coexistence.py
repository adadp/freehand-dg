# SPDX-FileCopyrightText: 2026 ADADP AI LTD
# SPDX-License-Identifier: MIT
"""Offline source-level coexistence check. Never install or inspect an existing profile.

Run with the verified Windows Python environment:
  python scripts/check-source-coexistence.py OFFICIAL_SRC DG_SRC NEW_SCRATCH_DIR

Both source roots must contain freehand/__main__.py. NEW_SCRATCH_DIR must not exist.
Creates synthetic profiles only. No real credentials, model sends, or external services.
The three scenarios exercise both edition orderings and a separate explicit-home override.
This proves source backend behavior, not installed shortcut/EXE or installer preservation.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import urllib.error
import urllib.request
from urllib.parse import urlsplit

WORKER = """from pathlib import Path
import json, freehand
from freehand.runtime import auth
from freehand import daemon
state=daemon.ensure(Path.cwd())
print(json.dumps({"source":str(Path(freehand.__file__).resolve()),"home":str(auth.home()),
                  "reused":state["reused"],"state":daemon.read_state()}))
"""
ENV_KEYS = {"SYSTEMROOT", "WINDIR", "PATH", "COMSPEC", "PATHEXT", "PROGRAMFILES",
            "PROGRAMFILES(X86)", "PROGRAMW6432", "SYSTEMDRIVE", "NUMBER_OF_PROCESSORS",
            "PROCESSOR_ARCHITECTURE"}


def call(state, endpoint, body=None):
    url = urlsplit(state["url"])
    assert url.scheme == "http" and url.hostname == "127.0.0.1" and url.port
    base = f"http://127.0.0.1:{url.port}"
    headers = {"Authorization": "Bearer " + state["token"], "Origin": base,
               "Sec-Fetch-Site": "same-origin", "Content-Type": "application/json"}
    request = urllib.request.Request(base + endpoint,
                                    data=None if body is None else json.dumps(body).encode(),
                                    headers=headers, method="GET" if body is None else "POST")
    # No environment/system proxy; these locally generated credentials must stay on loopback.
    with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(request, timeout=15) as response:
        return json.loads(response.read() or b"{}")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def scenario(root, sources, order, override=False):
    root.mkdir()
    profile = root / "profile"
    profile.mkdir()
    project = root / "project"
    project.mkdir()
    temp = root / "temp"
    temp.mkdir()
    homes = {"official": profile / ".freehand", "dg": profile / ".freehand-dg"}
    if override:
        homes = {edition: root / ("custom-" + edition) for edition in homes}
    states, identities, observed = {}, {}, {}
    for edition, home in homes.items():
        home.mkdir()
        (home / "config.json").write_text(json.dumps({"model_catalog_url": None, "update_check": False}),
                                          encoding="utf-8")
        (home / "synthetic-marker.txt").write_text("coexistence: " + edition, encoding="utf-8")
    original = {edition: digest(home / "synthetic-marker.txt") for edition, home in homes.items()}

    def launch(edition):
        env = {k: v for k, v in os.environ.items() if k.upper() in ENV_KEYS}
        env.update(USERPROFILE=str(profile), HOME=str(profile), LOCALAPPDATA=str(root / "local"),
                   APPDATA=str(root / "roaming"), TEMP=str(temp), TMP=str(temp),
                   PYTHONPATH=str(sources[edition]), PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1",
                   FREEHAND_NO_UPDATE_CHECK="1", FREEHAND_MCP_AUTOLOGIN="0",
                   FREEHAND_WEB_IDLE_S="90")
        if override:
            env["FREEHAND_HOME"] = str(homes[edition])
        process = subprocess.run([sys.executable, "-c", WORKER], cwd=project, env=env,
                                 capture_output=True, timeout=60, encoding="utf-8",
                                 creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
        if process.returncode:
            raise RuntimeError(f"{edition} source launch failed ({process.returncode}); no raw output exported")
        output = json.loads(process.stdout)
        states[edition] = output["state"]
        assert Path(output["source"]).is_relative_to(sources[edition])
        assert Path(output["home"]) == homes[edition]
        return output["reused"]

    def stop(edition):
        state = states[edition]
        try:
            call(state, "/api/shutdown", {})
        except (OSError, ValueError):
            # A clean shutdown can close the connection before the response has arrived.
            pass
        deadline = time.monotonic() + 15
        while (homes[edition] / "web.json").exists() and time.monotonic() < deadline:
            time.sleep(0.2)
        assert not (homes[edition] / "web.json").exists(), f"{edition} shutdown did not finish"
        states.pop(edition)

    def check(edition):
        state = states[edition]
        sid = identities[edition]
        other = "dg" if edition == "official" else "official"
        info = call(state, "/api/sessions/" + sid)
        assert "Synthetic " + edition in json.dumps(info)
        data = call(state, "/api/workbench/state")
        assert json.loads(data["freehand.drafts"]) == {sid: "draft " + edition}
        assert data["theme"] == ("light" if edition == "official" else "omarchy")
        if other in identities:
            try:
                call(state, "/api/sessions/" + identities[other])
            except urllib.error.HTTPError as error:
                assert error.code == 404
            else:
                raise AssertionError("another edition's session was accessible")
        assert digest(homes[edition] / "synthetic-marker.txt") == original[edition]

    try:
        for edition in order:
            assert not launch(edition)
            assert not call(states[edition], "/api/ping")["busy"]
            # Explicit no-project avoids any snapshot or project-trust side effects.
            sid = call(states[edition], "/api/sessions",
                       {"no_project": True})["id"]
            call(states[edition], "/api/sessions/" + sid + "/title", {"title": "Synthetic " + edition})
            identities[edition] = sid
            call(states[edition], "/api/workbench/state", {"changes": {
                "freehand.drafts": {sid: "draft " + edition},
                "theme": "light" if edition == "official" else "omarchy"}})
            # One explicitly local Probe; never issue a message to the official edition.
            if edition == "dg":
                text = "/adadp-delivery-guard DG/1 probe"
                call(states[edition], "/api/sessions/" + sid + "/message",
                     {"text": text, "dg_composer": text})
            check(edition)
        assert states["official"]["pid"] != states["dg"]["pid"]
        assert states["official"]["build"] != states["dg"]["build"]
        assert urlsplit(states["official"]["url"]).port != urlsplit(states["dg"]["url"]).port
        for edition in reversed(order):
            pid = states[edition]["pid"]
            assert launch(edition) and states[edition]["pid"] == pid
            check(edition)
        journal = homes["dg"] / "sessions" / identities["dg"] / "log" / "journal.jsonl"
        receipts = [json.loads(line)["receipt"] for line in journal.read_text(encoding="utf-8").splitlines()
                    if json.loads(line).get("kind") == "delivery_guard_receipt"]
        assert receipts and receipts[-1]["outcome"] == "PROBE" and receipts[-1]["calls_started"] == 0
        before = digest(journal)
        pid = states["dg"]["pid"]
        official_pid = states["official"]["pid"]
        stop("dg")
        assert call(states["official"], "/api/ping")["pid"] == official_pid
        assert not launch("dg") and states["dg"]["pid"] != pid
        for edition in order:
            check(edition)
        assert digest(journal) == before
        assert call(states["official"], "/api/ping")["pid"] == official_pid
        observed = {"order": list(order), "explicit_home_override": override,
                    "distinct_service_and_session": True, "own_drafts_and_themes": True,
                    "other_session_refused": True, "same_edition_reuse": True,
                    "dg_genuine_backend_restart": True, "probe_journal_sha256": before,
                    "probe_journal_preserved": True, "marker_sha256": original}
    finally:
        for edition in tuple(states):
            stop(edition)
    if override:
        assert not (profile / ".freehand").exists()
        assert not (profile / ".freehand-dg").exists()
    return observed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("official_src", type=Path)
    parser.add_argument("dg_src", type=Path)
    parser.add_argument("new_scratch_dir", type=Path)
    args = parser.parse_args()
    sources = {"official": args.official_src.resolve(strict=True),
               "dg": args.dg_src.resolve(strict=True)}
    assert sources["official"] != sources["dg"]
    assert all((src / "freehand" / "__main__.py").is_file() for src in sources.values())
    root = args.new_scratch_dir.resolve()
    root.mkdir(exist_ok=False)
    results = [
        scenario(root / "official-first", sources, ("official", "dg")),
        scenario(root / "dg-first", sources, ("dg", "official")),
        scenario(root / "explicit", sources, ("official", "dg"), override=True),
    ]
    (root / "sanitized-result.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
