"""Pool-staleness diagnostic for the x-bookmark-learning-scan pre-runner.

Run on a 0-actionable streak to confirm the lane is in state 3
(saturated, healthy idle) versus state 1 (filter over-matched) or
state 2 (pool itself is stale).

Usage:
    python3 pool_staleness_diagnostic.py
    # or with explicit paths:
    python3 pool_staleness_diagnostic.py \
        --pool-dir ~/.hermes/state/x-bookmarks \
        --seen ~/.hermes/state/x-bookmarks/seen_ids.json \
        --report-out /tmp/pool_staleness.txt

Reads:
    ~/.hermes/state/x-bookmarks/bookmarks-*.json  (last 5 by mtime)
    ~/.hermes/state/x-bookmarks/seen_ids.json     ({"ids": [...]} dict)

Writes:
    nothing by default; --report-out to save a snapshot

Returns exit code 0 always; the parent reads the body to decide
the next step. Field-tested on 2026-06-11.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


def md5_short(b: bytes, n: int = 10) -> str:
    return hashlib.md5(b).hexdigest()[:n]


def parse_created_at(item: dict) -> str:
    return item.get("createdAt") or item.get("created_at") or item.get("date") or ""


def load_pool_ids(items: list) -> set[str]:
    ids: set[str] = set()
    for it in items:
        iid = it.get("id") or it.get("tweet_id") or it.get("rest_id")
        if iid:
            ids.add(str(iid))
    return ids


def load_seen_ids(seen_path: Path) -> tuple[set[str], str]:
    """Return (ids_set, raw_shape) — raw_shape is one of:
       - 'dict_ids'      ({"ids": [...]})
       - 'list'          (bare list)
       - 'dict_other'    (dict with another top-level key)
       - 'unknown'
    """
    raw = json.loads(seen_path.read_text())
    if isinstance(raw, dict) and "ids" in raw:
        return set(str(x) for x in raw["ids"]), "dict_ids"
    if isinstance(raw, list):
        return set(str(x) for x in raw), "list"
    if isinstance(raw, dict):
        return set(), "dict_other"
    return set(), "unknown"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--pool-dir",
        default=str(Path.home() / ".hermes/state/x-bookmarks"),
        help="Directory containing bookmarks-*.json pool files",
    )
    ap.add_argument(
        "--seen",
        default=str(Path.home() / ".hermes/state/x-bookmarks/seen_ids.json"),
        help="Path to seen_ids.json (dict with 'ids' key)",
    )
    ap.add_argument("--report-out", default=None, help="Write report to this path")
    args = ap.parse_args()

    pool_dir = Path(args.pool_dir).expanduser()
    seen_path = Path(args.seen).expanduser()

    pools = sorted(pool_dir.glob("bookmarks-*.json"))
    if not pools:
        print(f"ERROR: no pool files in {pool_dir}", file=sys.stderr)
        return 1

    last5 = pools[-5:]
    lines: list[str] = []

    lines.append("=== Last 5 pool files (md5) ===")
    for p in last5:
        h = md5_short(p.read_bytes())
        lines.append(f"  {p.name}  md5={h}  size={p.stat().st_size}")

    newest = last5[-1]
    data = json.loads(newest.read_text())
    items = data if isinstance(data, list) else data.get("items") or data.get("bookmarks") or []

    times = sorted(parse_created_at(it) for it in items if parse_created_at(it))
    pool_ids = load_pool_ids(items)
    lines.append("")
    lines.append("=== Pool createdAt range ===")
    lines.append(f"  count:    {len(items)}")
    # Parse to datetime for proper chronological ordering; raw-string sort
    # is lexicographic ("Wed May 27" > "Wed Jun 10" because M > J in ASCII)
    # and would misreport the newest item on any pool whose months cross
    # boundaries.
    parsed_times: list[datetime] = []
    for t in times:
        try:
            parsed_times.append(datetime.strptime(t, "%a %b %d %H:%M:%S %z %Y"))
        except Exception:
            pass
    if parsed_times:
        chron_newest = max(parsed_times)
        chron_oldest = min(parsed_times)
        lines.append(f"  newest:   {chron_newest.strftime('%a %b %d %H:%M:%S %z %Y')}")
        lines.append(f"  oldest:   {chron_oldest.strftime('%a %b %d %H:%M:%S %z %Y')}")
    else:
        lines.append(f"  newest:   {times[-1] if times else 'N/A'}")
        lines.append(f"  oldest:   {times[0]  if times else 'N/A'}")
    lines.append(f"  unique IDs: {len(pool_ids)}")

    if not seen_path.exists():
        lines.append("")
        lines.append("=== seen_ids: MISSING ===")
        lines.append(f"  expected: {seen_path}")
        lines.append("")
        lines.append("VERDICT: pool ∩ seen unknown; cannot distinguish state 3 from state 1.")
        _emit(lines, args.report_out)
        return 0

    seen, shape = load_seen_ids(seen_path)
    unseen = pool_ids - seen
    shared = pool_ids & seen
    lines.append("")
    lines.append("=== seen_ids vs pool ===")
    lines.append(f"  seen_ids shape: {shape}")
    lines.append(f"  pool size:    {len(pool_ids)}")
    lines.append(f"  seen size:    {len(seen)}")
    lines.append(f"  pool ∩ seen:  {len(shared)}")
    lines.append(f"  pool - seen:  {len(unseen)}")

    # Streak counter from the learning_scan_ledger.jsonl (best-effort)
    ledger_path = pool_dir / "learning_scan_ledger.jsonl"
    if ledger_path.exists():
        ts_dates: Counter = Counter()
        last_nonzero_ts: str | None = None
        lifetime_total = 0
        lifetime_zeros = 0
        for line in ledger_path.read_text().splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except Exception:
                continue
            ts = row.get("ts") or row.get("timestamp") or row.get("time") or ""
            ts_dates[ts[:10]] += 1
            act = row.get("actionable", 0)
            try:
                act = int(act)
            except Exception:
                act = 0
            lifetime_total += 1
            if act == 0:
                lifetime_zeros += 1
            else:
                last_nonzero_ts = ts
        if ts_dates:
            lines.append("")
            lines.append("=== Ledger: top 5 dates by run count ===")
            for d, n in ts_dates.most_common(5):
                lines.append(f"  {d}: {n} runs")
            lines.append(f"  Lifetime:   {lifetime_zeros}/{lifetime_total} zero-actionable")
            if last_nonzero_ts:
                lines.append(f"  Last nonzero: {last_nonzero_ts}")

    # Verdict
    lines.append("")
    lines.append("=== Verdict ===")
    now = datetime.now(timezone.utc)
    newest_age_days = None
    # Use the chronologically-parsed max(parsed_times) for age, not
    # the lexicographic last string. Raw-string sort misorders months
    # whose names cross alphabetical boundaries (M > J means "May" >
    # "Jun" as strings).
    if parsed_times:
        chron_newest_dt = max(parsed_times)
        newest_age_days = (now - chron_newest_dt).days
    elif times:
        try:
            newest_dt = datetime.strptime(times[-1], "%a %b %d %H:%M:%S %z %Y")
            newest_age_days = (now - newest_dt).days
        except Exception:
            pass

    if len(unseen) == 0 and len(shared) == len(pool_ids):
        if newest_age_days is not None and newest_age_days > 2:
            lines.append(
                f"  STATE 2 (pool stale): pool ∩ seen == 100% but pool newest is {newest_age_days} d old."
            )
            lines.append("  -> backoff/pause would hide a real lane bug (cookie / bird / Max UI).")
        else:
            lines.append("  STATE 3 (saturated, healthy idle): pool ∩ seen == 100%, no action.")
    elif len(unseen) > 0 and len(shared) == 0:
        lines.append("  STATE 1 (filter over-matched): pool - seen > 0, seen ledger reset or filter too tight.")
    else:
        lines.append(
            f"  MIXED: pool - seen = {len(unseen)} (filter over-matched) AND"
            f" pool ∩ seen = {len(shared)} (saturated partial). Sample and apply streak table."
        )

    # Hint: if newest age looks stale but the pool file mtime is fresh, the
    # diagnostic may have been fooled by raw-string sort. (Field-tested 2026-06-11:
    # raw-string sort of "%a %b %d ..." puts "Wed May 27" > "Wed Jun 10" because
    # M > J in ASCII. Use datetime.strptime for chronological comparisons.)
    if pool_dir.exists():
        newest_pool = pools[-1]
        mtime_age_min = (datetime.now().timestamp() - newest_pool.stat().st_mtime) / 60
        lines.append("")
        lines.append("=== Pool-file freshness sanity check ===")
        lines.append(f"  newest pool file: {newest_pool.name}  mtime age: {mtime_age_min:.0f} min")
        if mtime_age_min < 90 and newest_age_days is not None and newest_age_days > 2:
            lines.append(
                "  ⚠️  Pool file is fresh (<90 min old) but createdAt is reported as"
                " >2 d old. Likely a raw-string sort artifact; verify by inspecting"
                " the pool JSON directly before declaring the lane stale."
            )

    _emit(lines, args.report_out)
    return 0


def _emit(lines: list[str], report_out: str | None) -> None:
    body = "\n".join(lines) + "\n"
    print(body, end="")
    if report_out:
        Path(report_out).expanduser().write_text(body)


if __name__ == "__main__":
    sys.exit(main())
