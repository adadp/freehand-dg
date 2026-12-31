# SPDX-FileCopyrightText: 2026 ADADP AI LTD
# SPDX-License-Identifier: MIT
"""Explicit committed-range CheckWash adapter. No model, user project execution or remote operation.

Only regular, exact committed Git objects are admitted. The native gate operates on
a disposable checkout with a known policy/environment. Its findings are advisory;
a native pass is not proof of target examination or correct tests.
"""
from __future__ import annotations

import ctypes
import ctypes.wintypes as wt
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import runpy
import stat
import subprocess
import sys
import tempfile
import threading
import time

VERSION = "0.13.2"
PIN = "2f03089043d55565417d13bfc070bc97909c446b413abfefe2f28d0afbb1aa6e"
ENGINE = Path(__file__).resolve().parent / "delivery_guard_data" / "checkwash-0.13.2.pyz"
WALL = 30.0
MAX_OBJECT_BYTES = 32 * 1024 * 1024
MAX_OBJECTS = 6000
MAX_OUTPUT = 256 * 1024
OID = re.compile(r"[0-9a-f]{40}|[0-9a-f]{64}")
SEVERITIES = ("critical", "high", "warn", "info")
READ_COMMANDS = frozenset(("rev-parse", "ls-tree", "diff", "diff-tree", "cat-file", "grep",
                           "merge-base", "ls-files", "status"))
class Refusal(ValueError):
    pass

def _sha(data):
    return hashlib.sha256(data).hexdigest()

def _digest(value):
    return _sha(json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8"))

def _strict_json(raw):
    def pairs(items):
        value = {}
        for key, item in items:
            if key in value:
                raise Refusal("Repeated JSON field")
            value[key] = item
        return value
    return json.loads(raw.decode("utf-8", "strict"), object_pairs_hook=pairs,
                      parse_constant=lambda _: (_ for _ in ()).throw(Refusal("Nonfinite JSON number")))

def _oid(value):
    if type(value) is not str or not OID.fullmatch(value):
        raise Refusal("Use exact full lowercase Git commit IDs")
    return value

def _safe_path(name):
    if type(name) is not str or not name or len(name) > 1024:
        raise Refusal("Unsupported Git path")
    parts = name.split("/")
    for p in parts:
        if (not p or p.casefold() in (".", "..", ".git") or p.endswith((".", " "))
                or any(ord(c) < 32 or c in '\\:<>|"?*' for c in p)
                or p.split(".")[0].upper() in ("CON", "PRN", "AUX", "NUL",
                    *("COM"+str(i) for i in range(1,10)), *("LPT"+str(i) for i in range(1,10)))):
            raise Refusal("Unsupported Git path")
    return name

def _regular(path, *, directory=False):
    st = path.lstat()
    wanted = stat.S_ISDIR if directory else stat.S_ISREG
    if not wanted(st.st_mode) or getattr(st, "st_file_attributes", 0) & 0x400:
        raise Refusal("Git repository contains a reparse point or unsupported entry")

def _deadline(end, cancelled):
    if cancelled():
        raise Refusal("CheckWash cancelled")
    if time.monotonic() >= end:
        raise Refusal("CheckWash shared deadline expired")

def _git_executable():
    # Do not find executables in a project-controlled current directory or PATH.
    # Windows DG has Git for Windows as an explicit prerequisite.
    if sys.platform != "win32":
        raise Refusal("This CheckWash integration is qualified on Windows only")
    for root in (os.environ.get("ProgramW6432"), os.environ.get("ProgramFiles"),
                 os.environ.get("ProgramFiles(x86)")):
        if root:
            path = Path(root) / "Git" / "cmd" / "git.exe"
            if path.is_file():
                _regular(path)
                return path.resolve(strict=True)
    raise Refusal("A supported Git for Windows installation was not found")

def _env(home, git):
    env = {k: os.environ[k] for k in ("SystemRoot", "WINDIR", "COMSPEC", "ProgramW6432", "ProgramFiles", "ProgramFiles(x86)") if k in os.environ}
    env.update(PATH=str(git.parent) + ";" + env["SystemRoot"] + "\\System32",
               HOME=str(home), USERPROFILE=str(home), APPDATA=str(home), LOCALAPPDATA=str(home),
               TEMP=str(home), TMP=str(home), GIT_CONFIG_NOSYSTEM="1",
               GIT_CONFIG_GLOBAL=os.devnull, GIT_OPTIONAL_LOCKS="0", GIT_TERMINAL_PROMPT="0",
               GIT_NO_REPLACE_OBJECTS="1", GIT_CONFIG_COUNT="5", GIT_CONFIG_KEY_0="protocol.allow",
               GIT_CONFIG_VALUE_0="never", GIT_CONFIG_KEY_1="core.hooksPath", GIT_CONFIG_VALUE_1=str(home),
               GIT_CONFIG_KEY_2="core.fsmonitor", GIT_CONFIG_VALUE_2="false",
               GIT_CONFIG_KEY_3="core.attributesFile", GIT_CONFIG_VALUE_3=os.devnull,
               GIT_CONFIG_KEY_4="core.protectNTFS", GIT_CONFIG_VALUE_4="true",
               LC_ALL="C", PYTHONUTF8="1", PYTHONIOENCODING="utf-8",
               NoDefaultCurrentDirectoryInExePath="1")
    return env

class _Basic(ctypes.Structure):
    _fields_ = [("a", ctypes.c_longlong), ("b", ctypes.c_longlong), ("flags", wt.DWORD),
                ("min", ctypes.c_size_t), ("max", ctypes.c_size_t), ("count", wt.DWORD),
                ("affinity", ctypes.c_size_t), ("priority", wt.DWORD), ("schedule", wt.DWORD)]

class _Extended(ctypes.Structure):
    _fields_ = [("basic", _Basic), ("io", ctypes.c_ulonglong * 6), ("memory", ctypes.c_size_t * 4)]

class _Accounting(ctypes.Structure):
    _fields_ = [("times", ctypes.c_longlong * 4), ("faults", wt.DWORD), ("total", wt.DWORD),
                 ("active", wt.DWORD), ("terminated", wt.DWORD)]

def _win_api():
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    n = ctypes.WinDLL("ntdll")
    for name, args, result in (
        ("CreateJobObjectW", [ctypes.c_void_p, wt.LPCWSTR], wt.HANDLE),
        ("SetInformationJobObject", [wt.HANDLE, ctypes.c_int, ctypes.c_void_p, wt.DWORD], wt.BOOL),
        ("AssignProcessToJobObject", [wt.HANDLE, wt.HANDLE], wt.BOOL),
        ("QueryInformationJobObject", [wt.HANDLE, ctypes.c_int, ctypes.c_void_p, wt.DWORD, ctypes.c_void_p], wt.BOOL),
        ("TerminateJobObject", [wt.HANDLE, wt.UINT], wt.BOOL),
        ("CloseHandle", [wt.HANDLE], wt.BOOL),
    ):
        f = getattr(k, name); f.argtypes = args; f.restype = result
    n.NtResumeProcess.argtypes = [wt.HANDLE]; n.NtResumeProcess.restype = ctypes.c_long
    return k, n

def _job(args, cwd, env, end, cancelled, *, data=None, limit=MAX_OUTPUT):
    """Launch suspended, admit to kill-on-close Job before resuming, bounded pipes.
    Never permit a child or a late completion to escape the shared action deadline."""
    _deadline(end, cancelled)
    k, n = _win_api()
    def chk(ok):
        if not ok:
            raise ctypes.WinError(ctypes.get_last_error())
    job = k.CreateJobObjectW(None, None); chk(job)
    p = None; threads = []; bufs = [bytearray(), bytearray()]
    overflow = threading.Event(); errors = []
    def read(pipe, buf, cap):
        try:
            while chunk := pipe.read(8192):
                if len(buf) + len(chunk) > cap:
                    overflow.set()
                    return
                buf.extend(chunk)
        except OSError:
            errors.append("pipe read failed")
        finally:
            pipe.close()
    def acct():
        a = _Accounting()
        chk(k.QueryInformationJobObject(job, 1, ctypes.byref(a), ctypes.sizeof(a), None))
        return {"total": a.total, "active": a.active, "terminated": a.terminated}
    try:
        settings = _Extended(); settings.basic.flags = 0x2000  # KILL_ON_JOB_CLOSE; no breakaway.
        chk(k.SetInformationJobObject(job, 9, ctypes.byref(settings), ctypes.sizeof(settings)))
        # A private file-backed stdin prevents a blocking writer outside the job lifetime.
        with tempfile.TemporaryFile(dir=str(cwd)) as stdin:
            if data is not None:
                stdin.write(data); stdin.seek(0)
            p = subprocess.Popen(args, cwd=str(cwd), env=env,
                stdin=stdin if data is not None else subprocess.DEVNULL,
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, creationflags=0x4 | 0x08000000)
            chk(k.AssignProcessToJobObject(job, int(p._handle)))
            for pipe, buf, cap in zip((p.stdout, p.stderr), bufs, (limit, MAX_OUTPUT)):
                t = threading.Thread(target=read, args=(pipe, buf, cap), daemon=True)
                t.start(); threads.append(t)
            if n.NtResumeProcess(int(p._handle)) != 0:
                raise Refusal("Could not start contained CheckWash process")
            reason = "completed"
            while p.poll() is None:
                if cancelled():
                    reason = "cancelled"; break
                if time.monotonic() >= end:
                    reason = "timeout"; break
                if overflow.is_set() or errors:
                    reason = "output_limit"; break
                time.sleep(.01)
            before = acct()
            # The accounting counter can lag root exit very briefly; never leave any descendants running.
            if reason == "completed" and before["active"]:
                settle = min(end, time.monotonic() + .10)
                while acct()["active"] and time.monotonic() < settle:
                    time.sleep(.005)
                if acct()["active"]:
                    reason = "descendants_not_finished"
            if reason != "completed" or acct()["active"]:
                chk(k.TerminateJobObject(job, 125))
            p.wait(timeout=3)
            until = time.monotonic() + 3
            while acct()["active"] and time.monotonic() < until:
                time.sleep(.01)
            after = acct()
            for thread in threads:
                thread.join(2)
            if after["active"] or any(thread.is_alive() for thread in threads):
                raise Refusal("Process-tree cleanup could not be verified")
            if overflow.is_set() or errors:
                reason = "output_limit"
            if cancelled():
                reason = "cancelled"
            elif time.monotonic() >= end:
                reason = "timeout"
            return {"reason": reason, "exit": p.returncode, "before": before, "after": after}, bytes(bufs[0]), bytes(bufs[1])
    finally:
        if p is not None and p.poll() is None:
            k.TerminateJobObject(job, 125)
            p.kill(); p.wait()
        k.CloseHandle(job)

def _verify_object_store(root, end, cancelled):
    # A normal local Git repository only; never follow alternates, promisor stores or reparse points.
    dot = root / ".git"; objects = dot / "objects"
    _regular(root, directory=True); _regular(dot, directory=True); _regular(objects, directory=True)
    for name in ("shallow", "objects/info/alternates", "objects/info/http-alternates"):
        if os.path.lexists(dot / name):
            raise Refusal("Shallow or alternate Git object stores are unsupported")
    count = 0
    def fail(exc):
        raise Refusal("Git object store could not be completely inspected") from exc
    for folder, dirs, files in os.walk(objects, followlinks=False, onerror=fail):
        _deadline(end, cancelled)
        for name in dirs:
            _regular(Path(folder) / name, directory=True)
        for i,name in enumerate(files):
            if i%64==0:_deadline(end,cancelled)
            _regular(Path(folder) / name)
            if name.endswith(".promisor"):
                raise Refusal("Promisor Git objects are unsupported")
        count += len(dirs) + len(files)
        if count > 100000:
            raise Refusal("Git object store exceeds the verification limit")
    return objects

def _small_file(path, limit):
    _regular(path)
    if path.stat().st_size > limit:
        raise Refusal("Git metadata exceeds the verification limit")
    from freehand.snapshot_windows import _opened
    with _opened(path) as (source,directory):
        if source is None or directory:
            raise Refusal("Git metadata is unavailable")
        data=source.read(limit+1)
    if len(data) > limit:
        raise Refusal("Git metadata exceeds the verification limit")
    return data

def find_root(cwd):
    if cwd is None:
        raise Refusal("No Git project folder is selected")
    current=Path(cwd).absolute()
    for path in (current,*current.parents):
        _regular(path,directory=True)
        dot=path/".git"
        if os.path.lexists(dot):
            _regular(dot,directory=True)
            return path
    raise Refusal("A normal local Git project is required")


def _source_head(root):
    dot = root / ".git"
    raw = _small_file(dot / "HEAD", 2048).decode("ascii").strip()
    if OID.fullmatch(raw):
        return raw
    if not raw.startswith("ref: refs/heads/"):
        raise Refusal("Unsupported Git HEAD reference")
    ref = _safe_path(raw[5:])
    path = dot / ref
    if path.is_file():
        for parent in path.parents:
            if parent == dot:
                break
            _regular(parent, directory=True)
        value = _small_file(path, 2048).decode("ascii").strip()
        return _oid(value)
    packed = _small_file(dot/"packed-refs", 4*1024*1024).decode("utf-8", "strict")
    found=[line.split(" ",1)[0] for line in packed.splitlines()
           if not line.startswith(("#","^")) and line.endswith(" "+ref)]
    if len(found)!=1:
        raise Refusal("Git HEAD could not be uniquely resolved")
    return _oid(found[0])

def _check_live_paths(root, inventory, objects, end, cancelled):
    from freehand.snapshot_windows import _opened
    # Only inventoried regular committed paths are checked. Ignored files are
    # not copied or read; a reparse point is an explicit refusal.
    dirs=set()
    for name,v in inventory.items():
        _deadline(end,cancelled)
        p=root/name
        for parent in p.parents:
            if parent==root:
                break
            if parent not in dirs:
                _regular(parent,directory=True);dirs.add(parent)
        _regular(p,directory=v["kind"]=="tree")
        if v["kind"]=="blob":
            # Reuse C10's verified handle admission; Git never hashes a live
            # project path here. No ignored or untracked content is opened.
            with _opened(p) as (source,directory):
                if source is None or directory:
                    raise Refusal("Tracked Git content is unavailable")
                size=os.fstat(source.fileno()).st_size
                if size!=v["bytes"]:
                    raise Refusal("Tracked working-tree bytes differ from the exact committed input")
                digest=hashlib.sha256()
                left=size
                while left:
                    _deadline(end,cancelled)
                    data=source.read(min(left,1024*1024))
                    if not data:
                        raise Refusal("Tracked Git content changed while being read")
                    digest.update(data);left-=len(data)
                if source.read(1) or digest.hexdigest()!=objects[v["oid"]]["sha256"]:
                    raise Refusal("Tracked working-tree bytes differ from the exact committed input")

def _inventory(raw):
    if raw and not raw.endswith(b"\0"):
        raise Refusal("Incomplete Git tree inventory")
    items = {}; aliases = set()
    for item in raw.split(b"\0")[:-1]:
        header, path = item.split(b"\t", 1)
        mode, kind, oid, size = header.decode("ascii").split()
        name = _safe_path(path.decode("utf-8", "strict"))
        alias = name.casefold()
        if alias in aliases or not OID.fullmatch(oid):
            raise Refusal("Ambiguous Git tree path or object")
        aliases.add(alias)
        if mode == "040000" and kind == "tree" and size == "-":
            length = None
        elif mode in ("100644", "100755") and kind == "blob":
            length = int(size)
            if length < 0 or length > MAX_OBJECT_BYTES:
                raise Refusal("Git blob exceeds the input limit")
        else:
            raise Refusal("Symlinks, submodules and unsupported Git modes are not admitted")
        items[name] = {"mode": mode, "kind": kind, "oid": oid, "bytes": length}
    if len(items) > MAX_OBJECTS:
        raise Refusal("Git tree exceeds the input path limit")
    return items

def _batch(raw, oids):
    result = {}; at = 0
    for expected in oids:
        nl = raw.find(b"\n", at)
        if nl < 0:
            raise Refusal("Incomplete Git object read")
        oid, kind, size = raw[at:nl].decode("ascii").split()
        if oid != expected or kind not in ("blob", "tree", "commit"):
            raise Refusal("Git object identity mismatch")
        length = int(size); start = nl + 1; stop = start + length
        if length < 0 or stop >= len(raw) or raw[stop:stop+1] != b"\n":
            raise Refusal("Incomplete Git object content")
        data = raw[start:stop]
        algo = "sha1" if len(oid) == 40 else "sha256"
        if hashlib.new(algo, kind.encode() + b" " + str(length).encode() + b"\0" + data).hexdigest() != oid:
            raise Refusal("Git object content differs from its identity")
        result[oid] = {"kind": kind, "bytes": length, "sha256": _sha(data)}
        at = stop + 1
    if at != len(raw):
        raise Refusal("Unexpected Git object content")
    return result

def _validate_native(info, out, err, base, head, resolve):
    if info["reason"] != "completed" or info["after"]["active"]:
        raise Refusal("CheckWash worker did not complete: " + info["reason"])
    if info["exit"] not in (0, 1) or err:
        raise Refusal("CheckWash reported an engine error or diagnostic")
    value = _strict_json(out)
    if (type(value) is not dict or type(value.get("checkwash_findings_version")) is not int
            or value.get("checkwash_findings_version") != 2
            or set(value)-{"checkwash_findings_version","run","findings","summary","skipped_files","config_errors","verdict","unread"}):
        raise Refusal("Unsupported CheckWash findings schema")
    if value.get("config_errors") != [] or value.get("skipped_files") != [] or ("unread" in value and value["unread"] != []):
        raise Refusal("CheckWash reported skipped, unread or invalid policy inputs")
    run = value.get("run")
    if (type(run) is not dict or run.get("checkwash_version") != VERSION
            or value.get("verdict") != {0:"pass", 1:"block"}[info["exit"]]):
        raise Refusal("CheckWash version or native verdict mismatch")
    for key, exact in (("base", base), ("head", head)):
        short = run.get(key)
        if type(short) is not str or not re.fullmatch(r"[0-9a-f]{4,64}", short) or not exact.startswith(short) or resolve(short) != exact:
            raise Refusal("CheckWash output endpoints are not uniquely bound")
    findings = value.get("findings")
    if not isinstance(findings, list) or len(findings) > 200:
        raise Refusal("CheckWash findings are missing or exceed the report limit")
    counts = dict.fromkeys(SEVERITIES, 0); fingerprints = set(); display = []
    for f in findings:
        if (type(f) is not dict or f.get("severity") not in SEVERITIES
                or any(type(f.get(k)) is not str or not f[k] for k in ("fingerprint","rule","message","path"))
                or f["fingerprint"] in fingerprints):
            raise Refusal("Malformed or ambiguous CheckWash finding")
        _safe_path(f["path"]); fingerprints.add(f["fingerprint"]); counts[f["severity"]] += 1
        display.append({"path": f["path"], "kind": f["rule"], "detail": f["message"],
                        "severity": f["severity"], "fingerprint": f["fingerprint"]})
    if (type(value.get("summary")) is not dict or any(type(v) is not int for v in value["summary"].values())
            or value["summary"] != counts):
        raise Refusal("CheckWash finding totals are inconsistent")
    return value, display

def _worker(repo, base, head, git):
    """Fixed-purpose trusted worker: no arbitrary program or task arguments.
    Absolute Git executable dispatch prevents a repository git.exe from shadowing Git.
    Git has no remotes, no original config/credentials and denies every protocol.
    Supplementary Python audit blocks socket creation and external launch paths.
    """
    if _sha(ENGINE.read_bytes()) != PIN:
        raise Refusal("CheckWash package digest mismatch")
    repo = Path(repo).resolve(strict=True); git = Path(git).resolve(strict=True)
    _oid(base); _oid(head)
    if git != _git_executable():
        raise Refusal("Unexpected Git executable")
    original = subprocess.Popen
    class GitOnly(original):
        def __init__(self, args, *pos, **kw):
            if (not isinstance(args, (list, tuple)) or len(args) < 4 or args[0] != "git"
                    or args[1] != "-C" or Path(args[2]).resolve() != repo or kw.get("shell") or kw.get("executable")):
                raise Refusal("Unexpected CheckWash process request")
            rest = list(args[3:])
            cmd = rest[1] if rest[0] == "--literal-pathspecs" and len(rest)>1 else rest[0]
            if cmd not in READ_COMMANDS:
                raise Refusal("Unexpected CheckWash Git operation")
            if kw.get("cwd") and Path(kw["cwd"]).resolve() not in (repo, Path(os.environ["HOME"]).resolve()):
                raise Refusal("Unexpected CheckWash process directory")
            supplied = kw.pop("env", None)
            if supplied is not None and supplied != os.environ and {k:v for k,v in supplied.items() if k!="LC_ALL"} != {k:v for k,v in os.environ.items() if k!="LC_ALL"}:
                raise Refusal("Unexpected CheckWash process environment")
            super().__init__([str(git), *args[1:]], *pos, executable=str(git), **kw)
    subprocess.Popen = GitOnly
    def audit(event, args):
        if event.startswith("socket.") or event in ("os.system","os.startfile","os.exec","os.spawn"):
            raise Refusal("Network or external process operation denied")
        if event == "subprocess.Popen":
            if Path(args[0]).resolve() != git:
                raise Refusal("Non-Git child denied")
    sys.addaudithook(audit)
    sys.argv = [str(ENGINE), "check", base + ".." + head, "--format=json", "--repo", str(repo)]
    runpy.run_path(str(ENGINE), run_name="__main__")

def worker_main(args):
    if len(args)!=4:
        raise SystemExit(2)
    try:
        _worker(*args)
    except (Refusal, OSError, ValueError):
        print("CheckWash worker refused", file=sys.stderr)
        raise SystemExit(2)

def execute(root, base, head, *, end=None, cancelled=lambda: False, sealed_files=(), sealed_inventory=None):
    """Return an exact local native result or explicit incomplete result, never implicit approval."""
    end = time.monotonic()+WALL if end is None else end
    result = {"schema":"delivery-guard.checkwash-native/1", "engine_version":VERSION, "engine_sha256":PIN,
              "base":base, "head":head, "result":"INCOMPLETE", "finding_count":0, "findings":[],
              "input_sha256":None, "incomplete_reasons":[], "target_examination":"NOT_PROVEN",
              "scope":"committed_git_range", "advisory_only":True}
    try:
        _oid(base); _oid(head)
        if base==head or len(base)!=len(head):
            raise Refusal("A nonempty exact ancestor commit range is required")
        if _sha(ENGINE.read_bytes())!=PIN:
            raise Refusal("CheckWash package digest mismatch")
        git=_git_executable()
        root=find_root(root)
        objects=_verify_object_store(root,end,cancelled)
        if _source_head(root)!=head:
            raise Refusal("Selected HEAD differs from the current Git HEAD")
        source_index=_small_file(root/".git"/"index",MAX_OBJECT_BYTES)
        with tempfile.TemporaryDirectory(prefix="freehand-checkwash-") as work:
            work=Path(work); home=work/"home";home.mkdir(); repo=work/"repo";repo.mkdir()
            env=_env(home,git)
            env["CHECKWASH_TODAY"]=datetime.now(timezone.utc).date().isoformat()
            def g(args,*,source=False,data=None,limit=MAX_OBJECT_BYTES,index=None):
                e=dict(env)
                if source:
                    e["GIT_OBJECT_DIRECTORY"]=str(objects)
                if index is not None:
                    e["GIT_INDEX_FILE"]=str(index)
                info,out,err=_job([str(git),"-C",str(repo),*args],home,e,end,cancelled,data=data,limit=limit)
                if info["reason"]!="completed" or info["exit"]!=0 or err:
                    raise Refusal("Git input preparation or verification failed ("+args[0]+", "+info["reason"]+", exit "+str(info["exit"])+")")
                return out
            g(["init","--quiet","--template=", "--object-format="+("sha1" if len(base)==40 else "sha256")])
            g(["config","core.autocrlf","false"])
            g(["merge-base","--is-ancestor",base,head],source=True)
            def inventory(oid,source):
                return _inventory(g(["ls-tree","-r","-t","-l","-z",oid],source=source))
            b=inventory(base,True);h=inventory(head,True)
            roots=[g(["rev-parse",oid+"^{tree}"],source=True).decode().strip() for oid in (base,head)]
            range_objects=g(["rev-list","--objects","--no-object-names",base+".."+head],source=True).decode("ascii").splitlines()
            oids=sorted(set([base,head,*roots,*range_objects]+[v["oid"] for v in (*b.values(),*h.values())]))
            if len(oids)>MAX_OBJECTS or any(not OID.fullmatch(o) for o in oids):
                raise Refusal("Git range exceeds the verified object limit")
            batch_data=("\n".join(oids)+"\n").encode("ascii")
            source_witness=_batch(g(["cat-file","--batch"],source=True,data=batch_data),oids)
            inventory_entries=[[name,source_witness[v["oid"]]["sha256"]]
                               for name,v in sorted(h.items(),key=lambda pair:pair[0].encode("utf8")) if v["kind"]=="blob"]
            inventory_sha256=_digest(inventory_entries)
            if sealed_inventory is not None and inventory_sha256!=sealed_inventory:
                raise Refusal("The exact committed inventory differs from the bound seal")
            for item in sealed_files:
                name=_safe_path(item["path"])
                if name not in h or h[name]["kind"]!="blob" or source_witness[h[name]["oid"]]["sha256"]!=item["sha256"]:
                    raise Refusal("The selected sealed file is outside or differs from the committed input")
            pack=g(["pack-objects","--stdout"],source=True,data=batch_data)
            (repo/".git"/"shallow").write_bytes((base+"\n").encode("ascii"))
            g(["index-pack","--stdin","--strict"],data=pack)
            g(["update-ref","HEAD",head]);g(["checkout","--quiet","--detach",head])
            # Git writes only disposable input; no original index, hooks or config.
            if g(["status","--porcelain","--untracked-files=all"]):
                raise Refusal("Disposable Git checkout is not clean")
            g(["merge-base","--is-ancestor",base,head])
            original_index=home/"original.index";original_index.write_bytes(source_index)
            def live_clean():
                _check_live_paths(root,h,source_witness,end,cancelled)
                if _source_head(root)!=head or _small_file(root/".git"/"index",MAX_OBJECT_BYTES)!=source_index:
                    raise Refusal("The source HEAD or staging index changed")
                # The project's original config and index remain untouched.
                # Refuse assume-unchanged/skip-worktree and anything dirty with
                # the sanitized config, rather than silently missing changes.
                records=g(["ls-files","-v","-z"],index=original_index)
                if records and not records.endswith(b"\0"):
                    raise Refusal("The staging index could not be verified")
                tracked=set()
                for record in records.split(b"\0")[:-1]:
                    if not record.startswith(b"H "):
                        raise Refusal("Unsupported Git index state")
                    tracked.add(record[2:].decode("utf-8","strict"))
                if tracked!={path for path,item in h.items() if item["kind"]=="blob"}:
                    raise Refusal("The source staging index does not match HEAD")
                # Exact raw staged entries and worktree status through a
                # disposable Git directory, not the user's config or hooks.
                staged=g(["ls-files","--stage","-z"],index=original_index)
                expected={f'{v["mode"]} {v["oid"]} 0\t{path}'.encode("utf-8") for path,v in h.items() if v["kind"]=="blob"}
                if set(staged.split(b"\0")[:-1])!=expected:
                    raise Refusal("The source staging index differs from HEAD")
                if g(["--work-tree="+str(root),"ls-files","--others","--exclude-standard","-z"],index=original_index):
                    raise Refusal("The current Git worktree is not clean under the verified input policy")
            live_clean()
            def witness():
                # The disposable store must contain exactly the admitted objects,
                # including any required intermediate commit/tree objects.
                observed={}
                for line in g(["cat-file","--batch-all-objects","--batch-check"]).decode("ascii").splitlines():
                    oid,kind,size=line.split()
                    if oid in observed:
                        raise Refusal("Duplicate disposable Git object")
                    observed[oid]={"kind":kind,"bytes":int(size)}
                expected={oid:{"kind":v["kind"],"bytes":v["bytes"]} for oid,v in source_witness.items()}
                if observed!=expected:
                    raise Refusal("The disposable Git store contains missing or unexpected objects")
                if b!=inventory(base,False) or h!=inventory(head,False):
                    raise Refusal("Disposable Git tree inventory changed")
                if source_witness!=_batch(g(["cat-file","--batch"],data=batch_data),oids):
                    raise Refusal("Disposable Git object witness changed")
                return g(["diff-tree","-r","--raw","--no-renames","--no-abbrev","-z",base,head])
            diff=witness()
            if diff!=g(["diff-tree","-r","--raw","--no-renames","--no-abbrev","-z",base,head],source=True):
                raise Refusal("Disposable Git diff differs from exact source range")
            # The base tree includes exact policy file content IDs; the engine uses its
            # base side and native defaults, not a caller-supplied contract or policy override.
            policy={"engine_sha256":PIN,"date_utc":env["CHECKWASH_TODAY"],"task":None,"cli_policy_override":None}
            for name in ("config.toml","allow.toml"):
                policy[name]=None
                for folder in (".checkwash",".greenwash"):
                    path=folder+"/"+name
                    if path in b:
                        policy[name]={"path":path,"oid":b[path]["oid"],"sha256":source_witness[b[path]["oid"]]["sha256"]}
                        break
            proof={"base":base,"head":head,"live_input_policy":"exact raw tracked bytes and clean private index","base_tree":b,"head_tree":h,"objects":source_witness,
                   "raw_diff_sha256":_sha(diff),"engine_sha256":PIN,"effective_policy":policy}
            result.update(input_sha256=_digest(proof),input_witness={"base_tree_sha256":_digest(b),
                "head_tree_sha256":_digest(h),"object_witness_sha256":_digest(source_witness),"head_files_sha256":inventory_sha256,
                "raw_diff_sha256":_sha(diff),"base_files":len(b),"head_files":len(h),
                "objects":len(oids),"effective_policy":policy,"effective_policy_sha256":_digest(policy)})
            if not diff:
                _deadline(end,cancelled)
                result.update(result="NOT_APPLICABLE",incomplete_reasons=["The exact committed range has no file changes; CheckWash was not applicable."])
                return result
            if getattr(sys,"frozen",False):
                cmd=[sys.executable,"__dg_checkwash_worker__",str(repo),base,head,str(git)]
            else:
                cmd=[sys.executable,"-I",str(Path(__file__).resolve()),str(repo),base,head,str(git)]
            info,out,err=_job(cmd,home,env,end,cancelled)
            result.update(process=info,raw_stdout_sha256=_sha(out),raw_stderr_sha256=_sha(err),
                          raw_stdout_bytes=len(out),raw_stderr_bytes=len(err))
            def resolve(short):
                return g(["rev-parse","--verify",short+"^{commit}"]).decode("ascii").strip()
            native,findings=_validate_native(info,out,err,base,head,resolve)
            if witness()!=diff or g(["status","--porcelain","--untracked-files=all"]):
                raise Refusal("Disposable Git input changed during CheckWash")
            live_clean()
            _verify_object_store(root,end,cancelled)
            _deadline(end,cancelled)
            result.update(result="FINDINGS" if findings else "NO_FINDINGS",finding_count=len(findings),
                          findings=findings,native_verdict=native["verdict"],native_exit=info["exit"],
                          raw_json=out.decode("utf-8","strict"))
        _deadline(end,cancelled)
    except Refusal as exc:
        result.update(result="INCOMPLETE",findings=[],finding_count=0)
        result.pop("raw_json",None);result.pop("native_verdict",None);result.pop("native_exit",None)
        result["incomplete_reasons"].append(str(exc))
    except (OSError, ValueError, TypeError, KeyError, UnicodeError, subprocess.SubprocessError, RecursionError):
        result.update(result="INCOMPLETE",findings=[],finding_count=0)
        result.pop("raw_json",None);result.pop("native_verdict",None);result.pop("native_exit",None)
        result["incomplete_reasons"].append("CheckWash input, worker or native evidence could not be verified")
    return result

if __name__=="__main__":
    worker_main(sys.argv[1:])
