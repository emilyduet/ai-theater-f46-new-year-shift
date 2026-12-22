# EmilyDuet｜https://github.com/emilyduet/ai-theater-f46-new-year-shift｜CC BY-NC 4.0，分享請標示出處、不可商用
"""排班頁（/）和問答頁（/ask） / roster page and Q&A page:  python web.py --brain claude   →  http://127.0.0.1:8765  （只開在本機 / localhost only）"""
import argparse, json, sys, urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from employee import config
from employee.ask import ask
from employee.brain import get_brain
import roster

ROOT = Path(__file__).resolve().parent; WEB = ROOT / "web"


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
        if u.path == "/api/example":
            return self._send(200, (ROOT / "examples" / "new-year.csv").read_bytes(), "text/plain; charset=utf-8")
        name = {"/": "roster.html", "/ask": "index.html"}.get(u.path, u.path.lstrip("/"))
        f = (WEB / name).resolve()
        if f.is_file() and WEB in f.parents:
            return self._send(200, f.read_bytes(), "text/html; charset=utf-8" if f.suffix == ".html" else "application/octet-stream")
        self._send(404, b"not found", "text/plain")

    def do_POST(self):
        # 只收同一個網頁送來的請求 / same-origin only, so another site cannot spend your quota
        o = self.headers.get("Origin")
        local = (self.headers.get("Host") or "").rsplit(":", 1)[0] in ("127.0.0.1", "localhost")
        if self.path != "/api/roster" or not local or (o and urllib.parse.urlparse(o).netloc != self.headers.get("Host")): return self._send(403, b"forbidden", "text/plain")
        text = self.rfile.read(min(int(self.headers.get("Content-Length") or 0), 20000)).decode("utf-8", "replace")
        try: self._json(roster.make(text, get_brain(self.brain_name)))
        except Exception as e: self._json({"error": str(e)})

    def log_message(self, *a): pass


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--brain", help="claude | codex | mock"); p.add_argument("--port", type=int, default=8765)
    a = p.parse_args(); H.brain_name = a.brain; sys.stdout.reconfigure(encoding="utf-8")
    get_brain(a.brain)  # fail early if the CLI is missing
    print(f"{config()['role']} → http://127.0.0.1:{a.port}  (brain: {a.brain or 'mock'})")
    ThreadingHTTPServer(("127.0.0.1", a.port), H).serve_forever()
