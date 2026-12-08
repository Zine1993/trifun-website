"""Serve the built site locally with GitHub Pages-style clean document URLs."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

DIST = Path(__file__).resolve().parents[1] / "dist"


class Pages(SimpleHTTPRequestHandler):
    def send_head(self):
        request = urlsplit(self.path)
        local = Path(self.translate_path(request.path))
        if not request.path.endswith("/") and local.with_suffix(".html").is_file() and not local.suffix:
            original = self.path
            self.path = request.path + ".html"
            try:
                return super().send_head()
            finally:
                self.path = original
        if not local.is_file() and not (local / "index.html").is_file():
            data = (DIST / "404.html").read_bytes()
            self.send_response(404)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(data)
            return None
        return super().send_head()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8080)
    args = parser.parse_args()
    if not (DIST / "index.html").is_file():
        parser.error("Run python3 tools/build.py first")
    with ThreadingHTTPServer(("127.0.0.1", args.port), partial(Pages, directory=str(DIST))) as server:
        print(f"Preview at http://127.0.0.1:{args.port}/", flush=True)
        server.serve_forever()
