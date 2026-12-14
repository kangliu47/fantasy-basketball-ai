"""Serve a fixed read-only dashboard on loopback behind the private Serve route."""

import argparse
import re
import socket
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib.resources import files
from pathlib import Path
from threading import BoundedSemaphore

from .contract import LOCAL_PORT
from .evidence import READ_ERRORS, Scope, load
from .page import render

CSP = (
    "default-src 'none'; style-src 'self'; "
    "base-uri 'none'; frame-ancestors 'none'; form-action 'none'"
)
THEME = "showcase-theme.css"
STYLES = "dashboard.css"
PUBLIC_HOST = re.compile(r"[a-z0-9-]+(?:\.[a-z0-9-]+)+\.ts\.net")


class DashboardServer(ThreadingHTTPServer):
    def __init__(self, port: int, host: str, scope: Scope):
        # Read just the fixed CSS assets. Each request uses this in-memory allowlist.
        package = files(__package__)
        theme = package / THEME
        if not theme.is_file():
            theme = Path(__file__).resolve().parents[2] / "docs" / THEME
        self.styles = {
            f"/{STYLES}": (package / STYLES).read_bytes(),
            f"/{THEME}": theme.read_bytes(),
        }
        self.scope = scope
        self.dashboard_slot = BoundedSemaphore()
        super().__init__(("127.0.0.1", port), DashboardHandler)
        bound = self.server_port
        self.hosts = {host, f"{host}:8443", f"127.0.0.1:{bound}"}

    def get_request(self) -> tuple[socket.socket, tuple[str, int]]:
        connection, address = super().get_request()
        connection.settimeout(5)
        return connection, address

    def handle_error(self, request: object, client_address: object) -> None:
        # Avoid logging request data, upstream errors or local paths.
        pass


class DashboardHandler(BaseHTTPRequestHandler):
    server: DashboardServer

    def log_message(self, format: str, *args: object) -> None:
        pass

    def send_error(self, code: int, message: str | None = None, explain: str | None = None) -> None:
        self._reply(code, b"Request unavailable.\n")

    def parse_request(self) -> bool:
        if not super().parse_request():
            return False
        if self.command not in {"GET", "HEAD"}:
            self._reply(405, b"Read-only dashboard.\n")
            return False
        hosts = self.headers.get_all("Host", [])
        lengths = self.headers.get_all("Content-Length", [])
        if (
            len(hosts) != 1
            or hosts[0].lower() not in self.server.hosts
            or lengths not in ([], ["0"])
            or "Transfer-Encoding" in self.headers
            or len(self.requestline.split()) != 3
        ):
            self.send_error(400)
            return False
        if (
            self.headers.get("Sec-Fetch-Site") == "cross-site"
            and self.headers.get("Sec-Fetch-Mode") != "navigate"
        ):
            self.send_error(403)
            return False
        return True

    def do_GET(self) -> None:
        # Use the original target so normalized double slashes and absolute URLs fail.
        target = self.requestline.split()[1]
        if target == "/health":
            self._reply(200, b"Pixel dashboard ready.\n")
        elif target in self.server.styles:
            self._reply(200, self.server.styles[target], "text/css")
        elif target == "/favicon.ico":
            self._reply(204, b"")
        elif target != "/":
            self.send_error(404)
        elif not self.server.dashboard_slot.acquire(blocking=False):
            self._reply(503, render(None, error=True), "text/html")
        else:
            try:
                try:
                    data = load(self.server.scope)
                except READ_ERRORS:
                    self._reply(503, render(None, error=True), "text/html")
                else:
                    self._reply(200, render(data), "text/html")
            finally:
                self.server.dashboard_slot.release()

    do_HEAD = do_GET

    def _reply(self, status: int, body: bytes, media_type: str = "text/plain") -> None:
        self.send_response_only(status)
        self.send_header("Content-Type", f"{media_type}; charset=utf-8")
        if status != 204:
            self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "private, no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Content-Security-Policy", CSP)
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Robots-Tag", "noindex, nofollow, noarchive")
        self.send_header("Connection", "close")
        if status == 405:
            self.send_header("Allow", "GET, HEAD")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=LOCAL_PORT)
    parser.add_argument("--host", required=True)
    parser.add_argument("--league", required=True, type=int)
    parser.add_argument("--season", required=True, type=int)
    parser.add_argument("--team", required=True, type=int)
    args = parser.parse_args()
    if not PUBLIC_HOST.fullmatch(args.host):
        parser.error("Provide the existing private Tailscale hostname.")
    if not (
        1024 <= args.port <= 65535
        and 2018 <= args.season <= 9999
        and args.league > 0
        and args.team > 0
    ):
        parser.error("Provide a valid loopback port and league, season and team numbers.")
    with DashboardServer(
        args.port, args.host, Scope(args.league, args.season, args.team)
    ) as server:
        server.serve_forever()


if __name__ == "__main__":
    main()
