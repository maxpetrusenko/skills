#!/usr/bin/env python3
"""Tiny Basic Auth reverse proxy that updates a touch file on successful requests.

Designed for short-lived local preview/dashboard tunnels. Not a production proxy.
"""
from __future__ import annotations

import argparse
import base64
import http.client
import os
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

HOP_BY_HOP = {
    "connection", "keep-alive", "proxy-authenticate", "proxy-authorization",
    "te", "trailers", "transfer-encoding", "upgrade",
}


def parse_hostport(value: str) -> tuple[str, int]:
    host, sep, port = value.rpartition(":")
    if not sep:
        raise SystemExit(f"--listen must be host:port, got {value!r}")
    return host, int(port)


class Proxy(BaseHTTPRequestHandler):
    server_version = "HermesTempProxy/0.1"

    def log_message(self, fmt: str, *args) -> None:
        line = f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} {self.client_address[0]} {fmt % args}\n"
        log_file = getattr(self.server, "log_file", None)
        if log_file:
            os.makedirs(os.path.dirname(os.path.abspath(log_file)), exist_ok=True)
            with open(log_file, "a", encoding="utf-8") as f:
                f.write(line)
        else:
            sys.stderr.write(line)

    def _authorized(self) -> bool:
        expected = getattr(self.server, "expected_auth")
        return self.headers.get("Authorization") == expected

    def _auth_challenge(self) -> None:
        self.send_response(401)
        self.send_header("WWW-Authenticate", 'Basic realm="Hermes temporary preview"')
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write(b"Authentication required\n")

    def do_HEAD(self) -> None:  # noqa: N802
        self._proxy(with_body=False)

    def do_GET(self) -> None:  # noqa: N802
        self._proxy(with_body=True)

    def do_POST(self) -> None:  # noqa: N802
        self._proxy(with_body=True)

    def do_PUT(self) -> None:  # noqa: N802
        self._proxy(with_body=True)

    def do_PATCH(self) -> None:  # noqa: N802
        self._proxy(with_body=True)

    def do_DELETE(self) -> None:  # noqa: N802
        self._proxy(with_body=True)

    def _proxy(self, with_body: bool = True) -> None:
        if not self._authorized():
            self._auth_challenge()
            return

        touch_file = getattr(self.server, "touch_file", None)
        if touch_file:
            os.makedirs(os.path.dirname(os.path.abspath(touch_file)), exist_ok=True)
            with open(touch_file, "w", encoding="utf-8") as f:
                f.write(time.strftime("%Y-%m-%dT%H:%M:%SZ\n", time.gmtime()))

        target = getattr(self.server, "target")
        parsed = urlparse(target)
        conn_cls = http.client.HTTPSConnection if parsed.scheme == "https" else http.client.HTTPConnection
        port = parsed.port or (443 if parsed.scheme == "https" else 80)
        conn = conn_cls(parsed.hostname, port, timeout=30)

        body = None
        if self.command in {"POST", "PUT", "PATCH"}:
            n = int(self.headers.get("Content-Length") or 0)
            body = self.rfile.read(n) if n else None

        path = self.path
        headers = {k: v for k, v in self.headers.items() if k.lower() not in HOP_BY_HOP and k.lower() != "authorization"}
        headers["Host"] = parsed.netloc
        try:
            conn.request(self.command, path, body=body, headers=headers)
            resp = conn.getresponse()
            data = resp.read() if with_body else b""
            self.send_response(resp.status, resp.reason)
            for k, v in resp.getheaders():
                if k.lower() not in HOP_BY_HOP:
                    self.send_header(k, v)
            self.end_headers()
            if with_body and data:
                self.wfile.write(data)
        except Exception as e:
            self.send_response(502)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write(f"Bad gateway: {e}\n".encode())
        finally:
            conn.close()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--listen", required=True, help="host:port to listen on, e.g. 127.0.0.1:9120")
    ap.add_argument("--target", required=True, help="target origin, e.g. http://127.0.0.1:9119")
    ap.add_argument("--user", required=True)
    ap.add_argument("--password", required=True)
    ap.add_argument("--touch-file", required=True)
    ap.add_argument("--log-file")
    args = ap.parse_args()

    host, port = parse_hostport(args.listen)
    token = base64.b64encode(f"{args.user}:{args.password}".encode()).decode()
    server = ThreadingHTTPServer((host, port), Proxy)
    server.target = args.target.rstrip("/")
    server.expected_auth = f"Basic {token}"
    server.touch_file = args.touch_file
    server.log_file = args.log_file
    print(f"listening http://{host}:{port} -> {server.target}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
