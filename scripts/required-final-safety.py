"""Mandatory final safety cases for a fresh private/CI Windows source build.

All v0.2.2 Windows cases must be ordinary passes; native junction and lock analogs replace the earlier two platform skips.
The existing snapshot-admission and two partial-rewind build gates remain separate.
No remote service or provider is required for these cases.
"""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import uuid
import xml.etree.ElementTree as ET


def verify_report(report, expected):
    """Require exact case inventory, ordinary passes, and only explicitly admitted skips."""
    root = ET.parse(report).getroot()
    seen = {}
    for case in root.iter("testcase"):
        name = case.get("classname", "") + "::" + case.get("name", "")
        if name in seen or name not in expected:
            raise ValueError(f"Duplicate or unexpected case: {name}")
        if case.find("failure") is not None or case.find("error") is not None:
            raise ValueError(f"Failed case: {name}")
        skipped = case.find("skipped")
        if skipped is not None:
            allowed = expected[name].get("allowed_skip")
            if not allowed or allowed not in (skipped.get("message") or ""):
                raise ValueError(f"Unapproved skip: {name}")
            seen[name] = "SKIP"
        else:
            seen[name] = "PASS"
    if set(seen) != set(expected):
        raise ValueError(f"Missing required cases: {sorted(set(expected) - set(seen))}")
    return {"pass": sum(x == "PASS" for x in seen.values()),
            "skip": sum(x == "SKIP" for x in seen.values())}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--logs", type=Path, required=True)
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    args.logs.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    for k in list(env):
        if any(v in k.upper() for v in ("API_KEY", "AUTH_TOKEN", "ACCESS_TOKEN", "REFRESH_TOKEN", "GITHUB_TOKEN", "GH_TOKEN")):
            env.pop(k, None)
    env.update(GIT_ALLOW_PROTOCOL="file", GIT_CONFIG_GLOBAL="NUL", GIT_CONFIG_NOSYSTEM="1",
               GIT_TERMINAL_PROMPT="0", FREEHAND_NO_UPDATE_CHECK="1", FREEHAND_MCP_AUTOLOGIN="0",
               HTTP_PROXY="http://127.0.0.1:1", HTTPS_PROXY="http://127.0.0.1:1",
               ALL_PROXY="http://127.0.0.1:1", NO_PROXY="127.0.0.1,localhost")
    if not env.get("FREEHAND_CHROME"):
        for program, relative in (("ProgramFiles", "Google/Chrome/Application/chrome.exe"),
                                  ("ProgramFiles(x86)", "Microsoft/Edge/Application/msedge.exe")):
            if env.get(program) and (browser := Path(env[program]) / relative).is_file():
                env["FREEHAND_CHROME"] = str(browser)
                break
    for group, expected in manifest["groups"].items():
        report = args.logs / f"mandatory-final-{group}-{uuid.uuid4().hex}.xml"
        if report.exists():
            raise RuntimeError("Unexpected preexisting report")
        nodes = [row["node"] for row in expected.values()]
        cli = [sys.executable, "-m", "pytest", "-x", "-q", "-rs", "-p", "no:cacheprovider", "--runxfail",
               "-o", "junit_family=xunit2", f"--junitxml={report}", f"--suite={group}"]
        if group == "browser":
            cli.append("--require-browser")
        start = time.time()
        subprocess.run([*cli, *nodes], check=True, env=env)
        if not report.is_file() or report.stat().st_mtime < start:
            raise RuntimeError(f"Missing or stale report: {report}")
        print(group, verify_report(report, expected), report, flush=True)


if __name__ == "__main__":
    main()
