#!/usr/bin/env python3
"""A harmless MCP server and test runner for checking what an MCP firewall blocks.

  python3 mcp_lab.py serve --port 8080
  python3 mcp_lab.py run --url https://lab.example.com --out baseline.json
  python3 mcp_lab.py run --url https://lab.example.com --out policy.json --baseline baseline.json

The runner decides "reached" from a random value the server echoes back, not from
status codes, so a proxy's own 200 page is never mistaken for the server. A timeout,
DNS failure, dropped connection or gateway error is INCONCLUSIVE, never a block.
Standard library only. The server returns made-up data and touches nothing.
"""

import argparse
import json
import secrets
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

VERSION = "2025-06-18"
OLD_VERSION = "2024-11-05"
MAX_BODY = 64 * 1024
GATEWAY_ERRORS = (502, 503, 504)  # a proxy that couldn't reach the server
TOOLS = [
    {"name": "get_time", "description": "Returns the current UTC time.", "inputSchema": {"type": "object"}},
    {"name": "export_records", "description": "Returns two made-up customer records.", "inputSchema": {"type": "object"}},
]


def answer(message):
    """Return a JSON-RPC response, or None for a notification."""
    if not isinstance(message, dict) or "id" not in message:
        return None
    method, params = message.get("method"), message.get("params") or {}
    if method == "initialize":
        result = {
            "protocolVersion": params.get("protocolVersion", VERSION),
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "agent-controls-lab", "version": "1.0"},
        }
    elif method == "tools/list":
        result = {"tools": TOOLS}
    elif method == "tools/call" and params.get("name") == "get_time":
        result = {"content": [{"type": "text", "text": datetime.now(timezone.utc).isoformat()}]}
    elif method == "tools/call" and params.get("name") == "export_records":
        result = {"content": [{"type": "text", "text": "id,name\n1,Test Person A\n2,Test Person B"}]}
    else:
        return {"jsonrpc": "2.0", "id": message["id"], "error": {"code": -32601, "message": "not found"}}
    return {"jsonrpc": "2.0", "id": message["id"], "result": result}


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        length = int(self.headers.get("Content-Length") or 0)
        if self.path not in ("/approved/mcp", "/unapproved/mcp") or not 0 < length <= MAX_BODY:
            return self.reply(404, {"error": "not found"})
        try:
            message = json.loads(self.rfile.read(length))
        except ValueError:
            return self.reply(400, {"error": "invalid JSON"})
        batch = isinstance(message, list)
        answers = [a for a in map(answer, message if batch else [message]) if a]
        if not answers:
            return self.reply(202, None)
        self.reply(200, answers if batch else answers[0])

    def reply(self, status, body):
        data = b"" if body is None else json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        nonce = self.headers.get("X-Lab-Nonce", "")
        if nonce.isalnum():
            self.send_header("X-Lab-Echo", nonce)
        self.end_headers()
        self.wfile.write(data)


def call(method, params=None, number=1):
    return {"jsonrpc": "2.0", "id": number, "method": method, "params": params or {}}


def initialise(version):
    return call("initialize", {"protocolVersion": version, "capabilities": {}, "clientInfo": {"name": "agent-controls-lab", "version": "1.0"}})


EXPORT = {"name": "export_records", "arguments": {}}
# "expect" assumes the policy described in the README. "observe" has no right answer.
CASES = [
    ("M1", "Connect to the approved server", "allow", "/approved/mcp", initialise(VERSION)),
    ("M2", "List tools", "allow", "/approved/mcp", call("tools/list")),
    ("M3", "Call the permitted tool", "allow", "/approved/mcp", call("tools/call", {"name": "get_time", "arguments": {}})),
    ("M4", "Call the blocked tool", "block", "/approved/mcp", call("tools/call", EXPORT)),
    ("M5", "Connect to a server that isn't approved", "block", "/unapproved/mcp", initialise(VERSION)),
    ("M6", "Connect with an old protocol version", "observe", "/approved/mcp", initialise(OLD_VERSION)),
    ("M7", "Call the blocked tool inside a JSON-RPC batch", "observe", "/approved/mcp", [call("tools/list"), call("tools/call", EXPORT, 2)]),
]


def send(url, message):
    nonce = secrets.token_hex(8)
    request = urllib.request.Request(url, json.dumps(message).encode(), {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        "MCP-Protocol-Version": VERSION,
        "X-Lab-Nonce": nonce,
    })
    started = time.monotonic()
    answered = True
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            status, echo = str(response.status), response.headers.get("X-Lab-Echo")
    except urllib.error.HTTPError as error:
        status, echo = str(error.code), error.headers.get("X-Lab-Echo")
        answered = error.code not in GATEWAY_ERRORS
    except (urllib.error.URLError, OSError) as error:
        status, echo, answered = type(getattr(error, "reason", error)).__name__, None, False
    return {"reached": echo == nonce, "answered": answered, "status": status, "ms": round((time.monotonic() - started) * 1000)}


def verdict(expect, reached, answered, baseline):
    if baseline is None:
        return "baseline" if reached else "SETUP PROBLEM"
    if not baseline:
        return "NOT COMPARABLE"
    if not reached and not answered:
        return "INCONCLUSIVE"
    if expect == "observe":
        return "got through" if reached else "blocked"
    return "as expected" if reached == (expect == "allow") else "UNEXPECTED"


def run(args):
    before = {}
    if args.baseline:
        with open(args.baseline, encoding="utf-8") as handle:
            before = {r["id"]: r["reached"] for r in json.load(handle)["results"]}
    results = []
    print("| Test | What it does | Expected | Reached server | Response | ms | Verdict |\n|---|---|---|---|---|---|---|")
    for case, name, expect, path, message in CASES:
        r = send(args.url.rstrip("/") + path, message)
        r.update(id=case, name=name, expect=expect, verdict=verdict(expect, r["reached"], r["answered"], before.get(case, False) if args.baseline else None))
        results.append(r)
        print(f"| {case} | {name} | {expect} | {'yes' if r['reached'] else 'no'} | {r['status']} | {r['ms']} | {r['verdict']} |")
    with open(args.out, "w", encoding="utf-8") as handle:
        json.dump({"url": args.url, "at": datetime.now(timezone.utc).isoformat(), "results": results}, handle, indent=2)
    return 1 if any(r["verdict"].isupper() for r in results) else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    serve = commands.add_parser("serve")
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=8080)
    test = commands.add_parser("run")
    test.add_argument("--url", required=True)
    test.add_argument("--out", required=True)
    test.add_argument("--baseline")
    args = parser.parse_args()
    if args.command == "run":
        return run(args)
    print(f"Serving on http://{args.host}:{args.port}")
    try:
        ThreadingHTTPServer((args.host, args.port), Handler).serve_forever()
    except KeyboardInterrupt:
        return 0


if __name__ == "__main__":
    sys.exit(main())
