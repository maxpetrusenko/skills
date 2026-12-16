#!/usr/bin/env python3
"""Clean expired Hermes temporary host state directories.

This cleanup is conservative: it kills only recorded local PIDs whose command line
matches expected temp-host markers. Cloudflare DNS/tunnel deletion is intentionally
left to authenticated manual/API workflows because deleting the wrong tunnel would
be much worse than leaving a stale preview record.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import signal
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

SAFE_MARKERS = ("cloudflared tunnel", "basic_auth_touch_proxy.py", "tmp-hosts")


def parse_ts(value: str) -> float:
    value = value.replace("Z", "+00:00")
    return datetime.fromisoformat(value).timestamp()


def pid_cmd(pid: int) -> str:
    try:
        out = subprocess.check_output(["ps", "-p", str(pid), "-o", "command="], text=True).strip()
        return out
    except Exception:
        return ""


def safe_kill(pid: int, dry_run: bool) -> str:
    cmd = pid_cmd(pid)
    if not cmd:
        return f"pid {pid}: not running"
    if not any(marker in cmd for marker in SAFE_MARKERS):
        return f"pid {pid}: refused; command did not match temp-host markers: {cmd[:160]}"
    if dry_run:
        return f"pid {pid}: would kill {cmd[:160]}"
    try:
        os.kill(pid, signal.SIGTERM)
        return f"pid {pid}: SIGTERM {cmd[:160]}"
    except ProcessLookupError:
        return f"pid {pid}: gone"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(Path.home() / ".hermes" / "tmp-hosts"))
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--now", type=float, default=time.time())
    args = ap.parse_args()

    root = Path(args.root).expanduser()
    archive = root / "archive"
    reports: list[str] = []
    for state_path in sorted(root.glob("*/state.json")):
        if "archive" in state_path.parts:
            continue
        try:
            state = json.loads(state_path.read_text())
        except Exception as e:
            reports.append(f"{state_path}: unreadable state: {e}")
            continue
        ttl_hours = float(state.get("ttl_hours", 48))
        last_file = Path(str(state.get("last_hit_file", ""))).expanduser()
        basis = None
        basis_name = "created_at"
        if last_file.exists():
            basis = last_file.stat().st_mtime
            basis_name = "last_hit_at"
        elif state.get("created_at"):
            try:
                basis = parse_ts(str(state["created_at"]))
            except Exception:
                basis = state_path.stat().st_mtime
                basis_name = "state_mtime"
        else:
            basis = state_path.stat().st_mtime
            basis_name = "state_mtime"
        age_hours = (args.now - basis) / 3600
        name = state.get("name") or state_path.parent.name
        if age_hours <= ttl_hours:
            reports.append(f"{name}: keep; {basis_name} age {age_hours:.1f}h <= ttl {ttl_hours:.1f}h")
            continue
        reports.append(f"{name}: expire; {basis_name} age {age_hours:.1f}h > ttl {ttl_hours:.1f}h")
        for key in ("proxy_pid", "cloudflared_pid"):
            pid = state.get(key)
            if isinstance(pid, int) and pid > 0:
                reports.append("  " + safe_kill(pid, args.dry_run))
        if not args.dry_run:
            archive.mkdir(parents=True, exist_ok=True)
            dest = archive / f"{state_path.parent.name}-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}"
            shutil.move(str(state_path.parent), str(dest))
            reports.append(f"  archived -> {dest}")
    print("\n".join(reports) if reports else f"no temp hosts under {root}")


if __name__ == "__main__":
    main()
