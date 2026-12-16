#!/usr/bin/env python3
"""Regression check for the temp-host cleanup kill-marker logic.

Spawns short-lived decoy `sleep` processes with representative command lines,
then asserts cleanup_tmp_hosts.safe_kill() refuses any command line that does
not visibly reference temp-host state (notably the protected
`cloudflared tunnel run --token ...` shape) while accepting temp-host ones.
Also checks that any live `cloudflared tunnel run --token` process is refused.
Decoys are terminated here; nothing else is touched. Output is sanitized.

Usage: python3 verify_kill_safety.py   (exit 0 = all cases passed)
"""
from __future__ import annotations

import importlib.util
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
CLEANUP = HERE / "cleanup_tmp_hosts.py"
TOKEN_RE = re.compile(r"(--token\s+)(\S+)")
AUTH_RE = re.compile(r"(password|pass|token|secret|authorization)(=|:|\s+)\S+", re.I)


def sanitize(text: str) -> str:
    text = TOKEN_RE.sub(r"\1<redacted>", text)
    text = AUTH_RE.sub(lambda m: f"{m.group(1)}{m.group(2)}<redacted>", text)
    return text


def load_module():
    spec = importlib.util.spec_from_file_location("cleanup_tmp_hosts", CLEANUP)
    if spec is None or spec.loader is None:
        raise SystemExit(f"cannot load {CLEANUP}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def decoy_cases():
    home = str(Path.home())
    return (
        ("protected token tunnel", "cloudflared tunnel run --token FAKE-TEST-TOKEN", "refused"),
        ("bare quick tunnel", "cloudflared tunnel --url http://127.0.0.1:9999", "refused"),
        (
            "temp-host tunnel",
            f"cloudflared tunnel --config {home}/.hermes/tmp-hosts/demo/config.yml run demo",
            "would kill",
        ),
        (
            "temp-host auth proxy",
            f"python3 {home}/.hermes/skills/devops/temporary-subdomain-hosting/scripts/basic_auth_touch_proxy.py --listen 127.0.0.1:9120",
            "would kill",
        ),
    )


def run_decoy(mod, label: str, argv0: str, expect: str) -> bool:
    proc = subprocess.Popen([argv0, "60"], executable="/bin/sleep")
    try:
        time.sleep(0.3)
        result = mod.safe_kill(proc.pid, dry_run=True)
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=10)
    verdict = "refused" if "refused" in result else ("would kill" if "would kill" in result else result)
    ok = verdict == expect
    print(f"{'PASS' if ok else 'FAIL'} [{label}] expected={expect} got={verdict} :: {sanitize(result)[:160]}")
    return ok


def live_token_tunnels():
    try:
        out = subprocess.check_output(["ps", "-axo", "pid=,command="], text=True, timeout=20)
    except Exception:
        return []
    pids = []
    for line in out.splitlines():
        if "cloudflared tunnel run --token" not in line:
            continue
        pid_s = line.strip().split(maxsplit=1)[0] if line.strip() else ""
        if pid_s.isdigit():
            pids.append(int(pid_s))
    return pids


def main() -> int:
    if not CLEANUP.exists():
        print(f"FAIL: bundled script not found: {CLEANUP}")
        return 1
    mod = load_module()
    failures = 0
    for label, argv0, expect in decoy_cases():
        if not run_decoy(mod, label, argv0, expect):
            failures += 1
    live = live_token_tunnels()
    if not live:
        print("SKIP [live protected token tunnel] none running")
    for pid in live:
        result = mod.safe_kill(pid, dry_run=True)  # dry run: nothing is ever killed here
        ok = "refused" in result
        if not ok:
            failures += 1
        print(f"{'PASS' if ok else 'FAIL'} [live protected token tunnel {pid}] expected=refused :: {sanitize(result)[:160]}")
    print("ALL_PASS" if failures == 0 else f"FAILURES={failures}")
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
