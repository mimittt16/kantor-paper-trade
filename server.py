"""Local read-only demo. Serve only explicitly listed resources."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from simulation import simulate

ROOT = Path(__file__).parent
FILES = {"/": ("index.html", "text/html"), "/style.css": ("style.css", "text/css"),
         "/app.js": ("app.js", "text/javascript")}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        try:
            url = urlsplit(self.path)
            if url.path == "/api/demo":
                params = parse_qs(url.query, strict_parsing=True, max_num_fields=2,
                                  keep_blank_values=True) if url.query else {}
                if params.keys() - {"size", "trigger"} or any(len(v) != 1 for v in params.values()):
                    raise ValueError
                result = simulate(**{k: int(v[0]) for k, v in params.items()})
                body = json.dumps(result, allow_nan=False).encode()
                mime = "application/json"
            elif url.path in FILES:
                name, mime = FILES[url.path]
                body = (ROOT / name).read_bytes()
            else:
                return self.send_error(404)
        except ValueError:
            return self.send_error(400)
        self.send_response(200)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 8080), Handler) as server:
        print("Kantor Paper Trade • http://127.0.0.1:8080", flush=True)
        server.serve_forever()
