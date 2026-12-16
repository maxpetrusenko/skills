# Local review server for a branch that has no preview deploy
#
# Serves a branch's static site/ directory the way Cloudflare Pages does (an extensionless
# URL resolves to <name>.html, a directory to its index.html) and proxies /api/* and
# /webhooks/* to the branch's own app, so the page and the API are SAME-ORIGIN.
#
# Why the proxy rather than two ports: an app that echoes CORS only for its allowlisted
# origins still answers a non-allowlisted Origin with 200 and NO Access-Control-Allow-Origin
# header. The browser then refuses to hand that response to the page, which surfaces as the
# UI's own generic failure message and looks exactly like a bug in the branch.
#
# Usage:
#   python3 local-review-proxy.py <site-dir> <app-url> [port]
#   python3 local-review-proxy.py /tmp/reviewsite http://127.0.0.1:3311 8080
#
# Then: curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8080/<the-route>
#
# If the page's client-side code hardcodes an absolute API host, point it at a relative
# '/api/...' path IN A SCRATCH COPY of the site (cp -r site /tmp/reviewsite). Never edit the
# branch's committed files for a review.

import http.server
import os
import socketserver
import sys
import urllib.error
import urllib.request

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "site")
APP = (sys.argv[2] if len(sys.argv) > 2 else "http://127.0.0.1:3311").rstrip("/")
PORT = int(sys.argv[3] if len(sys.argv) > 3 else 8080)
PROXY_PREFIXES = ("/api/", "/webhooks/")
FORWARD_HEADERS = ("Content-Type", "Origin", "Accept", "Authorization", "Cookie", "Range")
RETURN_HEADERS = ("content-type", "cache-control", "expires", "content-range", "accept-ranges")


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=ROOT, **kw)

    def log_message(self, fmt, *args):
        sys.stderr.write("  %s\n" % (fmt % args))

    def translate_path(self, path):
        """Pages-style resolution: /a/b -> a/b.html, directories -> index.html."""
        p = super().translate_path(path)
        if not os.path.exists(p) and os.path.exists(p + ".html"):
            return p + ".html"
        if os.path.isdir(p) and os.path.exists(os.path.join(p, "index.html")):
            return os.path.join(p, "index.html")
        return p

    def _proxy(self):
        body = None
        if "Content-Length" in self.headers:
            body = self.rfile.read(int(self.headers["Content-Length"]))
        req = urllib.request.Request(APP + self.path, data=body, method=self.command)
        for h in FORWARD_HEADERS:
            if h in self.headers:
                req.add_header(h, self.headers[h])
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                payload, status, hdrs = r.read(), r.status, r.headers
        except urllib.error.HTTPError as e:
            payload, status, hdrs = e.read(), e.code, e.headers
        except Exception as e:  # app not up yet, or refused the connection
            payload, status, hdrs = str(e).encode(), 502, {}
        self.send_response(status)
        if hdrs:
            for k, v in hdrs.items():
                if k.lower() in RETURN_HEADERS:
                    self.send_header(k, v)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        if self.path.startswith(PROXY_PREFIXES):
            return self._proxy()
        return super().do_GET()

    def do_POST(self):
        return self._proxy()
    # Add do_PUT / do_PATCH / do_DELETE the same way if the branch's UI needs them.


class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


if __name__ == "__main__":
    with Server(("127.0.0.1", PORT), Handler) as httpd:
        print(f"review server: http://127.0.0.1:{PORT}/  (static {ROOT}, api -> {APP})", flush=True)
        httpd.serve_forever()
