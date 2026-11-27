#!/usr/bin/env python3
"""Host-side MCP stdio server exposing ONE tool, `bash`, that runs inside the task actor container.

Every call is:  docker exec -u <agent user> -w /workspace <container> timeout <tool_timeout> bash -lc <cmd>
The task container has no network; inference happens on the host (claude -p).
Copied from cero753/taskqc localrun/bridge.
Limits come from the task's runtime-contract.json via the request file written by BridgeAgent:
  tool_timeout_seconds (120), max_agent_steps (1000), the actor deadline (deadline_unix).
Every call and result is appended to <io_dir>/tool-calls.jsonl (source of the ATIF trajectory).

Dependency-free (no `mcp` package): newline-delimited JSON-RPC 2.0 over stdio.
Usage: python bridge_mcp.py <io_dir>     (io_dir contains request.json)
"""
import json
import subprocess
import sys
import time
from pathlib import Path

IO = Path(sys.argv[1])
REQ = json.loads((IO / "request.json").read_text())
LOG = IO / "tool-calls.jsonl"
MAX_OUTPUT = 30000
PROTOCOL = "2025-06-18"

TOOL = {
    "name": "bash",
    "description": (
        "Run a bash command inside the task machine (as user %s, cwd %s, no internet). Each call has a %d-second timeout; output is truncated to %d "
        "characters. State (files) persists between calls; shell variables do not."
        % (REQ["user"], REQ["workdir"], REQ["tool_timeout_seconds"], MAX_OUTPUT)),
    "inputSchema": {"type": "object", "properties": {"command": {"type": "string", "description": "bash command"}},
                    "required": ["command"]},
}


def steps_used():
    if not LOG.exists():
        return 0
    return sum(1 for _ in LOG.open(encoding="utf-8"))


def log(row):
    with LOG.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(row) + "\n")


def run_bash(command):
    started = time.time()
    step = steps_used() + 1
    if (IO / "stop.json").exists() or started >= REQ["deadline_unix"]:
        text, code = "ERROR: the task's work budget has expired; no further commands can run.", None
    elif step > REQ["max_agent_steps"]:
        text, code = "ERROR: maximum number of agent steps reached.", None
    else:
        remaining = REQ["deadline_unix"] - started
        limit = int(max(1, min(REQ["tool_timeout_seconds"], remaining)))
        argv = ["docker", "exec", "-u", REQ["user"], "-w", REQ["workdir"], REQ["container"],
                "timeout", "-k", "5", str(limit), "bash", "-lc", command]
        try:
            done = subprocess.run(argv, capture_output=True, timeout=limit + 30)
            out = done.stdout.decode("utf-8", "replace")
            err = done.stderr.decode("utf-8", "replace")
            code = done.returncode
            text = out + (("\n[stderr]\n" + err) if err else "")
            if code == 124:
                text += "\n[command timed out after %ds]" % limit
        except subprocess.TimeoutExpired:
            text, code = "[command timed out after %ds]" % limit, 124
        if len(text) > MAX_OUTPUT:
            text = text[:MAX_OUTPUT // 2] + "\n...[%d chars truncated]...\n" % (len(text) - MAX_OUTPUT) + text[-MAX_OUTPUT // 2:]
        text = "%s\n[exit code: %s]" % (text, code)
    log({"step": step, "started": started, "elapsed": time.time() - started, "command": command,
         "exit_code": code, "output": text})
    return text


def reply(msg_id, result=None, error=None):
    body = {"jsonrpc": "2.0", "id": msg_id}
    body.update({"error": error} if error else {"result": result})
    sys.stdout.write(json.dumps(body) + "\n")
    sys.stdout.flush()


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        msg = json.loads(line)
        method, msg_id = msg.get("method"), msg.get("id")
        if msg_id is None:
            continue  # notifications
        if method == "initialize":
            reply(msg_id, {"protocolVersion": msg.get("params", {}).get("protocolVersion", PROTOCOL),
                           "capabilities": {"tools": {}},
                           "serverInfo": {"name": "bridge", "version": "1.0"}})
        elif method == "tools/list":
            reply(msg_id, {"tools": [TOOL]})
        elif method == "tools/call":
            params = msg.get("params", {})
            if params.get("name") != "bash":
                reply(msg_id, error={"code": -32602, "message": "unknown tool"})
                continue
            text = run_bash(str(params.get("arguments", {}).get("command", "")))
            reply(msg_id, {"content": [{"type": "text", "text": text}], "isError": False})
        elif method == "ping":
            reply(msg_id, {})
        else:
            reply(msg_id, error={"code": -32601, "message": "method not found"})


if __name__ == "__main__":
    main()
