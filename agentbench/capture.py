"""Recording proxy between Hermes and the inference server (one per session).

Every request is forwarded unchanged and logged to requests.jsonl, one line per model call:
  t_start / t_first / t_end   wall clock (s) of the request, its first streamed byte, its end
  request                     the exact JSON body the server received (messages after any compaction, tools,
                              sampling parameters, seed if any)
  status                      upstream HTTP status
  response                    non-streamed: the JSON body; streamed: content, reasoning, tool_calls (assembled),
                              finish_reason, usage, chunks
  compaction                  true when this request carries fewer messages than the previous one (context was
                              compacted or rewritten), with the counts
The server applies its chat template to `request`; with the same template the exact rendered prompt can be rebuilt.
"""
import http.client
import json
import threading
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class Capture:
    def __init__(self, upstream: str, log_path):
        u = urllib.parse.urlparse(upstream)
        self.host, self.port, self.prefix = u.hostname, u.port or 80, u.path.rstrip("/")
        self.log_path = log_path
        self.lock = threading.Lock()
        self.prev_msgs = None
        cap = self

        class H(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.0"  # close after each response: no length bookkeeping for streams

            def log_message(self, *a):
                pass

            def _forward(self, method):
                body = self.rfile.read(int(self.headers.get("Content-Length") or 0)) if method == "POST" else None
                path = self.path if self.path.startswith(cap.prefix) else cap.prefix + self.path
                hdrs = {k: v for k, v in self.headers.items() if k.lower() in ("content-type", "authorization", "accept")}
                t0 = time.time()
                conn = http.client.HTTPConnection(cap.host, cap.port, timeout=7200)
                conn.request(method, path, body=body, headers=hdrs)
                r = conn.getresponse()
                self.send_response(r.status)
                for k, v in r.getheaders():
                    if k.lower() in ("content-type", "cache-control"):
                        self.send_header(k, v)
                self.end_headers()
                raw, t_first = bytearray(), None
                while True:
                    chunk = r.read1(65536) if hasattr(r, "read1") else r.read(65536)
                    if not chunk:
                        break
                    if t_first is None:
                        t_first = time.time()
                    raw += chunk
                    try:
                        self.wfile.write(chunk)
                        self.wfile.flush()
                    except (BrokenPipeError, ConnectionResetError):
                        break
                conn.close()
                if method == "POST":
                    cap.record(path, body, r.status, bytes(raw), t0, t_first, time.time(),
                               "text/event-stream" in (r.getheader("Content-Type") or ""))

            def do_GET(self):
                self._forward("GET")

            def do_POST(self):
                self._forward("POST")

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}{self.prefix}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def close(self):
        self.server.shutdown()
        self.server.server_close()

    @staticmethod
    def assemble_sse(raw: bytes):
        out = {"content": "", "reasoning": "", "tool_calls": {}, "finish_reason": None, "usage": None, "chunks": 0}
        for line in raw.decode("utf-8", "replace").splitlines():
            if not line.startswith("data:") or line.strip() == "data: [DONE]":
                continue
            try:
                d = json.loads(line[5:].strip())
            except ValueError:
                continue
            out["chunks"] += 1
            if d.get("usage"):
                out["usage"] = d["usage"]
            for ch in d.get("choices") or []:
                delta = ch.get("delta") or {}
                out["content"] += delta.get("content") or ""
                out["reasoning"] += delta.get("reasoning") or delta.get("reasoning_content") or ""
                for tc in delta.get("tool_calls") or []:
                    slot = out["tool_calls"].setdefault(str(tc.get("index", 0)), {"id": None, "name": "", "arguments": ""})
                    slot["id"] = tc.get("id") or slot["id"]
                    fn = tc.get("function") or {}
                    slot["name"] += fn.get("name") or ""
                    slot["arguments"] += fn.get("arguments") or ""
                if ch.get("finish_reason"):
                    out["finish_reason"] = ch["finish_reason"]
        out["tool_calls"] = [out["tool_calls"][k] for k in sorted(out["tool_calls"], key=int)]
        return out

    def record(self, path, body, status, raw, t0, t_first, t_end, stream):
        try:
            req = json.loads(body or b"{}")
        except ValueError:
            req = {"_unparsed": (body or b"")[:2000].decode("utf-8", "replace")}
        if stream:
            resp = self.assemble_sse(raw)
        else:
            try:
                resp = json.loads(raw)
            except ValueError:
                resp = {"_raw": raw[:4000].decode("utf-8", "replace")}
        n = len(req.get("messages") or [])
        with self.lock:
            comp = self.prev_msgs is not None and n < self.prev_msgs
            row = {"t_start": t0, "t_first": t_first, "t_end": t_end, "path": path, "status": status, "stream": stream,
                   "n_messages": n, "compaction": comp, "prev_messages": self.prev_msgs, "request": req, "response": resp}
            if "chat/completions" in path and req.get("tools"):  # main agent turns (aux calls carry no tools)
                self.prev_msgs = n
            with open(self.log_path, "a") as f:
                f.write(json.dumps(row) + "\n")
