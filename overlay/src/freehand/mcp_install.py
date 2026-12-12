"""Settings -> MCP servers -> Add from registry / repo (unofficial Windows port).

Finds a server in the official MCP Registry (registry.modelcontextprotocol.io, its v0 API, which gives each server's
server.json) or from a GitHub repository, and turns one of the ways it is offered into an entry of "mcp_servers":

- an npm package, started with `npx -y <package>@<version>`;
- a PyPI package, started with `uvx <package>==<version>`;
- an OCI image, started with `docker run -i --rm <image>`;
- a remote server, reached at its address over streamable HTTP or the older HTTP+SSE transport.

Nothing runs from here without the person's confirmation in the page, which first shows the exact command (or
address), where the server comes from, and every value it needs with what it is for. Values marked secret go to the
secret store (secretstore: the Windows Credential Manager on Windows) and config.json only names them
(`${secret:NAME}`). A repository the registry does not know is read for a hint (package.json's bin, pyproject's
scripts, a command in its README): that is a guess, and the page says so.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

from freehand import __version__, jobs, secretstore, session
from freehand.runtime import oscompat

REGISTRY = (os.environ.get("FREEHAND_MCP_REGISTRY") or "https://registry.modelcontextprotocol.io").rstrip("/")
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}")
_REPO = re.compile(r"^(?:https?://)?(?:www\.)?github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+?)(?:\.git)?(?:/.*)?$")
_VAR = re.compile(r"\{([A-Za-z_][A-Za-z0-9_]*)\}")
# what each kind of package needs on this machine, and the winget package that provides it
PREREQS = {"npx": ("Node.js", "OpenJS.NodeJS.LTS", "https://nodejs.org/"),
           "uvx": ("uv", "astral-sh.uv", "https://docs.astral.sh/uv/"),
           "docker": ("Docker Desktop", "Docker.DockerDesktop", "https://www.docker.com/products/docker-desktop/")}
_cache: dict[str, dict[str, Any]] = {}          # server key -> server.json, from the last search or lookup


class InstallError(ValueError):
    pass


# ---- the registry -------------------------------------------------------------------------------------------------- #
def _get(url: str, timeout: float = 20, limit: int = 4_000_000) -> bytes:
    req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": f"freehand/{__version__}"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = resp.read(limit + 1)
    except urllib.error.HTTPError as exc:
        raise InstallError(f"{urllib.parse.urlsplit(url).netloc} answered HTTP {exc.code}") from None
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise InstallError(f"could not reach {urllib.parse.urlsplit(url).netloc} "
                           f"({getattr(exc, 'reason', exc)})") from None
    if len(data) > limit:
        raise InstallError("the answer was too large")
    return data


def _key(server: dict[str, Any]) -> str:
    return f"{server.get('name')}@{server.get('version') or ''}"


def summary(server: dict[str, Any], guessed: bool = False) -> dict[str, Any]:
    packages = [p for p in server.get("packages") or [] if isinstance(p, dict)]
    remotes = [r for r in server.get("remotes") or [] if isinstance(r, dict)]
    repo = server.get("repository") if isinstance(server.get("repository"), dict) else {}
    return {"key": _key(server), "name": str(server.get("name") or ""), "title": str(server.get("title") or ""),
            "description": str(server.get("description") or "")[:600], "version": str(server.get("version") or ""),
            "repository": str(repo.get("url") or ""), "website": str(server.get("websiteUrl") or ""),
            "kinds": sorted({str(p.get("registryType")) for p in packages} | ({"remote"} if remotes else set())),
            "guessed": guessed}


def _servers_of(payload: Any) -> list[dict[str, Any]]:
    """The servers of a v0 list answer: {"servers": [{"server": {...}, "_meta": {...}}]} (or, as older registry
    versions answered, the server objects themselves)."""
    items = payload.get("servers") if isinstance(payload, dict) else None
    out = []
    for item in items or []:
        if isinstance(item, dict):
            server = item.get("server") if isinstance(item.get("server"), dict) else item
            if server.get("name"):
                out.append(server)
    return out


def search(query: str, limit: int = 30) -> list[dict[str, Any]]:
    query = (query or "").strip()
    if not query or len(query) > 200:
        raise InstallError("Type a few words, a server name, or a GitHub repository URL.")
    if _REPO.match(query):
        return from_repo(query)
    params = urllib.parse.urlencode({"search": query, "limit": max(1, min(limit, 100)), "version": "latest"})
    found = _servers_of(json.loads(_get(f"{REGISTRY}/v0/servers?{params}")))
    for server in found:
        _cache[_key(server)] = server
    return [summary(s) for s in found]


def _norm_repo(url: str) -> str:
    m = _REPO.match((url or "").strip())
    return f"{m.group(1)}/{m.group(2)}".lower() if m else ""


def from_repo(url: str) -> list[dict[str, Any]]:
    """A GitHub repository: the registry's servers built from it, else a guess from the repository's own files."""
    m = _REPO.match(url.strip())
    if not m:
        raise InstallError("That is not a GitHub repository URL (https://github.com/<owner>/<repo>).")
    owner, repo = m.group(1), m.group(2)
    wanted = f"{owner}/{repo}".lower()
    matches: list[dict[str, Any]] = []
    for query in dict.fromkeys([repo, f"io.github.{owner}/{repo}"]):
        try:
            params = urllib.parse.urlencode({"search": query, "limit": 100, "version": "latest"})
            for server in _servers_of(json.loads(_get(f"{REGISTRY}/v0/servers?{params}"))):
                repo_url = (server.get("repository") or {}).get("url") if isinstance(server.get("repository"), dict) else ""
                if _norm_repo(str(repo_url or "")) == wanted and _key(server) not in {_key(s) for s in matches}:
                    matches.append(server)
        except InstallError:
            continue
    if matches:
        for server in matches:
            _cache[_key(server)] = server
        return [summary(s) for s in matches]
    guess = guess_from_repo(owner, repo)
    _cache[_key(guess)] = guess
    return [summary(guess, guessed=True)]


def _raw(owner: str, repo: str, path: str) -> str | None:
    try:
        return _get(f"https://raw.githubusercontent.com/{owner}/{repo}/HEAD/{path}", 15, 1_000_000).decode(
            "utf-8", "replace")
    except InstallError:
        return None


def _published(url: str) -> bool:
    try:
        _get(url, 10, 20_000_000)
        return True
    except InstallError:
        return False


def guess_from_repo(owner: str, repo: str, fetch: Any = None, published: Any = None) -> dict[str, Any]:
    """A server.json made up from a repository the registry does not know. *fetch* and *published* are for tests."""
    fetch = fetch or (lambda path: _raw(owner, repo, path))
    published = published or _published
    packages: list[dict[str, Any]] = []
    notes: list[str] = []
    pkg_text = fetch("package.json")
    if pkg_text:
        try:
            pkg = json.loads(pkg_text)
        except ValueError:
            pkg = {}
        name = pkg.get("name") if isinstance(pkg.get("name"), str) else ""
        if pkg.get("bin"):
            if name and not pkg.get("private") and published(f"https://registry.npmjs.org/{urllib.parse.quote(name, safe='@')}"):
                packages.append({"registryType": "npm", "identifier": name, "transport": {"type": "stdio"}})
                notes.append(f"package.json names {name}, published on npm")
            else:
                packages.append({"registryType": "npm", "identifier": f"github:{owner}/{repo}",
                                 "transport": {"type": "stdio"}})
                notes.append("package.json has a bin: npx runs it from the repository")
    py_text = fetch("pyproject.toml")
    if py_text:
        try:
            import tomllib
            project = tomllib.loads(py_text).get("project") or {}
        except (ValueError, ImportError):
            project = {}
        scripts = project.get("scripts") if isinstance(project.get("scripts"), dict) else {}
        name = project.get("name") if isinstance(project.get("name"), str) else ""
        if scripts:
            script = next(iter(scripts))
            if name and published(f"https://pypi.org/pypi/{urllib.parse.quote(name)}/json"):
                packages.append({"registryType": "pypi", "identifier": name, "transport": {"type": "stdio"},
                                 **({"runtimeArguments": [{"type": "named", "name": "--from", "value": name}],
                                     "identifier": script} if script != name else {})})
                notes.append(f"pyproject.toml names {name}, published on PyPI")
            else:
                packages.append({"registryType": "pypi", "identifier": script, "transport": {"type": "stdio"},
                                 "runtimeArguments": [{"type": "named", "name": "--from",
                                                       "value": f"git+https://github.com/{owner}/{repo}"}]})
                notes.append(f"pyproject.toml has the script {script}: uvx runs it from the repository")
    if not packages:
        readme = fetch("README.md") or ""
        for pattern, kind in ((r"\bnpx\s+(?:-y\s+)?(@?[A-Za-z0-9][\w./@-]*)", "npm"),
                              (r"\buvx\s+([A-Za-z0-9][\w.\-]*)", "pypi"),
                              (r"\bdocker\s+run\b[^\n`\"]*?\s((?:[\w.-]+/)+[\w.-]+(?::[\w.-]+)?)\s*(?:$|[`\"\n])", "oci")):
            hit = re.search(pattern, readme, re.M)
            if hit:
                packages.append({"registryType": kind, "identifier": hit.group(1), "transport": {"type": "stdio"}})
                notes.append(f"the README shows `{hit.group(0).strip()[:120]}`")
                break
    return {"name": f"github.com/{owner}/{repo}", "title": repo, "version": "",
            "description": "Not in the MCP Registry. Guessed from the repository: " + ("; ".join(notes) or
                                                                                         "nothing to go on"),
            "repository": {"url": f"https://github.com/{owner}/{repo}", "source": "github"},
            "packages": packages, "guessed": True}


def server_for(key: str) -> dict[str, Any]:
    server = _cache.get(key)
    if server is None:
        name = key.rsplit("@", 1)[0]
        found = [s for s in _servers_of(json.loads(_get(
            f"{REGISTRY}/v0/servers?{urllib.parse.urlencode({'search': name, 'version': 'latest'})}")))
            if _key(s) == key]                     # the same version that was shown, not whatever is newest now
        if not found:
            raise InstallError("That server is no longer in the registry; search again.")
        server = _cache[key] = found[0]
    return server


# ---- from server.json to a command ---------------------------------------------------------------------------------- #
def _input(key: str, name: str, spec: dict[str, Any], where: str, fallback_required: bool = False) -> dict[str, Any]:
    choices = spec.get("choices") if isinstance(spec.get("choices"), list) else []
    return {"key": key, "name": name, "where": where, "description": str(spec.get("description") or "")[:500],
            "required": bool(spec.get("isRequired", fallback_required)), "secret": bool(spec.get("isSecret")),
            "default": str(spec.get("default") or spec.get("value") or "") if not spec.get("isSecret") else "",
            "choices": [str(c) for c in choices][:50], "hint": str(spec.get("valueHint") or spec.get("format") or "")}


def _arguments(items: Any, prefix: str) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Each argument as a template piece, and the inputs it needs: (pieces, inputs)."""
    pieces, inputs = [], []
    for i, arg in enumerate(items if isinstance(items, list) else []):
        if not isinstance(arg, dict):
            continue
        kind = arg.get("type") or "positional"
        value = arg.get("value")
        variables = arg.get("variables") if isinstance(arg.get("variables"), dict) else {}
        piece: dict[str, Any] = {"type": kind, "name": str(arg.get("name") or ""), "value": None, "vars": []}
        if isinstance(value, str):
            piece["value"] = value
            for var in _VAR.findall(value):
                spec = variables.get(var) if isinstance(variables.get(var), dict) else {}
                key = f"{prefix}{i}.{var}"
                piece["vars"].append((var, key))
                inputs.append(_input(key, var, {**spec, "description": spec.get("description") or arg.get("description")},
                                     "arg", False))
        else:
            key = f"{prefix}{i}"
            piece["vars"].append((None, key))
            inputs.append(_input(key, str(arg.get("valueHint") or arg.get("name") or f"argument {i + 1}"), arg,
                                 "arg", bool(arg.get("isRequired"))))
        pieces.append(piece)
    return pieces, inputs


def plans(server: dict[str, Any]) -> list[dict[str, Any]]:
    """The ways *server* can be added: one per package and per remote, each with the values it needs."""
    out = []
    for i, pkg in enumerate(server.get("packages") or []):
        if not isinstance(pkg, dict):
            continue
        kind = str(pkg.get("registryType") or "")
        transport = (pkg.get("transport") or {}).get("type") if isinstance(pkg.get("transport"), dict) else "stdio"
        runtime = {"npm": "npx", "pypi": "uvx", "oci": "docker"}.get(kind)
        why = "" if runtime else f"{kind or 'this'} packages cannot be started by Freehand"
        if runtime and transport not in (None, "stdio"):
            why = f"this package serves over {transport} on a local port; Freehand starts stdio servers"
        rt_pieces, rt_inputs = _arguments(pkg.get("runtimeArguments"), f"p{i}.rt")
        pk_pieces, pk_inputs = _arguments(pkg.get("packageArguments"), f"p{i}.pa")
        env_inputs = [_input(f"p{i}.env.{e['name']}", str(e["name"]), e, "env")
                      for e in pkg.get("environmentVariables") or [] if isinstance(e, dict) and e.get("name")]
        ident = str(pkg.get("identifier") or "")
        version = str(pkg.get("version") or "")
        label = {"npm": "npm", "pypi": "PyPI", "oci": "Docker image"}.get(kind, kind) + f": {ident}" + \
            (f" {version}" if version else "")
        out.append({"id": f"p{i}", "kind": kind, "label": label, "supported": not why, "why": why,
                    "runtime": runtime, "transport": "stdio", "identifier": ident, "version": version,
                    "inputs": rt_inputs + pk_inputs + env_inputs,
                    "_t": {"rt": rt_pieces, "pa": pk_pieces, "env": [e["name"] for e in env_inputs]}})
    for i, remote in enumerate(server.get("remotes") or []):
        if not isinstance(remote, dict) or not isinstance(remote.get("url"), str):
            continue
        kind = str(remote.get("type") or "streamable-http")
        why = "" if kind in ("streamable-http", "sse") else f"Freehand does not speak the {kind} transport"
        variables = remote.get("variables") if isinstance(remote.get("variables"), dict) else {}
        inputs = [_input(f"r{i}.url.{v}", v, variables.get(v) or {}, "url", True) for v in _VAR.findall(remote["url"])]
        headers = []
        for h in remote.get("headers") or []:
            if not isinstance(h, dict) or not h.get("name"):
                continue
            value = h.get("value")
            hvars = h.get("variables") if isinstance(h.get("variables"), dict) else {}
            if isinstance(value, str) and _VAR.search(value):
                keys = [(v, f"r{i}.h.{h['name']}.{v}") for v in _VAR.findall(value)]
                inputs += [_input(k, v, {**(hvars.get(v) or {}), "isSecret": (hvars.get(v) or {}).get("isSecret",
                           h.get("isSecret")), "description": (hvars.get(v) or {}).get("description")
                           or h.get("description")}, "header") for v, k in keys]
                headers.append({"name": h["name"], "value": value, "vars": keys})
            elif isinstance(value, str):
                headers.append({"name": h["name"], "value": value, "vars": []})
            else:
                key = f"r{i}.h.{h['name']}"
                inputs.append(_input(key, str(h["name"]), h, "header"))
                headers.append({"name": h["name"], "value": None, "vars": [(None, key)]})
        github = urllib.parse.urlsplit(remote["url"]).hostname == "api.githubcopilot.com"
        out.append({"id": f"r{i}", "kind": "remote", "label": f"Remote ({kind}): {remote['url']}",
                    "supported": not why, "why": why, "runtime": None, "transport": kind, "url": remote["url"],
                    "inputs": inputs, "gh_token": github,
                    "_t": {"url": remote["url"], "headers": headers}})
    return out


def public(plan: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in plan.items() if not k.startswith("_")}


def secret_name(server_name: str, input_name: str) -> str:
    raw = re.sub(r"[^A-Za-z0-9]+", "_", f"MCP_{server_name}_{input_name}").strip("_").upper()
    return raw[:64] if re.match(r"[A-Z_]", raw) else ("_" + raw)[:64]


def build(server_name: str, plan: dict[str, Any], values: dict[str, Any]) -> tuple[dict[str, Any], dict[str, str],
                                                                                    list[str]]:
    """(the mcp_servers entry, the secrets to store, the command or address as the page shows it).
    Secrets are `${secret:NAME}` in the entry and in what is shown; their values only go to the secret store."""
    if not NAME.fullmatch(server_name or ""):
        raise InstallError("A server's name is letters, digits, `_`, `.` and `-` (up to 64).")
    if not plan.get("supported"):
        raise InstallError(plan.get("why") or "This way of adding the server is not supported.")
    by_key = {i["key"]: i for i in plan["inputs"]}
    secrets: dict[str, str] = {}

    def value_of(key: str) -> str | None:
        spec = by_key[key]
        raw = values.get(key)
        text = raw.strip() if isinstance(raw, str) else ""
        if spec.get("gh") or text == "${gh:token}":
            return "${gh:token}"
        if not text:
            text = spec.get("default") or ""
        if not text:
            if spec["required"]:
                raise InstallError(f"{spec['name']} is needed: {spec['description'] or 'see the server documentation'}")
            return None
        if any(ord(c) < 32 for c in text) or len(text) > 4000:
            raise InstallError(f"{spec['name']} must be a single line.")
        if spec["choices"] and text not in spec["choices"]:
            raise InstallError(f"{spec['name']} is one of: {', '.join(spec['choices'])}")
        if spec["secret"]:
            name = secret_name(server_name, spec["name"])
            secrets[name] = text
            return "${secret:" + name + "}"
        return text

    def fill(template: str | None, vars_: list) -> str | None:
        if template is None:                       # the whole value is one input
            return value_of(vars_[0][1])
        out = template
        for var, key in vars_:
            got = value_of(key)
            if got is None:
                return None                        # an optional value left empty: the piece is left out
            out = out.replace("{" + var + "}", got)
        return out

    if plan["kind"] == "remote":
        t = plan["_t"]
        url = t["url"]
        for var in _VAR.findall(url):
            got = value_of(f"{plan['id']}.url.{var}")
            url = url.replace("{" + var + "}", got or "")
        if not url.startswith(("https://", "http://")):
            raise InstallError("A remote server's address must be http(s).")
        headers = {}
        for h in t["headers"]:
            got = fill(h["value"], h["vars"])
            if got is not None:
                headers[h["name"]] = got
        spec: dict[str, Any] = {"url": url, **({"headers": headers} if headers else {}),
                                **({"transport": "sse"} if plan["transport"] == "sse" else {})}
        shown = [url] + [f"{k}: {v}" for k, v in headers.items()]
        return spec, secrets, shown

    def pieces(items: list[dict[str, Any]]) -> list[str]:
        argv: list[str] = []
        for p in items:
            got = fill(p["value"], p["vars"]) if (p["value"] is not None or p["vars"]) else None
            if p["type"] == "named":
                if p["value"] is None and not p["vars"]:
                    argv.append(p["name"])
                elif got is not None:
                    argv += [p["name"], got]
            elif got is not None:
                argv.append(got)
        return argv

    t = plan["_t"]
    runtime_args = pieces(t["rt"])
    package_args = pieces(t["pa"])
    env = {}
    for name in t["env"]:
        got = value_of(f"{plan['id']}.env.{name}")
        if got is not None:
            env[name] = got
    ident, version = plan["identifier"], plan["version"]
    if plan["kind"] == "npm":
        target = f"{ident}@{version}" if version and not ident.startswith("github:") else ident
        argv = ["npx", *(runtime_args or ["-y"]), target, *package_args]
    elif plan["kind"] == "pypi":
        target = f"{ident}=={version}" if version and "--from" not in runtime_args else ident
        argv = ["uvx", *runtime_args, target, *package_args]
    else:                                          # oci
        image = ident if (":" in ident.rsplit("/", 1)[-1] or "@" in ident or not version) else f"{ident}:{version}"
        base = [] if "-i" in runtime_args or "--interactive" in runtime_args else ["-i"]
        base += [] if "--rm" in runtime_args else ["--rm"]
        env_flags = [x for name in env for x in ("-e", name)]   # docker takes each value from Freehand's env
        argv = ["docker", "run", *base, *runtime_args, *env_flags, image, *package_args]
    spec = {"command": argv[0], "args": argv[1:], **({"env": env} if env else {})}
    shown = [" ".join(_quote(a) for a in argv)] + [f"{k}={v}" for k, v in env.items()]
    return spec, secrets, shown


def _quote(arg: str) -> str:
    return arg if arg and re.fullmatch(r"[\w@%+=:,./${}\-]+", arg) else '"' + arg.replace('"', '\\"') + '"'


# ---- what this machine needs -------------------------------------------------------------------------------------- #
def refresh_path() -> None:
    """After a winget install: this process's PATH picks up what the installer added (Windows keeps it in the
    registry; a running process only sees the PATH it started with)."""
    if not oscompat.WINDOWS:
        return
    try:
        import winreg  # type: ignore[import-not-found]
    except ImportError:
        return
    parts: list[str] = []
    for hive, key in ((winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment"),
                      (winreg.HKEY_CURRENT_USER, "Environment")):
        try:
            with winreg.OpenKey(hive, key) as k:
                value, _ = winreg.QueryValueEx(k, "Path")
                parts += os.path.expandvars(str(value)).split(os.pathsep)
        except OSError:
            continue
    current = os.environ.get("PATH", "").split(os.pathsep)
    os.environ["PATH"] = os.pathsep.join(dict.fromkeys([p for p in current + parts if p]))


def prerequisites(plan: dict[str, Any]) -> list[dict[str, Any]]:
    runtime = plan.get("runtime")
    if not runtime:
        return []
    name, winget_id, url = PREREQS[runtime]
    found = shutil.which(runtime)
    return [{"tool": runtime, "name": name, "found": found or "", "winget": winget_id, "url": url,
             "can_install": oscompat.WINDOWS and bool(shutil.which("winget"))}]


def install_prerequisite(tool: str) -> jobs.Job:
    if tool not in PREREQS:
        raise InstallError("Unknown tool.")
    if not (oscompat.WINDOWS and shutil.which("winget")):
        raise InstallError(f"Install {PREREQS[tool][0]} from {PREREQS[tool][2]}.")
    if jobs.running(f"prereq-{tool}"):
        raise InstallError("That installation is already running.")
    return jobs.run_command(f"prereq-{tool}", ["winget", "install", "--id", PREREQS[tool][1], "-e", "--source",
                                               "winget", "--accept-source-agreements", "--accept-package-agreements",
                                               "--disable-interactivity"],
                            on_end=lambda job, code: refresh_path(), timeout=1800)


# ---- the page's steps ---------------------------------------------------------------------------------------------- #
def plan_for(key: str, plan_id: str) -> dict[str, Any]:
    server = server_for(key)
    found = next((p for p in plans(server) if p["id"] == plan_id), None)
    if not found:
        raise InstallError("That way of adding the server was not found.")
    return found


def default_name(server: dict[str, Any]) -> str:
    base = str(server.get("name") or "server").rsplit("/", 1)[-1]
    base = re.sub(r"[^A-Za-z0-9_.-]+", "-", base).strip("-.") or "server"
    return re.sub(r"(-mcp-server|-mcp|_mcp|mcp-server-|mcp-)", "", base, flags=re.I).strip("-") or base


def details(key: str) -> dict[str, Any]:
    server = server_for(key)
    found = plans(server)
    return {"server": summary(server, bool(server.get("guessed"))), "name": default_name(server),
            "plans": [{**public(p), "prerequisites": prerequisites(p)} for p in found],
            "secrets_at": secretstore.where()}


def _digest(name: str, spec: dict[str, Any], secrets: dict[str, str], shown: list[str]) -> str:
    """What the person confirmed, as a fingerprint: install refuses to run anything that differs from the preview.
    Secret values are only hashed into it; it is never stored."""
    data = {"name": name, "spec": spec, "shown": shown,
            "secrets": {k: hashlib.sha256(v.encode("utf-8")).hexdigest() for k, v in secrets.items()}}
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode("utf-8")).hexdigest()


def preview(key: str, plan_id: str, name: str, values: dict[str, Any]) -> dict[str, Any]:
    plan = plan_for(key, plan_id)
    spec, secrets, shown = build(name, plan, values)
    taken = name in (session.read_settings().get("mcp_servers") or {})
    return {"shown": shown, "spec": spec, "secrets": sorted(secrets), "secrets_at": secretstore.where(),
            "taken": taken, "prerequisites": prerequisites(plan), "digest": _digest(name, spec, secrets, shown)}


def install(key: str, plan_id: str, name: str, values: dict[str, Any], replace: bool = False,
            expected: str | None = None) -> jobs.Job:
    """*expected* is the preview's digest (the page always sends it): a server whose details changed since the
    preview is refused instead of being run unseen."""
    plan = plan_for(key, plan_id)
    spec, secrets, shown = build(name, plan, values)
    if expected is not None and expected != _digest(name, spec, secrets, shown):
        raise InstallError("The server's details changed since you reviewed them; review them again.")
    missing = [p for p in prerequisites(plan) if not p["found"]]
    if missing:
        raise InstallError(f"{missing[0]['name']} is needed first ({missing[0]['tool']} was not found).")
    servers = session.read_settings().get("mcp_servers")
    if isinstance(servers, dict) and name in servers and not replace:
        raise InstallError(f"There is a server named {name} already.")
    server = server_for(key)
    spec["source"] = {"registry" if not server.get("guessed") else "repository": str(server.get("name")),
                      **({"version": str(server.get("version"))} if server.get("version") else {})}

    def work(job: jobs.Job) -> dict[str, Any]:
        for secret, value in secrets.items():
            secretstore.set_secret(secret, value)
            job.say(f"Saved {secret} in {secretstore.where()}")
        with session._settings_lock():
            settings = session.read_settings()
            current = dict(settings.get("mcp_servers") or {})
            current[name] = spec
            settings["mcp_servers"] = current
            session.write_settings(settings)
        job.say(f"Added {name}: {shown[0]}")
        return test(job, name, spec)
    return jobs.run_function("mcp-install", work)


def test(job: jobs.Job, name: str, spec: dict[str, Any], timeout: float = 180) -> dict[str, Any]:
    """Connect, list the tools: the first start of an npx or uvx server downloads it, hence the long wait."""
    from freehand import mcp
    job.say("Connecting and listing its tools (a first start may download the server)…")
    started = time.time()
    try:
        with mcp.Client(name, spec, timeout=timeout) as client:
            tools = client.tools()
    except mcp.McpError as exc:
        error = redact(str(exc), spec)
        job.say(f"The test failed: {error}")
        return {"ok": False, "name": name, "error": error[:2000]}
    job.say(f"It answered in {time.time() - started:.1f} s with {len(tools)} tools.")
    return {"ok": True, "name": name, "tools": [str(t.get("name")) for t in tools][:200]}


def redact(text: str, spec: dict[str, Any]) -> str:
    """*text* without the expanded values of the server's headers and environment (secrets, tokens): the server process
    is given them on purpose, but its errors and stderr are shown in the job log, which must not repeat them."""
    from freehand import mcp
    for value in [*(spec.get("headers") or {}).values(), *(spec.get("env") or {}).values()]:
        try:
            expanded = mcp.expand(value)
        except Exception:                                   # a secret that cannot be read is not in the text either
            continue
        for part in {expanded, *expanded.split()}:
            if len(part) >= 8:
                text = text.replace(part, "[redacted]")
    return text


def remove(name: str) -> None:
    """Remove a server and the secrets it was given here."""
    with session._settings_lock():
        settings = session.read_settings()
        current = dict(settings.get("mcp_servers") or {})
        spec = current.pop(name, None)
        settings["mcp_servers"] = current
        session.write_settings(settings)
    if isinstance(spec, dict):
        text = json.dumps(spec)
        for secret in set(re.findall(r"\$\{secret:([A-Za-z_][A-Za-z0-9_]{0,63})\}", text)):
            try:
                secretstore.delete_secret(secret)
            except secretstore.SecretError:
                pass
