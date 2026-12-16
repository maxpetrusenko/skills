#!/usr/bin/env python3
"""Measure layout geometry in a viewport-pinned headless Chrome, over raw CDP.

Use when a UI complaint is geometric (a panel clipped off an edge, a dialog not
centred, a control off-viewport) and a screenshot cannot answer it: screenshots
show the symptom, never the number, and never the fixed state.

Needs `websockets` (installed on Max's Mac). Plain `websocket` / `websocket-client`
is NOT installed, so do not import it here.

Example:
    python3 cdp-measure.py http://127.0.0.1:3323/practitioners --width 900 --height 700 \
      --cookie tantra-auth-token=<token> \
      --local-storage tantra-supabase-access-token=<token> \
      --click-regex invite --selector "[role=dialog]"

Prints one JSON object: {url, title, viewport, log, results:{selector: measurement}}.
Each measurement carries radius of truth: position, left/right/top/bottom, width,
height, inside (all edges within the viewport), centred (horizontal centre within
2px of the viewport centre), scrollWidth/scrollHeight (clipping inside itself).
"""

import argparse
import json
import subprocess
import sys
import time
import urllib.request

from websockets.sync.client import connect

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

MEASURE_JS = """
(() => {
  const el = document.querySelector(%s);
  if (!el) return {missing: true};
  const r = el.getBoundingClientRect();
  const cs = getComputedStyle(el);
  const vw = window.innerWidth, vh = window.innerHeight;
  return {
    position: cs.position, left: Math.round(r.left), right: Math.round(r.right),
    top: Math.round(r.top), bottom: Math.round(r.bottom),
    width: Math.round(r.width), height: Math.round(r.height),
    inside: r.left >= -0.5 && r.right <= vw + 0.5 && r.top >= -0.5 && r.bottom <= vh + 0.5,
    centred: Math.abs((r.left + r.right) / 2 - vw / 2) <= 2,
    viewport: {width: vw, height: vh},
    scrollWidth: el.scrollWidth, scrollHeight: el.scrollHeight,
  };
})()
"""


def debugger_url(port):
    for _ in range(40):
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/json", timeout=2) as r:
                for t in json.load(r):
                    if t.get("type") == "page" and t.get("webSocketDebuggerUrl"):
                        return t["webSocketDebuggerUrl"]
        except Exception:
            pass
        time.sleep(0.5)
    raise SystemExit(f"no page target on :{port} — is Chrome up with --remote-debugging-port={port}?")


class CDP:
    """Minimal request/response CDP client; events are ignored."""

    def __init__(self, ws):
        self.ws = ws
        self.n = 0

    def send(self, method, **params):
        self.n += 1
        mid = self.n
        self.ws.send(json.dumps({"id": mid, "method": method, "params": params}))
        while True:
            msg = json.loads(self.ws.recv(timeout=30))
            if msg.get("id") == mid:
                if "error" in msg:
                    raise SystemExit(f"CDP {method} failed: {msg['error']}")
                return msg.get("result", {})

    def evaluate(self, expression):
        res = self.send(
            "Runtime.evaluate",
            expression=expression,
            returnByValue=True,
            awaitPromise=True,
        )
        return res.get("result", {}).get("value")


def js_string(value):
    return json.dumps(value)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("--port", type=int, default=9333)
    ap.add_argument("--width", type=int, default=900)
    ap.add_argument("--height", type=int, default=700)
    ap.add_argument("--profile-dir", default="/tmp/chrome-cdp-measure")
    ap.add_argument("--no-launch", action="store_true", help="use a Chrome already on --port")
    ap.add_argument("--cookie", action="append", default=[], help="name=value (auth cookie)")
    ap.add_argument("--local-storage", action="append", default=[], help="key=value")
    ap.add_argument("--click-regex", action="append", default=[], help="click first button whose text matches (case-insensitive)")
    ap.add_argument("--selector", action="append", default=[], help="CSS selector to measure")
    ap.add_argument("--eval", action="append", default=[], help="extra JS expression, printed under its own key")
    ap.add_argument("--settle", type=float, default=2.0)
    args = ap.parse_args()

    chrome = None
    if not args.no_launch:
        chrome = subprocess.Popen(
            [CHROME, "--headless=new", f"--remote-debugging-port={args.port}",
             f"--window-size={args.width},{args.height}", f"--user-data-dir={args.profile_dir}",
             "--no-first-run", "--no-default-browser-check", "dummy://"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )

    log = []
    try:
        with connect(debugger_url(args.port), max_size=None) as ws:
            cdp = CDP(ws)
            cdp.send("Page.enable")
            cdp.send("Runtime.enable")
            # Pin the viewport: the whole point — reproduce the width the user saw.
            cdp.send("Emulation.setDeviceMetricsOverride", width=args.width, height=args.height,
                     deviceScaleFactor=1, mobile=False)
            cdp.send("Page.navigate", url=args.url)
            time.sleep(args.settle)
            log.append("navigated")

            if args.cookie or args.local_storage:
                for c in args.cookie:
                    name, _, value = c.partition("=")
                    cdp.evaluate(f"document.cookie = {js_string(name + '=' + value + '; Path=/; SameSite=Lax')}; 'ok'")
                for item in args.local_storage:
                    key, _, value = item.partition("=")
                    cdp.evaluate(f"localStorage.setItem({js_string(key)}, {js_string(value)}); 'ok'")
                cdp.evaluate("location.reload(); 'ok'")
                time.sleep(args.settle)
                log.append("auth set + reloaded")

            for pattern in args.click_regex:
                clicked = cdp.evaluate(
                    "(() => { const re = new RegExp(%s, 'i');"
                    " const b = Array.from(document.querySelectorAll('button,a')).find(x => re.test(x.innerText || ''));"
                    " if (!b) return null; b.click(); return b.innerText.trim().slice(0, 60); })()" % js_string(pattern)
                )
                log.append(f"click /{pattern}/i -> {clicked!r}")
                time.sleep(args.settle)

            results = {}
            for selector in args.selector:
                results[selector] = cdp.evaluate(MEASURE_JS % js_string(selector))
            for expr in args.eval:
                results[expr] = cdp.evaluate(expr)

            out = {
                "url": cdp.evaluate("location.href"),
                "title": cdp.evaluate("document.title"),
                "viewport": {"width": args.width, "height": args.height},
                "log": log,
                "results": results,
            }
            print(json.dumps(out, indent=2, sort_keys=True))
    finally:
        if chrome is not None:
            chrome.terminate()
            try:
                chrome.wait(timeout=10)
            except Exception:
                chrome.kill()

    return 0


if __name__ == "__main__":
    sys.exit(main())
