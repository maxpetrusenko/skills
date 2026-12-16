#!/usr/bin/env python3
"""
Read-only macOS helper for P2P/copyright notice triage.

Usage:
  python3 p2p_notice_triage_macos.py \
    --release 'Game.of.Thrones.S01-08.LostFilm.AlexFilm.Dub.Eng.BDRip.1080p' \
    --title 'Game of Thrones' \
    --terms LostFilm AlexFilm S01-08 \
    --port 53290

It prints JSON evidence. It does not delete or modify files.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shlex
import subprocess
from pathlib import Path
from typing import Any


def run(cmd: list[str], timeout: int = 30) -> dict[str, Any]:
    try:
        p = subprocess.run(cmd, text=True, capture_output=True, timeout=timeout)
        return {"cmd": cmd, "returncode": p.returncode, "stdout": p.stdout, "stderr": p.stderr}
    except Exception as e:
        return {"cmd": cmd, "error": repr(e), "stdout": "", "stderr": ""}


def stat_record(p: Path, terms: list[str] | None = None) -> dict[str, Any]:
    try:
        st = p.stat()
        return {
            "path": str(p),
            "is_dir": p.is_dir(),
            "size": st.st_size,
            "mtime": dt.datetime.fromtimestamp(st.st_mtime).isoformat(timespec="seconds"),
            "terms": terms or [],
        }
    except Exception as e:
        return {"path": str(p), "error": repr(e), "terms": terms or []}


def bdecode(data: bytes, i: int = 0, depth: int = 0):
    if depth > 60:
        raise ValueError("bencode too deep")
    c = data[i : i + 1]
    if c == b"i":
        j = data.index(b"e", i)
        return int(data[i + 1 : j]), j + 1
    if c == b"l":
        arr = []
        i += 1
        while data[i : i + 1] != b"e":
            v, i = bdecode(data, i, depth + 1)
            arr.append(v)
        return arr, i + 1
    if c == b"d":
        d = {}
        i += 1
        while data[i : i + 1] != b"e":
            k, i = bdecode(data, i, depth + 1)
            v, i = bdecode(data, i, depth + 1)
            d[k] = v
        return d, i + 1
    if c.isdigit():
        j = data.index(b":", i)
        n = int(data[i:j])
        start = j + 1
        return data[start : start + n], start + n
    raise ValueError(f"bad bencode token at {i}: {c!r}")


def norm(x):
    if isinstance(x, bytes):
        try:
            return x.decode("utf-8")
        except Exception:
            return x.hex()[:120]
    if isinstance(x, dict):
        return {norm(k): norm(v) for k, v in x.items()}
    if isinstance(x, list):
        return [norm(v) for v in x]
    return x


def parse_utorrent_settings(path: Path) -> dict[str, Any] | None:
    if not path.exists():
        return None
    try:
        obj, end = bdecode(path.read_bytes())
        d = norm(obj)
        if not isinstance(d, dict):
            return {"path": str(path), "parsed_end": end, "type": type(d).__name__}
        keys = [
            "active_seeding_torrents",
            "count_seeding_torrents",
            "deleted_torrents_total_download",
            "deleted_torrents_total_upload",
            "prev_count_seeding_torrents",
            "prev_total_deleted_seeding_torrents_time",
            "save_path",
            "stats_timestamp",
        ]
        return {"path": str(path), "parsed_end": end, **{k: d.get(k) for k in keys if k in d}}
    except Exception as e:
        return {"path": str(path), "parse_error": repr(e)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--release", default="")
    ap.add_argument("--title", default="")
    ap.add_argument("--terms", nargs="*", default=[])
    ap.add_argument("--port", default="")
    ap.add_argument("--max-files", type=int, default=500_000)
    args = ap.parse_args()

    home = Path.home()
    terms = []
    for raw in [args.release, args.title, *args.terms, args.port]:
        raw = (raw or "").strip()
        if raw:
            terms.append(raw.lower())
    terms = list(dict.fromkeys(terms))

    report: dict[str, Any] = {
        "machine": {
            "user": os.getenv("USER"),
            "home": str(home),
            "pwd": os.getcwd(),
            "uname": run(["uname", "-a"])["stdout"].strip(),
            "sw_vers": run(["sw_vers"])["stdout"].strip(),
        },
        "queries": terms,
        "spotlight": [],
        "live_network": {},
        "installed_related_apps": [],
        "filename_hits": [],
        "metadata_content_hits": [],
        "torrent_app_state": {},
        "common_torrent_save_paths": [],
        "truncated": False,
    }

    for q in [args.release, args.title, " ".join(args.terms)]:
        q = (q or "").strip()
        if not q:
            continue
        r = run(["mdfind", q], timeout=60)
        lines = [x for x in r["stdout"].splitlines() if x][:50]
        report["spotlight"].append({"query": q, "hits": lines})

    proc_pat = "[u]Torrent|[T]ransmission|[q]Bittorrent|[d]eluge|[w]ebtorrent|[a]ria2|[s]tremio|[p]opcorn|[p]lex|[j]ellyfin|[e]mby"
    report["live_network"]["processes"] = run(["pgrep", "-afil", proc_pat])
    if args.port:
        report["live_network"]["port"] = run(["bash", "-lc", f"lsof -nP -iTCP:{shlex.quote(args.port)} -iUDP:{shlex.quote(args.port)} 2>/dev/null || true"])
    report["live_network"]["listeners_filtered"] = run([
        "bash",
        "-lc",
        "lsof -nP -iTCP -sTCP:LISTEN 2>/dev/null | awk 'NR==1 || /uTorrent|Transmission|qBittorrent|Deluge|Stremio|aria2|Plex|Jellyfin|Emby/' || true",
    ])

    for app_root in [Path("/Applications"), home / "Applications"]:
        if app_root.exists():
            for p in app_root.glob("*.app"):
                low = p.name.lower()
                if any(x in low for x in ["utorrent", "torrent", "stremio", "transmission", "deluge", "vuze", "bigly", "webtorrent", "plex", "jellyfin", "emby"]):
                    report["installed_related_apps"].append(stat_record(p))

    scan_roots = [home / "Downloads", home / "Movies", home / "Desktop", home / "Documents", home / "Public", Path("/Users/Shared")]
    vol = Path("/Volumes")
    if vol.exists():
        for p in vol.iterdir():
            if p.is_dir() and p.name not in {"Macintosh HD", "Recovery", "Preboot"}:
                scan_roots.append(p)

    metadata_ext = {".torrent", ".magnet", ".resume", ".fastresume", ".dat", ".json", ".plist", ".txt", ".conf", ".ini", ".sqlite", ".db"}
    skip = {".git", "node_modules", ".venv", "venv", "__pycache__", "Library", "Applications", ".Trash", "Google Drive"}
    count = 0
    for root in scan_roots:
        if not root.exists():
            continue
        for dirpath, dirnames, filenames in os.walk(root, topdown=True):
            dirnames[:] = [d for d in dirnames if d not in skip and not d.startswith(".")]
            if "/Desktop/Projects" in dirpath:
                dirnames[:] = []
                filenames = []
            for name in filenames:
                count += 1
                if count > args.max_files:
                    report["truncated"] = True
                    break
                p = Path(dirpath) / name
                low = str(p).lower()
                hits = [t for t in terms if t and t in low]
                if hits:
                    report["filename_hits"].append(stat_record(p, hits))
                if p.suffix.lower() in metadata_ext:
                    try:
                        st = p.stat()
                        if st.st_size <= 20_000_000:
                            data = p.read_bytes().lower()
                            h = [t for t in terms if t and t.encode() in data]
                            if h:
                                report["metadata_content_hits"].append(stat_record(p, h))
                    except Exception:
                        pass
            if report["truncated"]:
                break
        if report["truncated"]:
            break

    ut_dir = home / "Library/Application Support/uTorrent Web"
    stremio_server = home / "Library/Application Support/stremio-server"
    report["torrent_app_state"]["utorrent_web_settings"] = parse_utorrent_settings(ut_dir / "settings.dat")
    for p in [ut_dir, stremio_server, home / "Library/Application Support/Smart Code ltd/Stremio"]:
        if p.exists():
            report["torrent_app_state"][str(p)] = stat_record(p)
    for p in [home / "Downloads/Torrents", home / "Library/Application Support/stremio-server/stremio-cache"]:
        if p.exists():
            entries = []
            try:
                for child in sorted(p.rglob("*"), key=lambda x: x.stat().st_mtime if x.exists() else 0, reverse=True)[:100]:
                    entries.append(stat_record(child))
            except Exception as e:
                entries.append({"error": repr(e)})
            report["common_torrent_save_paths"].append({"path": str(p), "entries": entries})

    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
