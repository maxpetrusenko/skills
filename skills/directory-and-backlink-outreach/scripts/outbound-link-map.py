#!/usr/bin/env python3
"""Map the outbound link graph across a set of properties you own.

Answers "which of our sites already link to a sibling, which are dead ends, and which
are not serving at all" by fetching each property and extracting its outbound
hostnames, so a cross-link proposal is measured instead of assumed.

Usage:
    outbound-link-map.py sites.json [--json graph.json]
    outbound-link-map.py --json graph.json maxpetrusenko.com=https://www.maxpetrusenko.com/

sites.json: {"maxpetrusenko.com": "https://www.maxpetrusenko.com/", ...}

Read-only probe; always exits 0. A property that fails to fetch is reported on its
own line, never silently dropped - a 503 is itself a finding, because a property
that is down can neither host nor receive a link.
"""

import argparse
import concurrent.futures as cf
import json
import re
import socket
import ssl
import sys
import urllib.request

socket.setdefaulttimeout(20)
_CTX = ssl.create_default_context()
_CTX.check_hostname = False
_CTX.verify_mode = ssl.CERT_NONE
UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0 Safari/537.36"
)
# third-party noise that is never a sibling link
SKIP = re.compile(
    r"(fonts\.googleapis|fonts\.gstatic|google-analytics|googletagmanager|"
    r"cloudflareinsights|gstatic|w3\.org|schema\.org|localhost|127\.0\.0\.1)"
)


def host_of(url):
    m = re.match(r"https?://([^/]+)", url)
    return m.group(1).lower().removeprefix("www.") if m else ""


def fetch(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": UA, "Accept": "text/html,*/*"}
    )
    with urllib.request.urlopen(req, context=_CTX) as r:
        return r.status, r.read(800_000).decode("utf-8", "replace")


def probe(item):
    name, url = item
    rec = {
        "name": name,
        "url": url,
        "status": None,
        "title": None,
        "canonical": None,
        "outbound": [],
        "siblings_out": [],
        "error": None,
    }
    try:
        status, html = fetch(url)
        rec["status"] = status
        t = re.findall(r"<title[^>]*>(.*?)</title>", html, re.S | re.I)
        rec["title"] = re.sub(r"\s+", " ", t[0]).strip()[:120] if t else None
        c = re.findall(
            r'<link[^>]+rel=["\']canonical["\'][^>]*href=["\']([^"\']+)', html, re.I
        )
        rec["canonical"] = c[0] if c else None
        rec["outbound"] = sorted(
            {
                host_of(h)
                for h in re.findall(r'href=["\'](https?://[^"\']+)', html, re.I)
                if host_of(h) and not SKIP.search(h)
            }
        )
    except Exception as e:  # a failed fetch is a finding, not a crash
        rec["error"] = f"{type(e).__name__}: {e}"
    return rec


def is_sibling(host, names):
    return any(
        host == n or host.endswith("." + n) or n.endswith("." + host) for n in names
    )


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("sites", nargs="*", help="name=url pairs, or one JSON file path")
    ap.add_argument("--json", dest="out", help="write the full graph here")
    args = ap.parse_args(argv)

    if len(args.sites) == 1 and "=" not in args.sites[0]:
        sites = json.load(open(args.sites[0]))
    else:
        sites = dict(p.split("=", 1) for p in args.sites)
    if not sites:
        sys.exit("no sites given; pass name=url pairs or a JSON file")

    with cf.ThreadPoolExecutor(max_workers=min(8, len(sites))) as ex:
        recs = list(ex.map(probe, sites.items()))

    names = {n.lower().removeprefix("www.") for n in sites}
    names |= {host_of(u) for u in sites.values()}
    for rec in recs:
        rec["siblings_out"] = [h for h in rec["outbound"] if is_sibling(h, names)]

    print(f"{'SITE':28} {'HTTP':6} {'SIB':4} OUTBOUND")
    print("-" * 100)
    for r in recs:
        status = str(r["status"]) if r["status"] else (r["error"] or "?")[:18]
        print(
            f"{r['name']:28} {status:6} {len(r['siblings_out']):<4} "
            f"{', '.join(r['outbound'][:7])[:80]}"
        )

    print("\n=== sibling links found (site -> sibling) ===")
    for r in recs:
        if r["siblings_out"]:
            print(f"  {r['name']} -> {r['siblings_out']}")

    dead = [r for r in recs if not r["siblings_out"] and not r["error"]]
    if dead:
        print("\n=== dead ends (no sibling link out) ===")
        for r in dead:
            print(f"  {r['name']}")

    bad = [r for r in recs if r["error"] or (r["status"] and r["status"] >= 400)]
    if bad:
        print("\n=== not serving (cannot host or receive a link yet) ===")
        for r in bad:
            print(f"  {r['name']}: status={r['status']} err={r['error']}")

    if args.out:
        json.dump(recs, open(args.out, "w"), indent=2)
        print(f"\nwrote {args.out}")


if __name__ == "__main__":
    main()
