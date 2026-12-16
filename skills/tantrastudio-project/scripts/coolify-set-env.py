#!/usr/bin/env python3
"""Set Coolify application env vars WITHOUT ever putting a secret in argv or on disk.

Why: `coolify app env create <uuid> --key K --value "$SECRET"` exposes the value in the
process argv. This reads the app's API token from the Coolify CLI's own config and POSTs
the value in a JSON body, and can pull a value straight out of Doppler by key name.

Usage:
  python3 coolify-set-env.py --app <app-uuid> \
      --set NOTION_TICKET_DB_ID=113272b5-... \
      --secret NOTION_TOKEN_API_MCP \
      --secret NOTION_TOKEN_API_MCP=NOTION_TOKEN_API_MCP \
      [--doppler-project api_keys] [--doppler-config dev] [--context contabo-coolify] \
      [--dry-run]

Prints key names, HTTP statuses and the verify-readback only. Never prints a value.
"""
import argparse
import json
import pathlib
import subprocess
import sys
import urllib.error
import urllib.request

CFG = pathlib.Path.home() / ".config" / "coolify" / "config.json"


def coolify_context(name):
    cfg = json.loads(CFG.read_text())
    # the instances live under the top-level key "instances" (a list of name/fqdn/token)
    contexts = cfg if isinstance(cfg, list) else cfg.get("instances", cfg.get("contexts", []))
    for ctx in contexts:
        if ctx.get("name") == name:
            return ctx["fqdn"].rstrip("/"), ctx["token"]
    names = [c.get("name") for c in contexts]
    raise SystemExit(f"context {name!r} not found in {CFG}; available: {names}")


def from_doppler(key, project, config):
    out = subprocess.run(
        ["doppler", "secrets", "get", key, "-p", project, "-c", config, "--plain"],
        capture_output=True, text=True,
    )
    if out.returncode != 0:
        raise SystemExit(f"doppler read of {key!r} failed: {out.stderr.strip()[:200]}")
    value = out.stdout.strip()
    if not value:
        raise SystemExit(f"doppler key {key!r} is empty")
    return value


def put(base, token, app, key, value, dry_run):
    if dry_run:
        print(f"{key}: DRY-RUN (value length {len(value)})")
        return True
    body = json.dumps({
        "key": key, "value": value,
        "is_buildtime": True, "is_runtime": True,
        "is_literal": True, "is_preview": False,
    }).encode()
    req = urllib.request.Request(
        f"{base}/api/v1/applications/{app}/envs",
        data=body,
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            print(f"{key}: HTTP {r.status}")
            return True
    except urllib.error.HTTPError as e:
        print(f"{key}: HTTP {e.code} {e.read().decode()[:300]}")
        return False


def verify(app):
    """`coolify app env list` prints keys with values redacted -- safe readback."""
    out = subprocess.run(["coolify", "app", "env", "list", app], capture_output=True, text=True)
    keys = sorted({p.strip() for line in out.stdout.splitlines()
                   for p in line.split("\u2502") if p.strip() and p.strip().isupper()})
    print("verify-readback keys:", ", ".join(keys) or "(none parsed)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--app", required=True, help="Coolify application uuid")
    ap.add_argument("--context", default="contabo-coolify")
    ap.add_argument("--doppler-project", default="api_keys")
    ap.add_argument("--doppler-config", default="dev")
    ap.add_argument("--set", action="append", default=[], metavar="KEY=VALUE",
                    help="plain (non-secret) value")
    ap.add_argument("--secret", action="append", default=[], metavar="ENVKEY[=DOPPLERKEY]",
                    help="pull the value from Doppler and treat it as a secret")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    items = []
    for pair in args.set:
        if "=" not in pair:
            raise SystemExit(f"--set needs KEY=VALUE, got {pair!r}")
        k, v = pair.split("=", 1)
        items.append((k, v, False))
    for pair in args.secret:
        env_key, _, doppler_key = pair.partition("=")
        items.append((env_key, from_doppler(doppler_key or env_key,
                                           args.doppler_project, args.doppler_config), True))
    if not items:
        raise SystemExit("nothing to set")

    base, token = coolify_context(args.context)
    print(f"coolify context: {base}  app: {args.app}")
    ok = [put(base, token, args.app, k, v, args.dry_run) for k, v, _ in items]
    print(f"created {sum(ok)}/{len(ok)}")
    if not args.dry_run:
        verify(args.app)
    return 0 if all(ok) else 1


if __name__ == "__main__":
    sys.exit(main())
