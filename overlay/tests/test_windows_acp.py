"""`freehand acp` through real pipes, with no console window (unofficial Windows port).

Windows pipes cannot be polled with select(), so acp.py reads stdin in a thread there. This starts the real entry point the
way an editor does (stdin, stdout and stderr are pipes; on Windows CREATE_NO_WINDOW and SW_HIDE), then does initialize,
session/new and one prompt against an offline model, and checks the replies and the clean stop on end of input."""
from __future__ import annotations

import json
import os
import queue
import subprocess
import sys
import threading
import time

import pytest

from fakes import FakeResponses, say
from freehand import session
from freehand.runtime import oscompat


def test_acp_over_real_pipes_without_a_console(tmp_path, monkeypatch):
    home, work = tmp_path / "home", tmp_path / "work"
    work.mkdir()
    monkeypatch.setenv("FREEHAND_HOME", str(home))
    srv = FakeResponses([[say("ACP over a pipe")]])
    session.write_settings({"api_base": srv.url, "provider": "openai-responses", "api_key_env": "ACP_TEST_KEY",
                            "model": "offline", "session_titles": "off"})
    env = {k: v for k, v in os.environ.items() if not any(s in k for s in ("TOKEN", "API_KEY", "SECRET", "FREEHAND_SESSION"))}
    env.update({"FREEHAND_HOME": str(home), "ACP_TEST_KEY": "offline-test", "PYTHONUTF8": "1", "FREEHAND_ACP_DEBUG": "1"})
    proc = subprocess.Popen([sys.executable, "-m", "freehand", "acp"], env=env, stdin=subprocess.PIPE,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, **oscompat.hidden())
    inbox: queue.Queue = queue.Queue()
    threading.Thread(target=lambda: [inbox.put(json.loads(line)) for line in proc.stdout] or inbox.put(None),
                     daemon=True).start()
    seen: list[dict] = []
    counter = [0]

    def ask(method, params):
        counter[0] += 1
        proc.stdin.write((json.dumps({"jsonrpc": "2.0", "id": counter[0], "method": method, "params": params}) + "\n").encode())
        proc.stdin.flush()
        deadline = time.monotonic() + 60
        while time.monotonic() < deadline:
            try:
                msg = inbox.get(timeout=max(.01, deadline - time.monotonic()))
            except queue.Empty:
                time.sleep(2)                                         # the child dumps its threads at 30 s (FREEHAND_ACP_DEBUG)
                proc.kill()
                proc.wait()
                raise AssertionError(f"no reply to {method} in 60 s; seen: {seen}\n{proc.stderr.read().decode(errors='replace')}")
            assert msg is not None, proc.stderr.read().decode(errors="replace")
            seen.append(msg)
            if msg.get("id") == counter[0]:
                if "error" in msg:                                  # say why: the server logs the cause on stderr
                    proc.stdin.close()
                    try:
                        proc.wait(15)
                    except subprocess.TimeoutExpired:
                        proc.kill()
                    raise AssertionError(f"{method}: {msg}\n{proc.stderr.read().decode(errors='replace')}")
                return msg["result"]
        raise AssertionError(f"no reply to {method}")

    try:
        hello = ask("initialize", {"protocolVersion": 1, "clientCapabilities": {}})
        assert hello["protocolVersion"] == 1 and hello["agentCapabilities"]["loadSession"]
        sid = ask("session/new", {"cwd": str(work), "mcpServers": []})["sessionId"]
        assert sid
        done = ask("session/prompt", {"sessionId": sid, "prompt": [{"type": "text", "text": "Say hello"}]})
        assert done["stopReason"] == "end_turn"
        chunks = [m["params"]["update"] for m in seen if m.get("method") == "session/update"
                  and m["params"]["update"]["sessionUpdate"] == "agent_message_chunk"]
        assert "ACP over a pipe" in "".join(c["content"]["text"] for c in chunks)
    finally:
        proc.stdin.close()
        try:
            proc.wait(15)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
            raise AssertionError("freehand acp did not stop at the end of its input")
        srv.close() if hasattr(srv, "close") else None
    err = proc.stderr.read().decode(errors="replace")
    assert "Traceback" not in err, err
    assert proc.returncode == 0, err


def test_the_stdin_reader_thread_feeds_a_queue_and_ends_with_an_empty_chunk():
    from freehand import acp
    r, w = os.pipe()
    chunks = acp.stdin_chunks(r)
    os.write(w, b'{"a":1}\n')
    assert chunks.get(timeout=5) == b'{"a":1}\n'
    os.close(w)
    assert chunks.get(timeout=5) == b""
    os.close(r)


def test_the_session_mcp_broker_uses_a_loopback_port_and_a_secret_where_python_has_no_af_unix(tmp_path, monkeypatch):
    """Windows' Python has no socket.AF_UNIX: the broker listens on 127.0.0.1 and every request must carry the secret that
    only the session's marker file holds."""
    import socket
    from freehand import acp_mcp, mcp
    monkeypatch.delattr(socket, "AF_UNIX", raising=False)
    (tmp_path / ".state").mkdir()
    (tmp_path / "session.json").write_text("{}")
    broker = acp_mcp.Broker(tmp_path, {"s": {"command": "x"}})
    try:
        broker.slots["s"].request = lambda msg, allowed: {"tools": ["t"]}
        address = acp_mcp.binding(tmp_path)["socket"]
        assert address.startswith(mcp.TCP_PREFIX + "127.0.0.1:")
        assert mcp._sock_call(address, {"name": "s", "method": "tools"}, 5)["result"] == {"tools": ["t"]}
        wrong = address.rsplit(":", 1)[0] + ":not-the-secret"
        with pytest.raises(mcp.McpError):
            mcp._sock_call(wrong, {"name": "s", "method": "tools"}, 5)
        with pytest.raises(mcp.McpError):                                  # no secret at all
            host, port = address[len(mcp.TCP_PREFIX):].split(":")[:2]
            with socket.create_connection((host, int(port)), 5) as raw:
                raw.sendall(b'{"name": "s", "method": "tools"}\n')
                answer = json.loads(raw.makefile("rb").readline())
            raise mcp.McpError(answer["error"]) if "error" in answer else AssertionError(answer)
    finally:
        broker.close()
