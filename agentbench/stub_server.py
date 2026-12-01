#!/usr/bin/env python3
"""Scripted OpenAI-compatible stub for plumbing tests (no GPU): the first assistant turn calls the terminal tool with
a sandbox probe, every later turn answers with a final message. Logs each request body to stub-requests.jsonl.
usage: stub_server.py [port]"""
import json
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8199
PROBE = "id; pwd; ls -la; (python3 -c 'import urllib.request;urllib.request.urlopen(\"http://1.1.1.1\",timeout=3)' && echo NET-OPEN) || echo NET-BLOCKED; ls /home 2>&1 | head -3"


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, obj):
        b = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        if self.path.rstrip("/").endswith("/models"):
            return self._send(200, {"object": "list", "data": [{"id": "stub", "object": "model", "max_model_len": 131072}]})
        self._send(404, {"error": "nope"})

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        with open("stub-requests.jsonl", "a") as f:
            f.write(json.dumps({"t": time.time(), "n_messages": len(body.get("messages", [])),
                                "tools": [t.get("function", {}).get("name") for t in body.get("tools") or []],
                                "last": body.get("messages", [{}])[-1], "stream": body.get("stream")}) + "\n")
        tool_turns = sum(1 for m in body.get("messages", []) if m.get("role") == "tool")
        tools = [t.get("function", {}).get("name") for t in body.get("tools") or []]
        if tool_turns == 0 and "terminal" in tools:
            msg = {"role": "assistant", "content": None, "tool_calls": [
                {"id": "call_probe", "type": "function", "function": {"name": "terminal", "arguments": json.dumps({"command": PROBE})}}]}
            fin = "tool_calls"
        else:
            msg = {"role": "assistant", "content": "STUB-FINAL: probe done."}
            fin = "stop"
        usage = {"prompt_tokens": 1000 + 100 * tool_turns, "completion_tokens": 20, "total_tokens": 1020 + 100 * tool_turns}
        if not body.get("stream"):
            return self._send(200, {"id": "x", "object": "chat.completion", "model": "stub",
                                    "choices": [{"index": 0, "message": msg, "finish_reason": fin}], "usage": usage})
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        delta = {"role": "assistant"}
        if msg.get("tool_calls"):
            delta["tool_calls"] = [dict(msg["tool_calls"][0], index=0)]
        else:
            delta["content"] = msg["content"]
        for ch in ({"choices": [{"index": 0, "delta": delta, "finish_reason": None}]},
                   {"choices": [{"index": 0, "delta": {}, "finish_reason": fin}], "usage": usage}):
            ch.update({"id": "x", "object": "chat.completion.chunk", "model": "stub"})
            self.wfile.write(f"data: {json.dumps(ch)}\n\n".encode())
        self.wfile.write(b"data: [DONE]\n\n")


ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
