"""Background jobs the settings page starts and then watches: an installation, a sign-in that waits for the
browser, a test connection to a new MCP server (unofficial Windows port).

A job is a command (or a Python function) that runs in a thread of the server; the page asks for its lines and its
state until it ends. Commands start hidden (oscompat.hidden): no console window opens for them on Windows, and their
output is shown in the page instead. Nothing here starts a job by itself: each one is asked for by a person's click.
"""
from __future__ import annotations

import os
import subprocess
import threading
import time
import uuid
from collections import deque
from typing import Any, Callable

from freehand.runtime import oscompat

KEEP_S = 1800.0                         # a finished job is forgotten after this long
_jobs: dict[str, "Job"] = {}
_lock = threading.Lock()


class Job:
    def __init__(self, kind: str) -> None:
        self.id = uuid.uuid4().hex[:12]
        self.kind = kind
        self.lines: deque[str] = deque(maxlen=400)
        self.state = "running"          # running | done | failed | cancelled
        self.result: Any = None
        self.error = ""
        self.extra: dict[str, Any] = {}  # what the page shows besides the lines (a one-time code, an address)
        self.started = time.time()
        self.ended: float | None = None
        self.proc: subprocess.Popen[bytes] | None = None
        self.stdin_text: str | None = None

    def say(self, line: str) -> None:
        self.lines.append(line.rstrip()[:2000])

    def finish(self, ok: bool, error: str = "", result: Any = None) -> None:
        if self.state == "running":
            self.state = "done" if ok else "failed"
        self.error = error
        if result is not None:
            self.result = result
        self.ended = time.time()

    def view(self) -> dict[str, Any]:
        return {"id": self.id, "kind": self.kind, "state": self.state, "lines": list(self.lines),
                "error": self.error, "result": self.result, **self.extra}

    def cancel(self) -> None:
        if self.state != "running":
            return
        self.state = "cancelled"
        if self.proc and self.proc.poll() is None:
            try:
                oscompat.kill_group(self.proc.pid)
            except (OSError, ProcessLookupError):
                pass


def _forget_old() -> None:
    now = time.time()
    for key, job in list(_jobs.items()):
        if job.ended and now - job.ended > KEEP_S:
            _jobs.pop(key, None)


def get(job_id: str) -> Job | None:
    with _lock:
        return _jobs.get(job_id)


def running(kind: str) -> Job | None:
    with _lock:
        return next((j for j in _jobs.values() if j.kind == kind and j.state == "running"), None)


def run_command(kind: str, argv: list[str], *, env: dict[str, str] | None = None, stdin: str | None = None,
                on_line: Callable[[Job, str], None] | None = None,
                on_end: Callable[[Job, int], None] | None = None, timeout: float = 1800.0) -> Job:
    """Start *argv* hidden; its output (stdout and stderr together) becomes the job's lines."""
    job = Job(kind)
    with _lock:
        _forget_old()
        _jobs[job.id] = job
    job.say("> " + " ".join(argv))

    def work() -> None:
        try:
            job.proc = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                        stderr=subprocess.STDOUT, env={**os.environ, **(env or {})},
                                        **oscompat.new_group_kwargs())
        except OSError as exc:
            job.finish(False, f"could not start {argv[0]}: {exc.strerror or exc}")
            return
        assert job.proc.stdout is not None and job.proc.stdin is not None
        if stdin is not None:
            try:
                job.proc.stdin.write(stdin.encode())
                job.proc.stdin.flush()
            except OSError:
                pass
        timer = threading.Timer(timeout, job.cancel)
        timer.daemon = True
        timer.start()
        buf = b""
        while True:
            chunk = job.proc.stdout.read1(4096) if hasattr(job.proc.stdout, "read1") else job.proc.stdout.read(1)
            if not chunk:
                break
            buf += chunk
            # winget redraws its progress with carriage returns: each redraw is a line here
            while True:
                cut = min((i for i in (buf.find(b"\n"), buf.find(b"\r")) if i >= 0), default=-1)
                if cut < 0:
                    break
                line, buf = buf[:cut], buf[cut + 1:]
                text = line.decode("utf-8", "replace").strip()
                if text:
                    job.say(text)
                    if on_line:
                        on_line(job, text)
        if buf.strip():
            job.say(buf.decode("utf-8", "replace").strip())
            if on_line:
                on_line(job, buf.decode("utf-8", "replace").strip())
        code = job.proc.wait()
        timer.cancel()
        for stream in (job.proc.stdin, job.proc.stdout):
            try:
                stream.close()
            except OSError:
                pass
        if on_end:
            on_end(job, code)
        job.finish(code == 0, "" if code == 0 else f"{os.path.basename(argv[0])} ended with exit status {code}")

    threading.Thread(target=work, name=f"freehand-job-{kind}", daemon=True).start()
    return job


def run_function(kind: str, fn: Callable[[Job], Any]) -> Job:
    """Run *fn(job)* in a thread; what it returns is the job's result, what it raises its error."""
    job = Job(kind)
    with _lock:
        _forget_old()
        _jobs[job.id] = job

    def work() -> None:
        try:
            job.finish(True, result=fn(job))
        except Exception as exc:  # noqa: BLE001 - the page shows it
            job.finish(False, str(exc) or exc.__class__.__name__)

    threading.Thread(target=work, name=f"freehand-job-{kind}", daemon=True).start()
    return job
