#!/usr/bin/env python3
"""Non-mutating PostHog capability probe.

Reports which read endpoints a key can reach and which write scopes it carries, without creating
anything. Nothing it prints contains the key.

Usage:
  POSTHOG_QUERY_API_KEY=phx_... python3 posthog_probe.py 561831
  python3 posthog_probe.py 561831 --doppler api_keys/prd

Exit code 0 even when scopes are missing; the report is the output.
"""
import argparse
import json
import os
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

HOST = "https://us.posthog.com"

# PATCH on a non-existent id: 403 = scope absent, 404 = scope present, nothing created.
READS = [
    ("GET", "project:read", "/api/projects/{p}/"),
    ("GET", "insight:read", "/api/projects/{p}/insights/"),
    ("GET", "dashboard:read", "/api/projects/{p}/dashboards/"),
    ("GET", "session_recording:read", "/api/projects/{p}/session_recordings/"),
    ("GET", "event_definitions:read", "/api/projects/{p}/event_definitions/"),
    ("GET", "property_definitions:read", "/api/projects/{p}/property_definitions/"),
    ("GET", "person:read", "/api/projects/{p}/persons/"),
    ("GET", "annotation:read", "/api/projects/{p}/annotations/"),
    ("GET", "cohort:read", "/api/projects/{p}/cohorts/"),
    ("GET", "action:read", "/api/projects/{p}/actions/"),
    ("GET", "feature_flag:read", "/api/projects/{p}/feature_flags/"),
    ("GET", "experiment:read", "/api/projects/{p}/experiments/"),
    ("PATCH", "annotation:write", "/api/projects/{p}/annotations/999999999/"),
    ("PATCH", "insight:write", "/api/projects/{p}/insights/999999999/"),
    ("PATCH", "dashboard:write", "/api/projects/{p}/dashboards/999999999/"),
    ("PATCH", "feature_flag:write", "/api/projects/{p}/feature_flags/999999999/"),
    ("PATCH", "experiment:write", "/api/projects/{p}/experiments/999999999/"),
    ("PATCH", "cohort:write", "/api/projects/{p}/cohorts/999999999/"),
]


def resolve_key(doppler):
    key = os.environ.get("POSTHOG_QUERY_API_KEY")
    if key:
        return key, "env"
    if doppler:
        project, _, config = doppler.partition("/")
        out = subprocess.run(
            ["doppler", "secrets", "get", "POSTHOG_QUERY_API_KEY",
             "--project", project, "--config", config, "--plain"],
            capture_output=True, text=True, timeout=30,
        )
        if out.stdout.strip():
            return out.stdout.strip(), f"doppler:{project}/{config}"
    print("no POSTHOG_QUERY_API_KEY in env and no --doppler given", file=sys.stderr)
    sys.exit(2)


def call(path, key, method="GET", body=None):
    req = urllib.request.Request(
        HOST + path,
        data=json.dumps(body).encode() if body is not None else None,
        method=method,
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            t = r.read().decode()
            return r.status, (json.loads(t) if t.strip() else {})
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read().decode())
        except Exception:
            return e.code, {}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project_id")
    ap.add_argument("--doppler", help="project/config to read the key from")
    a = ap.parse_args()
    key, src = resolve_key(a.doppler)
    if key.startswith("phx_"):
        kind = "phx_ personal"
    elif key.startswith("phs_"):
        kind = "phs_ project secret (cannot query yet)"
    else:
        kind = key[:4] + " (not a PostHog API key)"
    print(f"key: {kind} from {src} (len {len(key)})")

    st, d = call(f"/api/projects/{a.project_id}/", key)
    if st == 200:
        print(f"project: {d.get('name')} | tz {d.get('timezone')} | ingested_event {d.get('ingested_event')}")
    else:
        print(f"project read -> HTTP {st} {str(d)[:120]}")

    print(f"\n{'scope':26} {'http':>5}  verdict")
    print("-" * 62)
    for method, name, path in READS:
        url = path.format(p=a.project_id)
        if method == "GET":
            url += "?" + urllib.parse.urlencode({"limit": 1})
        st, d = call(url, key, method=method, body={"__probe__": True} if method == "PATCH" else None)
        if st == 200:
            n = d.get("count") if isinstance(d, dict) else None
            verdict = f"OK count={n}" if n is not None else "OK"
        elif st == 404:
            verdict = "GRANTED (write scope present)"
        elif st in (401, 403):
            verdict = "absent"
        else:
            verdict = f"HTTP {st} {str(d)[:60]}"
        print(f"{name:26} {st:>5}  {verdict}")

    st, d = call(f"/api/projects/{a.project_id}/query/", key, method="POST",
                 body={"query": {"kind": "HogQLQuery", "query": "SELECT 1"}})
    print(f"\n{'query:read':26} {st:>5}  {'OK (HogQLQuery)' if st == 200 else str(d)[:80]}")
    if st != 200:
        print("\nHogQL failed: a personal key (phx_) with query:read is required; "
              "phs_ project secret keys currently cannot query.")


if __name__ == "__main__":
    main()
