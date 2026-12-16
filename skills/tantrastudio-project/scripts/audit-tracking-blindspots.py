#!/usr/bin/env python3
"""Report static-site pages that carry instrumentation but cannot send anything.

The failure this catches: a page loads the analytics bundle (which writes events to
`window.posthog` AND to a local `window.__events` array) but never loads the SDK init
snippet. With no snippet `posthog` is undefined, so every event is pushed to the local
array and dies with the tab. The page still renders, still has data-track hooks, and
logs nothing anywhere - it simply never reports.

Usage:
    audit-tracking-blindspots.py <site-dir> [--analytics assets/analytics.js]
                                            [--track-attr data-track]

Exit code 1 if any page is blind, so it doubles as a CI check. Run it as a negative
control too: delete the snippet from one page and confirm this fails.
"""

import argparse
import collections
import glob
import os
import re
import sys


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("site")
    ap.add_argument("--analytics", default="assets/analytics.js",
                    help="analytics bundle src substring pages are expected to load")
    ap.add_argument("--track-attr", default="data-track",
                    help="attribute that signals someone intended to track a click")
    args = ap.parse_args()

    rows = []
    for path in sorted(glob.glob(os.path.join(args.site, "**", "*.html"), recursive=True)):
        html = open(path, encoding="utf-8", errors="replace").read()
        rel = "/" + os.path.relpath(path, args.site)
        rows.append((
            rel,
            args.analytics in html,
            "posthog.init(" in html,          # key-agnostic: the snippet always calls init
            len(re.findall(re.escape(args.track_attr) + "=", html)),
        ))

    print(f"{len(rows)} html file(s) under {args.site}\n")
    print("analytics / sdk  ->  pages")
    for (a, s), n in sorted(collections.Counter((r[1], r[2]) for r in rows).items()):
        print(f"  analytics={a!s:5} sdk={s!s:5} -> {n}")

    blind = [r for r in rows if r[1] and not r[2]]
    print(f"\n=== BLIND: loads analytics, no SDK snippet, nothing is sent ({len(blind)}) ===")
    for rel, _, _, tracked in blind:
        print(f"  {rel:56} intent-hooks={tracked}")

    dead_hooks = [r for r in rows if r[3] and not r[2]]
    if dead_hooks:
        print(f"\n=== pages with tracking hooks that can never report ({len(dead_hooks)}) ===")
        for rel, _, _, tracked in dead_hooks:
            print(f"  {rel:56} {args.track_attr}={tracked}")

    silent_pageview = [r for r in rows if r[2] and not r[1]]
    if silent_pageview:
        print(f"\n=== SDK but no analytics bundle: page views only, no click layer ({len(silent_pageview)}) ===")
        for rel, _, _, tracked in silent_pageview:
            print(f"  {rel:56} intent-hooks={tracked}")

    if blind:
        print("\nFIX: emit the snippet from the page generator (one shared helper), never by hand,"
              "\n     and assert the pairing in CI - both directions.")
        return 1
    print("\nOK - every page that loads the analytics bundle also loads the SDK snippet.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
