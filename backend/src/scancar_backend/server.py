from __future__ import annotations

import json
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

from .public_views import build_public_vehicle_payload
from .vehicle_data import get_vehicle_source_of_truth


ROOT = Path(__file__).resolve().parents[3]
FRONTEND = ROOT / "frontend"


class ScanCarHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(FRONTEND), **kwargs)

    def do_HEAD(self) -> None:
        parsed = urlparse(self.path)
        path = unquote(parsed.path)
        if path == "/print":
            self.path = "/print.html"
        if path.startswith("/media/"):
            self._serve_workspace_file(FRONTEND / path.lstrip("/"), head_only=True)
            return
        super().do_HEAD()

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = unquote(parsed.path)

        if path == "/api/health":
            self._json({"status": "ok"})
            return

        if path == "/api/vehicle":
            self._json(build_public_vehicle_payload(get_vehicle_source_of_truth()))
            return

        if path.startswith("/media/"):
            self._serve_workspace_file(FRONTEND / path.lstrip("/"))
            return

        if path == "/print":
            self.path = "/print.html"

        super().do_GET()

    def _json(self, payload: dict) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _serve_workspace_file(self, path: Path, head_only: bool = False) -> None:
        try:
            resolved = path.resolve(strict=True)
        except FileNotFoundError:
            self.send_error(404)
            return

        media_root = (FRONTEND / "media").resolve()
        if media_root not in resolved.parents:
            self.send_error(403)
            return

        self.path = "/" + str(resolved.relative_to(FRONTEND)) if FRONTEND in resolved.parents else str(resolved)
        self.send_response(200)
        self.send_header("Content-Type", "image/jpeg")
        self.send_header("Cache-Control", "public, max-age=86400")
        data = resolved.read_bytes()
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        if not head_only:
            self.wfile.write(data)


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Run the ScanCar local backend/frontend server")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8787)
    args = parser.parse_args()

    server = ThreadingHTTPServer((args.host, args.port), ScanCarHandler)
    print(f"ScanCar running at http://{args.host}:{args.port}")
    server.serve_forever()


if __name__ == "__main__":
    main()
