"""Settings -> GitHub: the GitHub CLI (gh) and Git for Windows, signing in with gh, and GitHub's MCP server
(unofficial Windows port).

Everything runs gh itself; Freehand never sees or keeps the GitHub password, and keeps no GitHub token: gh keeps its
own (in the Windows Credential Manager on Windows), and GitHub's MCP server is given `${gh:token}`, which mcp.expand
asks gh for each time the server is called. Every command starts hidden (no console window) and only when the
person clicks for it; an installation asks first, in the page.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any

from freehand import jobs, session
from freehand.runtime import oscompat

HOST = "github.com"
MCP_NAME = "github"
MCP_URL = "https://api.githubcopilot.com/mcp/"
MCP_SPEC = {"url": MCP_URL, "headers": {"Authorization": "Bearer ${gh:token}"}, "managed": "github"}
WINGET_GH = ["winget", "install", "--id", "GitHub.cli", "-e", "--source", "winget",
             "--accept-source-agreements", "--accept-package-agreements", "--disable-interactivity"]
WINGET_GIT = ["winget", "install", "--id", "Git.Git", "-e", "--source", "winget",
              "--accept-source-agreements", "--accept-package-agreements", "--disable-interactivity"]
DEVICE_URL = "https://github.com/login/device"
_CODE = re.compile(r"one-time code:\s*([A-Z0-9]{4}-[A-Z0-9]{4})")


def find_gh() -> str | None:
    """gh on PATH, else where winget and the MSI put it (a fresh install is not on this process's PATH yet)."""
    found = shutil.which("gh")
    if found:
        return found
    if oscompat.WINDOWS:
        for base in (os.environ.get("ProgramFiles"), os.environ.get("ProgramW6432"),
                     os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs")):
            if base and Path(base, "GitHub CLI", "gh.exe").is_file():
                return str(Path(base, "GitHub CLI", "gh.exe"))
        links = Path(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "WinGet", "Links", "gh.exe")
        if os.environ.get("LOCALAPPDATA") and links.exists():
            return str(links)
    return None


def _run(argv: list[str], timeout: float = 20) -> subprocess.CompletedProcess[str]:
    return subprocess.run(argv, capture_output=True, text=True, encoding="utf-8", errors="replace",
                          stdin=subprocess.DEVNULL, timeout=timeout, **oscompat.hidden())


def _version(argv: list[str]) -> str:
    try:
        done = _run(argv, 10)
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return (done.stdout or done.stderr).strip().splitlines()[0] if (done.stdout or done.stderr).strip() else ""


def account(gh: str | None = None) -> dict[str, Any]:
    """Who gh is signed in as on github.com: {"signed_in", "user", "protocol", "detail"}."""
    gh = gh or find_gh()
    if not gh:
        return {"signed_in": False, "user": "", "protocol": "", "detail": "The GitHub CLI is not installed."}
    try:
        done = _run([gh, "auth", "status", "--hostname", HOST], 20)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"signed_in": False, "user": "", "protocol": "", "detail": str(exc)}
    return parse_status(done.stdout + "\n" + done.stderr, done.returncode)


def parse_status(text: str, code: int) -> dict[str, Any]:
    """`gh auth status` in words: the active account, and the Git protocol gh set up."""
    blocks = re.split(r"\n(?=\s*[✓X!]\s|\s*- Logged in|\s*✓)", text)
    user, protocol, active_user = "", "", ""
    for block in blocks:
        m = re.search(r"Logged in to \S+ (?:account|as) (\S+)", block)
        if not m:
            continue
        name = m.group(1).strip("()")
        user = user or name
        if re.search(r"Active account:\s*true", block):
            active_user = name
        p = re.search(r"Git operations protocol:\s*(\w+)", block)
        if p and (not protocol or active_user == name):
            protocol = p.group(1)
    user = active_user or user
    signed = bool(user) and code == 0
    detail = "" if signed else (text.strip().splitlines() or ["Not signed in."])[-1][:300]
    return {"signed_in": signed, "user": user if signed else "", "protocol": protocol if signed else "",
            "detail": detail}


def token() -> str:
    """gh's token for github.com, asked for when GitHub's MCP server is called; never written anywhere."""
    gh = find_gh()
    if not gh:
        return ""
    try:
        done = _run([gh, "auth", "token", "--hostname", HOST], 20)
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return done.stdout.strip() if done.returncode == 0 else ""


def status() -> dict[str, Any]:
    """What Settings -> GitHub shows."""
    gh = find_gh()
    try:
        git_bash: str | None = oscompat.bash_path() if oscompat.WINDOWS else shutil.which("bash")
    except oscompat.BashNotFound:
        git_bash = None
    git = shutil.which("git")
    servers = session.read_settings().get("mcp_servers")
    mcp_on = isinstance(servers, dict) and isinstance(servers.get(MCP_NAME), dict) \
        and servers[MCP_NAME].get("url") == MCP_URL
    login = jobs.running("github-login")
    install = jobs.running("github-install")
    return {"windows": oscompat.WINDOWS, "winget": bool(shutil.which("winget")),
            "gh": {"path": gh, "version": _version([gh, "--version"]) if gh else ""},
            "git": {"path": git, "version": _version([git, "--version"]) if git else "", "bash": git_bash},
            "account": account(gh), "mcp": {"enabled": mcp_on, "name": MCP_NAME, "url": MCP_URL,
                                             "taken": isinstance(servers, dict) and MCP_NAME in servers and not mcp_on},
            "jobs": {"login": login.id if login else None, "install": install.id if install else None}}


def install(what: str = "gh") -> jobs.Job:
    """winget install of the GitHub CLI (or Git for Windows), hidden, its progress in the page."""
    if not oscompat.WINDOWS:
        raise ValueError("Installing with winget is for Windows. Install gh from https://cli.github.com/.")
    if not shutil.which("winget"):
        raise ValueError("winget (App Installer) was not found. Install gh from https://cli.github.com/ instead.")
    if jobs.running("github-install"):
        raise ValueError("An installation is already running.")
    return jobs.run_command("github-install", WINGET_GIT if what == "git" else WINGET_GH, timeout=1200)


def login() -> jobs.Job:
    """`gh auth login --web`: the one-time code it prints goes to the page, which shows it and opens the browser."""
    gh = find_gh()
    if not gh:
        raise ValueError("Install the GitHub CLI first.")
    running = jobs.running("github-login")
    if running:
        return running

    def seen(job: jobs.Job, line: str) -> None:
        m = _CODE.search(line)
        if m and not job.extra.get("code"):
            job.extra.update({"code": m.group(1), "url": DEVICE_URL})
            try:                                          # "Press Enter to open github.com in your browser..."
                if job.proc and job.proc.stdin:
                    job.proc.stdin.write(b"\n")
                    job.proc.stdin.flush()
            except OSError:
                pass
    return jobs.run_command("github-login", [gh, "auth", "login", "--hostname", HOST, "--web",
                                             "--git-protocol", "https", "--skip-ssh-key"],
                            env={"GH_NO_UPDATE_NOTIFIER": "1"}, on_line=seen, timeout=900)


def logout(user: str = "") -> dict[str, Any]:
    gh = find_gh()
    if not gh:
        raise ValueError("The GitHub CLI is not installed.")
    argv = [gh, "auth", "logout", "--hostname", HOST] + (["--user", user] if user else [])
    done = _run(argv, 30)
    if done.returncode != 0:
        raise ValueError((done.stderr or done.stdout).strip()[:500] or "gh auth logout failed.")
    return account(gh)


def setup_git() -> dict[str, Any]:
    gh = find_gh()
    if not gh:
        raise ValueError("The GitHub CLI is not installed.")
    done = _run([gh, "auth", "setup-git", "--hostname", HOST], 30)
    if done.returncode != 0:
        raise ValueError((done.stderr or done.stdout).strip()[:500] or "gh auth setup-git failed.")
    return {"ok": True, "detail": "Git now asks gh for GitHub credentials (git credential helper)."}


def set_mcp(enabled: bool) -> dict[str, Any]:
    """Add or remove GitHub's MCP server. Its token is `${gh:token}`: resolved from gh when it is called."""
    with session._settings_lock():
        settings = session.read_settings()
        servers = settings.get("mcp_servers") if isinstance(settings.get("mcp_servers"), dict) else {}
        servers = dict(servers)
        current = servers.get(MCP_NAME)
        if enabled:
            if isinstance(current, dict) and current.get("url") != MCP_URL:
                raise ValueError(f"There is another MCP server named {MCP_NAME}; remove it first.")
            servers[MCP_NAME] = dict(MCP_SPEC)
        elif isinstance(current, dict) and current.get("url") == MCP_URL:
            servers.pop(MCP_NAME)
        settings["mcp_servers"] = servers
        session.write_settings(settings)
    return {"enabled": enabled}
