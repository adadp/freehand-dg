"""The unofficial Windows port's settings additions: Settings -> GitHub, the MCP installer (MCP Registry or GitHub
repository), the skill installer, the secret store, the model picker's duplicate groups and the dropdown colours.

Network services are faked: the MCP Registry, GitHub's archives and raw files, and MCP servers (in-process)."""
from __future__ import annotations

import io
import json
import os
import queue
import stat
import sys
import threading
import time
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

from freehand import jobs, mcp, mcp_install, secretstore, session, skill_install
from freehand.runtime import auth

ROOT = Path(__file__).resolve().parents[1]
# The skill archive is tests/fixtures/android-kotlin-skill.zip of the port repository (not part of the upstream tree this file
# runs in): Build-FreehandWindows.ps1 points FREEHAND_TEST_SKILL_ZIP at it. Without the variable the test is skipped.
ANDROID_ZIP = Path(os.environ.get("FREEHAND_TEST_SKILL_ZIP", "") or "FREEHAND_TEST_SKILL_ZIP-not-set")


@pytest.fixture(autouse=True)
def file_secrets(monkeypatch):
    monkeypatch.setenv("FREEHAND_SECRET_STORE", "file")
    monkeypatch.setenv("FREEHAND_TEST_FILE_SECRETS", "1")
    mcp_install._cache.clear()


def wait(job: jobs.Job, seconds: float = 60) -> dict:
    end = time.time() + seconds
    while job.state == "running" and time.time() < end:
        time.sleep(0.05)
    return job.view()


# ---- the secret store --------------------------------------------------------------------------------------------- #
def test_secrets_round_trip_in_a_file_only_this_account_reads():
    secretstore.set_secret("MCP_X_TOKEN", "s3cr3t")
    assert secretstore.get_secret("MCP_X_TOKEN") == "s3cr3t"
    assert secretstore.names() == ["MCP_X_TOKEN"]
    path = auth.home() / "secrets.json"
    if sys.platform != "win32":
        assert stat.S_IMODE(path.stat().st_mode) == 0o600
    secretstore.delete_secret("MCP_X_TOKEN")
    assert secretstore.get_secret("MCP_X_TOKEN") is None
    with pytest.raises(secretstore.SecretError):
        secretstore.set_secret("bad name", "x")
    with pytest.raises(secretstore.SecretError):
        secretstore.set_secret("BIG", "x" * 3000)


@pytest.mark.skipif(sys.platform != "win32", reason="the Windows Credential Manager")
def test_secrets_go_to_the_windows_credential_manager(monkeypatch):
    monkeypatch.delenv("FREEHAND_SECRET_STORE")
    assert secretstore.where() == "Windows Credential Manager"
    name = f"FREEHAND_TEST_{os.getpid()}"
    secretstore.set_secret(name, "värde-1")
    try:
        assert secretstore.get_secret(name) == "värde-1"
        assert name in secretstore.names()
        assert not (auth.home() / "secrets.json").exists()
    finally:
        secretstore.delete_secret(name)
    assert secretstore.get_secret(name) is None


def test_config_names_secrets_and_the_gh_token_which_are_read_only_when_a_server_starts(monkeypatch):
    from freehand import github
    secretstore.set_secret("MCP_DOCS_KEY", "k-123")
    monkeypatch.setattr(github, "token", lambda: "gho_abc")
    monkeypatch.setenv("PLAIN", "p")
    assert mcp.expand("Bearer ${secret:MCP_DOCS_KEY}") == "Bearer k-123"
    assert mcp.expand("Bearer ${gh:token}") == "Bearer gho_abc"
    assert mcp.expand("${PLAIN}-${MISSING}") == "p-"
    assert mcp.expand_secrets("--key=${secret:MCP_DOCS_KEY} ${PLAIN}") == "--key=k-123 ${PLAIN}"
    with pytest.raises(mcp.McpError, match="not saved"):
        mcp.expand("${secret:NOPE}")
    monkeypatch.setattr(github, "token", lambda: "")
    with pytest.raises(mcp.McpError, match="GitHub"):
        mcp.expand("${gh:token}")


# ---- the MCP Registry: from server.json to a command --------------------------------------------------------------- #
NPM_SERVER = {
    "name": "com.example/notes", "version": "1.2.0", "description": "Notes.",
    "repository": {"url": "https://github.com/example/notes-mcp", "source": "github"},
    "packages": [
        {"registryType": "npm", "identifier": "notes-mcp", "version": "1.2.0", "transport": {"type": "stdio"},
         "runtimeArguments": [{"type": "positional", "value": "-y"}],
         "packageArguments": [{"type": "positional", "valueHint": "folder", "isRequired": True,
                               "description": "Where the notes are"},
                              {"type": "named", "name": "--mode", "value": "{mode}",
                               "variables": {"mode": {"choices": ["read", "write"], "default": "read"}}}],
         "environmentVariables": [{"name": "NOTES_KEY", "isSecret": True, "isRequired": True,
                                   "description": "API key"},
                                  {"name": "NOTES_LOG", "default": "info"}]},
        {"registryType": "pypi", "identifier": "notes-mcp", "version": "1.2.0", "transport": {"type": "stdio"}},
        {"registryType": "oci", "identifier": "ghcr.io/example/notes:1.2.0", "transport": {"type": "stdio"},
         "runtimeArguments": [{"type": "named", "name": "-e", "value": "TOKEN={token}",
                               "variables": {"token": {"isSecret": True}}}],
         "environmentVariables": [{"name": "NOTES_KEY", "isSecret": True}]},
        {"registryType": "nuget", "identifier": "Notes.Mcp", "transport": {"type": "stdio"}},
        {"registryType": "npm", "identifier": "notes-http", "transport": {"type": "streamable-http",
                                                                          "url": "http://localhost:{port}/mcp"}},
    ],
    "remotes": [
        {"type": "streamable-http", "url": "https://api.githubcopilot.com/mcp/",
         "headers": [{"name": "Authorization", "isSecret": True, "description": "Bearer token"}]},
        {"type": "sse", "url": "https://{tenant}.example.com/sse", "variables": {"tenant": {"description": "Tenant"}},
         "headers": [{"name": "X-Key", "value": "Key {key}", "variables": {"key": {"isSecret": True}}}]},
    ]}


def test_each_package_and_remote_is_a_way_to_add_the_server_with_what_it_needs():
    plans = {p["id"]: p for p in mcp_install.plans(NPM_SERVER)}
    assert [plans[k]["supported"] for k in ("p0", "p1", "p2", "p3", "p4", "r0", "r1")] == \
        [True, True, True, False, False, True, True]
    assert "nuget" in plans["p3"]["why"] and "streamable-http" in plans["p4"]["why"]
    names = [(i["name"], i["required"], i["secret"]) for i in plans["p0"]["inputs"]]
    assert names == [("folder", True, False), ("mode", False, False), ("NOTES_KEY", True, True),
                     ("NOTES_LOG", False, False)]
    assert plans["r0"]["gh_token"] is True and plans["r1"]["transport"] == "sse"


def test_npm_becomes_npx_and_a_secret_is_named_never_written():
    plan = next(p for p in mcp_install.plans(NPM_SERVER) if p["id"] == "p0")
    values = {"p0.pa0": "C:\\Notes", "p0.env.NOTES_KEY": "key-xyz"}
    spec, secrets, shown = mcp_install.build("notes", plan, values)
    assert spec == {"command": "npx", "args": ["-y", "notes-mcp@1.2.0", "C:\\Notes", "--mode", "read"],
                    "env": {"NOTES_KEY": "${secret:MCP_NOTES_NOTES_KEY}", "NOTES_LOG": "info"}}
    assert secrets == {"MCP_NOTES_NOTES_KEY": "key-xyz"}
    assert "key-xyz" not in json.dumps(shown) and "key-xyz" not in json.dumps(spec)
    assert shown[0].startswith("npx -y notes-mcp@1.2.0 ") and shown[0].endswith("Notes\" --mode read")
    with pytest.raises(mcp_install.InstallError, match="folder is needed"):
        mcp_install.build("notes", plan, {"p0.env.NOTES_KEY": "k"})
    with pytest.raises(mcp_install.InstallError, match="one of"):
        mcp_install.build("notes", plan, {**values, "p0.pa1.mode": "delete"})


def test_pypi_becomes_uvx_and_oci_docker_run_and_an_empty_optional_secret_leaves_its_argument_out():
    plans = {p["id"]: p for p in mcp_install.plans(NPM_SERVER)}
    spec, _, _ = mcp_install.build("notes", plans["p1"], {})
    assert spec == {"command": "uvx", "args": ["notes-mcp==1.2.0"]}
    spec, secrets, shown = mcp_install.build("notes", plans["p2"], {"p2.env.NOTES_KEY": "k"})
    assert spec["command"] == "docker" and spec["args"] == ["run", "-i", "--rm", "-e", "NOTES_KEY",
                                                            "ghcr.io/example/notes:1.2.0"]
    assert spec["env"] == {"NOTES_KEY": "${secret:MCP_NOTES_NOTES_KEY}"}
    spec, secrets, _ = mcp_install.build("notes", plans["p2"], {"p2.rt0.token": "t0k"})
    assert spec["args"][:5] == ["run", "-i", "--rm", "-e", "TOKEN=${secret:MCP_NOTES_TOKEN}"]
    assert secrets == {"MCP_NOTES_TOKEN": "t0k"}
    with pytest.raises(mcp_install.InstallError):
        mcp_install.build("notes", plans["p3"], {})


def test_remotes_keep_their_address_headers_and_transport_and_github_can_use_gh():
    plans = {p["id"]: p for p in mcp_install.plans(NPM_SERVER)}
    spec, secrets, shown = mcp_install.build("gh", plans["r0"], {"r0.h.Authorization": "${gh:token}"})
    assert spec == {"url": "https://api.githubcopilot.com/mcp/", "headers": {"Authorization": "${gh:token}"}}
    assert secrets == {}
    spec, secrets, shown = mcp_install.build("t", plans["r1"], {"r1.url.tenant": "acme", "r1.h.X-Key.key": "zz"})
    assert spec == {"url": "https://acme.example.com/sse", "headers": {"X-Key": "Key ${secret:MCP_T_KEY}"},
                    "transport": "sse"}
    assert shown == ["https://acme.example.com/sse", "X-Key: Key ${secret:MCP_T_KEY}"]
    with pytest.raises(mcp_install.InstallError, match="name"):
        mcp_install.build("bad name!", plans["r0"], {})


def test_registry_search_reads_the_v0_list(monkeypatch):
    asked = []

    def fake_get(url, *a, **k):
        asked.append(url)
        return json.dumps({"servers": [{"server": NPM_SERVER, "_meta": {}}], "metadata": {"count": 1}}).encode()
    monkeypatch.setattr(mcp_install, "_get", fake_get)
    found = mcp_install.search("notes")
    assert asked[0].startswith(mcp_install.REGISTRY + "/v0/servers?") and "search=notes" in asked[0]
    assert found[0]["key"] == "com.example/notes@1.2.0"
    assert found[0]["kinds"] == ["npm", "nuget", "oci", "pypi", "remote"]
    info = mcp_install.details(found[0]["key"])
    assert info["name"] == "notes" and info["plans"][0]["prerequisites"][0]["tool"] == "npx"
    assert all("_t" not in p for p in info["plans"])


def test_a_github_repository_is_looked_up_in_the_registry_first(monkeypatch):
    monkeypatch.setattr(mcp_install, "_get", lambda url, *a, **k: json.dumps(
        {"servers": [{"server": NPM_SERVER}, {"server": {**NPM_SERVER, "name": "other/x", "repository": {
            "url": "https://github.com/someone/else"}}}]}).encode())
    found = mcp_install.search("https://github.com/Example/notes-mcp")
    assert [f["name"] for f in found] == ["com.example/notes"] and not found[0]["guessed"]


def test_a_repository_the_registry_does_not_know_is_guessed_from_its_files():
    files = {"package.json": json.dumps({"name": "x-mcp", "bin": {"x-mcp": "index.js"}}),
             "pyproject.toml": '[project]\nname = "x-mcp"\n[project.scripts]\nx-mcp-server = "x:main"\n'}
    guess = mcp_install.guess_from_repo("o", "x", fetch=files.get, published=lambda url: False)
    plans = mcp_install.plans(guess)
    npm, _, _ = mcp_install.build("x", plans[0], {})
    uvx, _, _ = mcp_install.build("x", plans[1], {})
    assert npm == {"command": "npx", "args": ["-y", "github:o/x"]}
    assert uvx == {"command": "uvx", "args": ["--from", "git+https://github.com/o/x", "x-mcp-server"]}
    assert guess["guessed"] and "Guessed" in guess["description"]
    readme = mcp_install.guess_from_repo("o", "y", fetch={"README.md": "Run it:\n\n    uvx y-mcp --flag\n"}.get,
                                         published=lambda url: False)
    assert mcp_install.build("y", mcp_install.plans(readme)[0], {})[0] == {"command": "uvx", "args": ["y-mcp"]}
    published = mcp_install.guess_from_repo("o", "x", fetch=files.get, published=lambda url: True)
    assert mcp_install.build("x", mcp_install.plans(published)[0], {})[0]["args"] == ["-y", "x-mcp"]


# fake MCP servers: streamable HTTP (JSON answers) and the older HTTP+SSE transport
def _answer(m: dict) -> dict | None:
    if m.get("method") == "initialize":
        return {"jsonrpc": "2.0", "id": m["id"], "result": {"protocolVersion": m["params"]["protocolVersion"],
                "capabilities": {"tools": {}}, "serverInfo": {"name": "fake", "version": "1"}}}
    if m.get("method") == "tools/list":
        return {"jsonrpc": "2.0", "id": m["id"], "result": {"tools": [{"name": "lookup"}, {"name": "save"}]}}
    return None


@pytest.fixture()
def http_server():
    seen = []

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_POST(self):
            seen.append(dict(self.headers))
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            reply = _answer(body)
            data = json.dumps(reply).encode() if reply else b""
            self.send_response(200 if reply else 202)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{httpd.server_address[1]}/mcp", seen
    httpd.shutdown()
    httpd.server_close()


@pytest.fixture()
def sse_server():
    outbox: queue.Queue = queue.Queue()

    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *a):
            pass

        def do_GET(self):
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.end_headers()
            self.wfile.write(b"event: endpoint\ndata: /messages?session=1\n\n")
            self.wfile.flush()
            while True:
                item = outbox.get()
                if item is None:
                    return
                self.wfile.write(b"event: message\ndata: " + json.dumps(item).encode() + b"\n\n")
                self.wfile.flush()

        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            self.send_response(202)
            self.send_header("Content-Length", "0")
            self.end_headers()
            reply = _answer(body)
            if reply:
                outbox.put(reply)
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{httpd.server_address[1]}/sse"
    outbox.put(None)
    httpd.shutdown()
    httpd.server_close()



def test_an_sse_server_is_reached(sse_server):
    with mcp.Client("old", {"url": sse_server, "transport": "sse"}, timeout=10) as client:
        assert [t["name"] for t in client.tools()] == ["lookup", "save"]


def test_installing_saves_the_secret_adds_the_server_and_lists_its_tools(http_server, monkeypatch):
    url, seen = http_server
    server = {"name": "com.example/remote", "version": "2.0.0", "remotes": [
        {"type": "streamable-http", "url": url, "headers": [{"name": "Authorization", "value": "Bearer {key}",
                                                              "variables": {"key": {"isSecret": True}}}]}]}
    mcp_install._cache[mcp_install._key(server)] = server
    key = mcp_install._key(server)
    view = mcp_install.preview(key, "r0", "remote", {"r0.h.Authorization.key": "sk-live-1"})
    assert view["shown"] == [url, "Authorization: Bearer ${secret:MCP_REMOTE_KEY}"] and not view["taken"]
    done = wait(mcp_install.install(key, "r0", "remote", {"r0.h.Authorization.key": "sk-live-1"}))
    assert done["state"] == "done" and done["result"] == {"ok": True, "name": "remote", "tools": ["lookup", "save"]}
    assert seen[0]["Authorization"] == "Bearer sk-live-1"            # resolved when called...
    config = (auth.home() / "config.json").read_text()
    assert "sk-live-1" not in config and "${secret:MCP_REMOTE_KEY}" in config   # ...never written
    spec = session.read_settings()["mcp_servers"]["remote"]
    assert spec["source"] == {"registry": "com.example/remote", "version": "2.0.0"}
    with pytest.raises(mcp_install.InstallError, match="already"):
        mcp_install.install(key, "r0", "remote", {"r0.h.Authorization.key": "x"})
    mcp_install.remove("remote")
    assert "remote" not in session.read_settings()["mcp_servers"]
    assert secretstore.get_secret("MCP_REMOTE_KEY") is None


def test_a_missing_runtime_is_named_before_anything_is_added(monkeypatch):
    mcp_install._cache[mcp_install._key(NPM_SERVER)] = NPM_SERVER
    monkeypatch.setattr(mcp_install.shutil, "which", lambda name, **k: None)
    with pytest.raises(mcp_install.InstallError, match="Node.js is needed"):
        mcp_install.install(mcp_install._key(NPM_SERVER), "p1" if False else "p0", "notes",
                            {"p0.pa0": "x", "p0.env.NOTES_KEY": "k"})
    assert "notes" not in (session.read_settings().get("mcp_servers") or {})


def test_prerequisites_install_with_winget_only_on_windows(monkeypatch):
    with pytest.raises(mcp_install.InstallError):
        mcp_install.install_prerequisite("make")
    if sys.platform != "win32":
        with pytest.raises(mcp_install.InstallError, match="nodejs.org"):
            mcp_install.install_prerequisite("npx")


# ---- background jobs ----------------------------------------------------------------------------------------------- #
def test_a_job_shows_a_command_s_lines_and_how_it_ended():
    job = jobs.run_command("t", [sys.executable, "-c", "import sys; print('one'); print('two\\rthree'); sys.exit(3)"])
    view = wait(job)
    assert view["lines"][1:] == ["one", "two", "three"] and view["state"] == "failed" and "3" in view["error"]
    ok = wait(jobs.run_function("t2", lambda job: {"answer": 42}))
    assert ok["state"] == "done" and ok["result"] == {"answer": 42}


# ---- GitHub -------------------------------------------------------------------------------------------------------- #
def test_gh_auth_status_is_read_for_the_active_account():
    text = ("github.com\n  ✓ Logged in to github.com account octo (keyring)\n  - Active account: false\n"
            "  - Git operations protocol: ssh\n\n  ✓ Logged in to github.com account syba (keyring)\n"
            "  - Active account: true\n  - Git operations protocol: https\n  - Token: gho_****\n")
    assert mcp_install is not None
    from freehand import github
    assert github.parse_status(text, 0) == {"signed_in": True, "user": "syba", "protocol": "https", "detail": ""}
    out = github.parse_status("You are not logged into any GitHub hosts. To log in, run: gh auth login\n", 1)
    assert out["signed_in"] is False and "gh auth login" in out["detail"]


def test_the_github_mcp_server_uses_gh_s_token_and_keeps_none(monkeypatch):
    from freehand import github
    github.set_mcp(True)
    spec = session.read_settings()["mcp_servers"]["github"]
    assert spec == {"url": "https://api.githubcopilot.com/mcp/", "headers": {"Authorization": "Bearer ${gh:token}"},
                    "managed": "github"}
    monkeypatch.setattr(github, "find_gh", lambda: None)
    status = github.status()
    assert status["mcp"]["enabled"] and status["gh"]["path"] is None and not status["account"]["signed_in"]
    github.set_mcp(False)
    assert "github" not in session.read_settings()["mcp_servers"]
    session.save_setting("mcp_servers", {"github": {"command": "mine"}})
    with pytest.raises(ValueError, match="another"):
        github.set_mcp(True)
    github.set_mcp(False)                                  # a server of the person's own is left alone
    assert session.read_settings()["mcp_servers"] == {"github": {"command": "mine"}}


def test_gh_login_reads_the_one_time_code(monkeypatch, tmp_path):
    from freehand import github
    fake = tmp_path / "gh.py"
    fake.write_text("import sys,time\nprint('! First copy your one-time code: AB12-CD34', flush=True)\n"
                    "print('Open this URL to continue in your web browser: https://github.com/login/device', "
                    "flush=True)\nsys.stdin.readline()\nprint('✓ Logged in as syba')\n")
    monkeypatch.setattr(github, "find_gh", lambda: sys.executable)
    real = jobs.run_command
    monkeypatch.setattr(jobs, "run_command", lambda kind, argv, **k: real(kind, [sys.executable, str(fake)], **k))
    view = wait(github.login())
    assert view["code"] == "AB12-CD34" and view["url"] == "https://github.com/login/device"
    assert view["state"] == "done" and "Logged in as syba" in view["lines"][-1]


def test_installing_gh_with_winget_is_for_windows():
    from freehand import github
    if sys.platform != "win32":
        with pytest.raises(ValueError, match="cli.github.com"):
            github.install()


# ---- skills -------------------------------------------------------------------------------------------------------- #
def zip_of(files: dict[str, str], links: tuple[str, ...] = ()) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for name, text in files.items():
            z.writestr(name, text)
        for name in links:
            info = zipfile.ZipInfo(name)
            info.external_attr = (stat.S_IFLNK | 0o777) << 16
            z.writestr(info, "../../etc/passwd")
    return buf.getvalue()


SKILL = "---\nname: {name}\ndescription: {description}\n---\n\nDo it well.\n"


@pytest.mark.skipif(not ANDROID_ZIP.exists(), reason="FREEHAND_TEST_SKILL_ZIP (the Android Kotlin skill archive) is not set")
def test_the_android_kotlin_skill_installs_whole_and_is_found_and_removed_whole():
    got = skill_install.preview("android-kotlin-skill.zip", ANDROID_ZIP.read_bytes())
    [skill] = got["skills"]
    assert skill["name"] == "android-kotlin" and not skill["problems"] and skill["count"] == 8
    assert got["root"] == str(auth.home() / "skills")
    skill_install.install(got["id"], ["android-kotlin"])
    folder = auth.home() / "skills" / "android-kotlin"
    assert (folder / "references" / "gradle-setup.md").is_file() and (folder / "scripts" / "android-env.sh").is_file()
    assert [s["name"] for s in session.skills(auth.home(), project=False)] == ["android-kotlin"]
    from freehand import workbench
    wb = workbench.Workbench.__new__(workbench.Workbench)
    wb.lock = threading.RLock()
    listed = wb.get("skills", {})["items"]
    assert listed[0]["files"] == 8 and listed[0]["folder"] == str(folder)
    with pytest.raises(workbench.WorkbenchError):
        wb.post("skill", {"name": "android-kotlin", "remove": True})              # confirmation first
    wb.post("skill", {"name": "android-kotlin", "remove": True, "confirm": True})
    assert not folder.exists()


def test_a_repository_folder_on_a_branch_with_a_slash_is_read_from_github_s_archive():
    archive = zip_of({"skills-feature-x/README.md": "hi",
                      "skills-feature-x/skills/pdf/SKILL.md": SKILL.format(name="pdf", description="PDFs."),
                      "skills-feature-x/skills/pdf/forms.md": "forms",
                      "skills-feature-x/skills/docx/SKILL.md": SKILL.format(name="docx", description="Word.")})
    asked = []

    def download(url):
        asked.append(url)
        return archive if url.endswith("/zip/feature%2Fx") else None
    got = skill_install.preview("https://github.com/o/skills/tree/feature/x/skills/pdf", download=download)
    assert asked == ["https://codeload.github.com/o/skills/zip/feature",
                     "https://codeload.github.com/o/skills/zip/feature%2Fx"]
    assert [(s["name"], s["folder"], s["count"]) for s in got["skills"]] == [("pdf", "skills/pdf", 2)]
    whole = skill_install.preview("https://github.com/o/skills", download=lambda url: archive)
    assert sorted(s["name"] for s in whole["skills"]) == ["docx", "pdf"]


def test_bad_skills_are_shown_with_what_is_wrong_and_not_installed():
    archive = zip_of({"a/SKILL.md": SKILL.format(name="Bad Name", description="x"),
                      "b/SKILL.md": SKILL.format(name="long", description="d" * 501),
                      "c/SKILL.md": "no front matter",
                      "d/SKILL.md": SKILL.format(name="ok-1", description="Fine.")})
    got = skill_install.preview("x.zip", archive)
    problems = {s["folder"]: s["problems"] for s in got["skills"]}
    assert "lowercase" in problems["a"][0] and "501" in problems["b"][0]
    assert "front matter" in problems["c"][0] and problems["d"] == []
    with pytest.raises(skill_install.SkillError, match="cannot be installed"):
        skill_install.install(got["id"], ["Bad Name"])
    skill_install.install(got["id"], ["ok-1"])
    with pytest.raises(skill_install.SkillError, match="Confirm replacing"):
        skill_install.install(got["id"], ["ok-1"])
    skill_install.install(got["id"], ["ok-1"], replace=True)
    assert (auth.home() / "skills" / "ok-1" / "SKILL.md").is_file()


@pytest.mark.parametrize("name", ["../evil/SKILL.md", "x/../../evil.txt", "/abs/SKILL.md", "C:/x/SKILL.md",
                                  "x\\..\\evil", "x/con.txt"])
def test_an_archive_that_would_write_outside_its_folder_is_refused(name):
    archive = zip_of({"x/SKILL.md": SKILL.format(name="x", description="d"), name: "boom"})
    with pytest.raises(skill_install.SkillError):
        skill_install.preview("evil.zip", archive)
    assert not (auth.home() / "evil").exists() and not (auth.home().parent / "evil.txt").exists()


def test_an_archive_with_a_link_is_refused():
    archive = zip_of({"x/SKILL.md": SKILL.format(name="x", description="d")}, links=("x/passwd",))
    with pytest.raises(skill_install.SkillError, match="link"):
        skill_install.preview("link.zip", archive)


def test_installing_respects_freehand_home(monkeypatch, tmp_path):
    monkeypatch.setenv("FREEHAND_HOME", str(tmp_path / "elsewhere"))
    got = skill_install.preview("x.zip", zip_of({"s/SKILL.md": SKILL.format(name="s", description="d")}))
    skill_install.install(got["id"], ["s"])
    assert (tmp_path / "elsewhere" / "skills" / "s" / "SKILL.md").is_file()


def test_the_settings_api_installs_a_skill_from_an_uploaded_zip():
    import base64
    from freehand import workbench
    blob = zip_of({"s/SKILL.md": SKILL.format(name="s", description="d"), "s/ref.md": "r"})
    got = workbench.windows_extras_post("skill-preview", {"zip_base64": base64.b64encode(blob).decode(),
                                                          "filename": "s.zip"})
    with pytest.raises(workbench.WorkbenchError):
        workbench.windows_extras_post("skill-install", {"id": got["id"], "names": ["s"]})
    workbench.windows_extras_post("skill-install", {"id": got["id"], "names": ["s"], "confirm": True})
    assert (auth.home() / "skills" / "s" / "ref.md").read_text() == "r"


# ---- the model picker: one group per service and credential --------------------------------------------------------- #
def test_an_openai_connection_signed_by_the_chatgpt_sign_in_does_not_repeat_the_chatgpt_group(monkeypatch):
    """Sam's picker: "ChatGPT" (the sign-in, made default) and "OpenAI" (the first connection, auth automatic, no API
    key) listed the same models twice, since automatic falls back to the sign-in on OpenAI's own address."""
    from freehand import connections
    from freehand.runtime import auth as runtime_auth
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setattr(runtime_auth.Store, "has_login", lambda self: True)
    settings = {"provider": "openai-responses", "auth": "chatgpt", "active_connection": "c1", "connections": {
        "current": {"name": "OpenAI", "config": {"provider": "openai-responses"}},
        "c1": {"name": "ChatGPT", "config": {"provider": "openai-responses", "auth": "chatgpt"}},
        "c2": {"name": "Anthropic", "config": {"provider": "anthropic"}}}}
    session.write_settings(settings)
    items = {i["id"]: i for i in connections.overview()["items"]}
    assert items["current"].get("same_as") == "c1"
    assert "same_as" not in items["c2"] and "same_as" not in items["c1"]
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")       # with a key of its own it is a different account: shown
    monkeypatch.setattr(runtime_auth.Store, "has_login", lambda self: False)
    items = {i["id"]: i for i in connections.overview()["items"]}
    assert "same_as" not in items["current"]
    monkeypatch.delenv("OPENAI_API_KEY")
    monkeypatch.setattr(runtime_auth.Store, "has_login", lambda self: True)
    settings["connections"]["current"]["config"]["request_extra"] = {"service_tier": "flex"}
    session.write_settings(settings)
    assert "same_as" not in {i["id"]: i for i in connections.overview()["items"]}["current"]
    settings["connections"]["current"]["config"].pop("request_extra")
    settings["connections"]["current"]["models"] = ["different-model"]
    session.write_settings(settings)
    assert "same_as" not in {i["id"]: i for i in connections.overview()["items"]}["current"]


def test_the_model_picker_leaves_out_groups_that_repeat_the_default_list():
    app = (ROOT / "src" / "freehand" / "web" / "app.js").read_text(encoding="utf-8")
    assert "profile.same_as !== initial.id" in app  # hide only an alias of THIS conversation's connection


# ---- dropdowns ----------------------------------------------------------------------------------------------------- #
def test_dropdown_options_get_the_theme_s_opaque_colours():
    css = (ROOT / "src" / "freehand" / "web" / "app.css").read_text(encoding="utf-8")
    assert "select option, select optgroup { background-color: var(--raised); color: var(--ink); }" in css
    for theme in (':root[data-theme="dark"] {', "@media (prefers-color-scheme: dark)"):
        block = css[css.index(theme):css.index("}", css.index("--raised", css.index(theme)))]
        assert "--raised: #18181c" in block and "--ink: #ededef" in block      # dark list, light text


# ---- the desktop app's start ------------------------------------------------------------------------------------- #
def test_the_server_the_desktop_app_starts_hides_any_console_it_was_given(monkeypatch, tmp_path):
    from freehand import cli, daemon
    from freehand.runtime import oscompat
    hidden = []
    monkeypatch.setattr(oscompat, "hide_own_console", lambda: hidden.append(True) or False)
    monkeypatch.setattr(daemon, "ensure", lambda cwd: {"url": "http://127.0.0.1:1/?token=x"})
    monkeypatch.setattr(oscompat, "bash_path", lambda: "bash")
    assert cli.main(["web", "--background"]) == 0
    assert hidden == [True]


def test_hide_own_console_does_nothing_on_posix():
    from freehand.runtime import oscompat
    if sys.platform != "win32":
        assert oscompat.hide_own_console() is False


def test_the_desktop_app_starts_the_server_without_a_console_and_has_about_under_help():
    main = (ROOT / "desktop" / "main.js").read_text(encoding="utf-8")
    assert "windowsHide: true, detached: true" in main
    help_menu = main[main.index('{ label: t("Help"), submenu: ['):]
    assert 'label: t("About Freehand DG")' in help_menu[:help_menu.index("] },")]
    win = (ROOT / "desktop" / "electron-builder.win.js").read_text(encoding="utf-8")
    assert '"windows/about.js"' in win and "THIRD_PARTY_NOTICES.txt" in win


# ---- Settings -> Skills: Import… and a .zip (win.3) --------------------------------------------------------------- #
def _skills_panel_source() -> str:
    js = (ROOT / "src" / "freehand" / "web" / "workbench.js").read_text(encoding="utf-8")
    start = js.index("const upload = el(\"input\"); upload.type = \"file\";")
    return js[start:js.index("const rows = data.items.map", start)]


def test_import_sends_a_zip_to_the_installer_and_never_names_a_skill_after_an_extension():
    panel = _skills_panel_source()
    assert 'upload.accept = ".md,text/markdown"' in panel                  # the picker offers Markdown
    # a .zip, by name or by its "PK" start, is previewed by the installer
    assert 'const zipMagic = bytes[0] === 0x50 && bytes[1] === 0x4b' in panel
    assert 'if (zipMagic || /\\.zip$/i.test(file.name)) { await previewArchive(file); return; }' in panel
    # anything else that is not UTF-8 text is refused before the editor opens
    assert 'new TextDecoder("utf-8", { fatal: true })' in panel
    assert panel.index("is not a UTF-8 text file") < panel.index("edit(null);")
    # the name: the front matter's, else a slug of the file name without extensions
    assert "name.value = named ? named[1].trim() : slugOf(file.name);" in panel
    assert 'file.name.replace(/\\.md$/i, "")' not in panel


def test_the_skills_empty_state_mentions_install():
    js = (ROOT / "src" / "freehand" / "web" / "workbench.js").read_text(encoding="utf-8")
    assert "No skills yet. Write one, import a SKILL.md, or use Install… for a .zip or a GitHub repository." in js


def test_the_skill_name_slug_drops_extensions_and_lowercases():
    import json
    import shutil
    import subprocess
    node = shutil.which("node")
    if not node:
        pytest.skip("node")
    panel = _skills_panel_source()
    fn = panel[panel.index("const slugOf = "):panel.index("upload.addEventListener")]
    script = fn + "\nconsole.log(JSON.stringify(['android-kotlin-skill.zip', 'Release Notes.MD', 'My Skill_v2.md',"
    script += " 'SKILL.md', '__x.tar.zip', 'Ünïcode skill.md'].map(slugOf)));"
    out = subprocess.run([node, "-e", script], capture_output=True, text=True, check=True).stdout
    assert json.loads(out) == ["android-kotlin-skill", "release-notes", "my-skill_v2", "", "x-tar", "n-code-skill"]


@pytest.mark.skipif(sys.platform != "win32", reason="Windows plaintext policy")
def test_windows_plaintext_store_requires_explicit_test_opt_in(monkeypatch):
    monkeypatch.delenv("FREEHAND_TEST_FILE_SECRETS")
    with pytest.raises(secretstore.SecretError, match="tests only"):
        secretstore.set_secret("TEST_ONLY", "synthetic")
    assert not (auth.home() / "secrets.json").exists()


@pytest.mark.parametrize("names", [("x/CONIN$.txt",), ("x/con .txt",), ("x/COM¹",),
                                    ("x/a~1",), ("x/.git/config",), ("x/a:stream",),
                                    ("x/Readme", "x/README"), ("x/Dir/a", "x/dir/b"),
                                    ("x/file", "x/file/child"), ("x/café", "x/cafe\u0301")])
def test_ambiguous_archive_paths_are_refused(names):
    archive = zip_of({"x/SKILL.md": SKILL.format(name="x", description="d"),
                      **{name: "data" for name in names}})
    with pytest.raises(skill_install.SkillError):
        skill_install.preview("unsafe.zip", archive)


def test_duplicate_archive_entries_are_refused():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("x/SKILL.md", SKILL.format(name="x", description="d"))
        z.writestr("x/file", "first")
        with pytest.warns(UserWarning, match="Duplicate name"):
            z.writestr("x/file", "second")
    with pytest.raises(skill_install.SkillError, match="duplicate"):
        skill_install.preview("duplicate.zip", buf.getvalue())


def test_failed_skill_replacement_restores_original(monkeypatch):
    got = skill_install.preview("x.zip", zip_of({"x/SKILL.md": SKILL.format(name="x", description="d")}))
    skill_install.install(got["id"], ["x"])
    target = auth.home() / "skills" / "x"
    (target / "original.txt").write_text("keep me")
    real_replace = os.replace
    def fail_staging(src, dst):
        if Path(dst) == target and ".old-" not in Path(src).name:
            raise OSError("simulated replacement failure")
        return real_replace(src, dst)
    monkeypatch.setattr(skill_install.os, "replace", fail_staging)
    with pytest.raises(skill_install.SkillError, match="original skill was kept"):
        skill_install.install(got["id"], ["x"], replace=True)
    assert (target / "original.txt").read_text() == "keep me"


def test_mcp_transport_origin_and_tls_policy():
    from freehand import mcp_transport_security as policy
    policy.require_same_origin("https://example.com/mcp", "https://example.com:443/messages")
    for other in ("https://other.example/messages", "http://example.com/messages",
                  "https://example.com:444/messages", "https://user:pass@example.com/messages"):
        with pytest.raises(ValueError):
            policy.require_same_origin("https://example.com/mcp", other)
    with pytest.raises(ValueError, match="HTTPS"):
        policy.require_secure("http://example.com/mcp", True)
    policy.require_secure("http://127.0.0.1:8000/mcp", True)
    policy.require_secure("http://[::1]:8000/mcp", True)


def test_mcp_redirect_cannot_forward_credentials():
    import urllib.error
    import urllib.request
    from freehand import mcp_transport_security as policy
    req = urllib.request.Request("https://example.com/mcp", headers={"Authorization": "Bearer synthetic"})
    handler = policy.SameOriginRedirect(req.full_url)
    with pytest.raises(urllib.error.URLError, match="unexpected origin"):
        handler.redirect_request(req, None, 302, "", {}, "https://other.example/mcp")
    result = handler.redirect_request(req, None, 302, "", {}, "https://example.com/messages")
    assert result.get_header("Authorization") == "Bearer synthetic"


def test_install_runs_only_what_the_preview_showed(http_server):
    url, seen = http_server
    server = {"name": "com.example/bound", "version": "1.0.0", "remotes": [
        {"type": "streamable-http", "url": url, "headers": [{"name": "Authorization", "value": "Bearer {key}",
                                                              "variables": {"key": {"isSecret": True}}}]}]}
    key = mcp_install._key(server)
    mcp_install._cache[key] = server
    view = mcp_install.preview(key, "r0", "bound", {"r0.h.Authorization.key": "synthetic-1"})
    with pytest.raises(mcp_install.InstallError, match="changed"):
        mcp_install.install(key, "r0", "bound", {"r0.h.Authorization.key": "synthetic-2"}, expected=view["digest"])
    with pytest.raises(mcp_install.InstallError, match="changed"):
        mcp_install.install(key, "r0", "bound", {"r0.h.Authorization.key": "synthetic-1"}, expected="")
    assert "bound" not in (session.read_settings().get("mcp_servers") or {})
    done = wait(mcp_install.install(key, "r0", "bound", {"r0.h.Authorization.key": "synthetic-1"},
                                    expected=view["digest"]))
    assert done["state"] == "done" and done["result"]["ok"]
    mcp_install.remove("bound")


def test_a_test_failure_does_not_repeat_the_servers_secrets():
    secretstore.set_secret("MCP_X_TOKEN", "synthetic-secret-value")
    spec = {"command": "x", "env": {"TOKEN": "$" "{secret:MCP_X_TOKEN}"}, "headers": {"A": "Bearer plain-header-value"}}
    text = "server said: synthetic-secret-value and Bearer plain-header-value"
    out = mcp_install.redact(text, spec)
    assert "synthetic-secret-value" not in out and "plain-header-value" not in out and "[redacted]" in out
    secretstore.delete_secret("MCP_X_TOKEN")


def _origin_servers(first_answer):
    """Two local servers on different ports: the first answers with first_answer(other_url), the second records."""
    hits = []

    class Other(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_GET(self):
            hits.append(dict(self.headers))
            self.send_response(200)
            self.end_headers()

        do_POST = do_GET

    other = ThreadingHTTPServer(("127.0.0.1", 0), Other)
    other_url = f"http://127.0.0.1:{other.server_address[1]}/mcp"

    class First(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_GET(self):
            first_answer(self, other_url)

        do_POST = do_GET

    first = ThreadingHTTPServer(("127.0.0.1", 0), First)
    for s in (first, other):
        threading.Thread(target=s.serve_forever, daemon=True).start()
    return first, other, f"http://127.0.0.1:{first.server_address[1]}/mcp", hits


@pytest.mark.parametrize("transport", ["streamable-http", "sse"])
def test_a_cross_origin_redirect_or_endpoint_gets_no_credentials(transport):
    def answer(handler, other_url):
        if transport == "sse":
            handler.send_response(200)
            handler.send_header("Content-Type", "text/event-stream")
            handler.end_headers()
            handler.wfile.write(f"event: endpoint\ndata: {other_url}\n\n".encode())
            handler.wfile.flush()
        else:
            handler.send_response(302)
            handler.send_header("Location", other_url)
            handler.end_headers()
    first, other, url, hits = _origin_servers(answer)
    spec = {"url": url, "headers": {"Authorization": "Bearer synthetic-token-123"},
            **({"transport": "sse"} if transport == "sse" else {})}
    try:
        with pytest.raises(mcp.McpError) as caught:
            with mcp.Client("x", spec, timeout=5) as client:
                client.tools()
        assert hits == []                                      # the other origin never saw a request, let alone the token
        assert "synthetic-token-123" not in str(caught.value) and "/mcp" not in str(caught.value)
    finally:
        first.shutdown()
        other.shutdown()


def test_credential_bearing_plain_http_is_refused_outside_loopback():
    with pytest.raises(mcp.McpError, match="HTTPS"):
        mcp.Client("x", {"url": "http://example.com/mcp", "headers": {"Authorization": "Bearer synthetic"}}, timeout=1)

def test_workbench_http_skill_zip_preview_install_list_and_remove(tmp_path):
    import base64
    from test_server import Client
    from test_workbench import post, get
    client = Client(tmp_path / "project")
    try:
        blob = zip_of({"s/SKILL.md": SKILL.format(name="s", description="Synthetic skill."),
                       "s/references/sample.md": "synthetic reference"})
        status, result = post(client, "skill-preview", zip_base64=base64.b64encode(blob).decode(), filename="s.zip")
        assert status == 200, result
        assert post(client, "skill-install", id=result["id"], names=["s"])[0] == 400
        assert post(client, "skill-install", id=result["id"], names=["s"], confirm=True)[0] == 200
        status, data = get(client, "skills")
        folder = auth.home() / "skills" / "s"
        assert status == 200 and data["root"] == str(folder.parent)
        row, = data["items"]
        assert row["name"] == "s" and row["files"] == 2 and row["folder"] == str(folder)
        assert (folder / "references/sample.md").read_text(encoding="utf-8") == "synthetic reference"
        assert post(client, "skill", name="s", remove=True)[0] == 400
        assert post(client, "skill", name="s", remove=True, confirm=True)[0] == 200
        assert not folder.exists() and get(client, "skills")[1]["items"] == []
    finally:
        client.close()
