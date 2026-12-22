"""問答網頁 / Q&A web UI:  python web.py --brain claude   →  http://127.0.0.1:8765  （只開在本機 / localhost only）"""
import argparse, json, sys, urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from employee import config
from employee.ask import ask
from employee.brain import get_brain

WEB = Path(__file__).resolve().parent / "web"


class H(BaseHTTPRequestHandler):
    brain_name = None

    def _send(self, code, body, ctype):
        self.send_response(code); self.send_header("Content-Type", ctype); self.end_headers(); self.wfile.write(body)

    def _json(self, obj):
        self._send(200, json.dumps(obj, ensure_ascii=False).encode(), "application/json; charset=utf-8")

    def do_GET(self):
        u = urllib.parse.urlparse(self.path); qs = urllib.parse.parse_qs(u.query)
        if u.path == "/api/config":
            return self._json({**config(), "brain": self.brain_name or "mock"})
        if u.path == "/api/ask":
            q = (qs.get("q") or [""])[0].strip()[:500]
            if not q: return self._json({"error": "請輸入問題"})
            try: return self._json(ask(q, get_brain(self.brain_name)))
            except Exception as e: return self._json({"error": str(e)})
        f = (WEB / (u.path.lstrip("/") or "index.html")).resolve()
        if f.is_file() and WEB in f.parents:
            return self._send(200, f.read_bytes(), "text/html; charset=utf-8" if f.suffix == ".html" else "application/octet-stream")
        self._send(404, b"not found", "text/plain")

    def log_message(self, *a): pass


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--brain", help="claude | codex | mock"); p.add_argument("--port", type=int, default=8765)
    a = p.parse_args(); H.brain_name = a.brain; sys.stdout.reconfigure(encoding="utf-8")
    get_brain(a.brain)  # fail early if the CLI is missing
    print(f"{config()['role']} → http://127.0.0.1:{a.port}  (brain: {a.brain or 'mock'})")
    ThreadingHTTPServer(("127.0.0.1", a.port), H).serve_forever()
