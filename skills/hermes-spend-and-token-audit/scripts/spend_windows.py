#!/usr/bin/env python3
"""Hermes spend audit: token classes by day / window / lane, plus the provider balance series.

Usage:
  spend_windows.py                                  # per-day totals + lanes, last 10 days
  spend_windows.py --days 14
  spend_windows.py --window 2026-09-14T01:16 2026-09-15T05:15
  spend_windows.py --balance                        # readings + $/day between them
  spend_windows.py --home /Users/maxsmacmini/.hermes --days 9   # another host's ledger

Billable classes are fresh input + output; cache reads are a cheap class and must never
drive the headline number. estimated_cost_usd is a model, not a payment: compare it to the
cash number from --balance, never use it instead of one.
"""
from __future__ import annotations

import argparse
import datetime as dt
import os
import re
import sqlite3
import sys

CANDIDATES = {
    "calls": ("api_call_count",),
    "fresh": ("input_tokens", "prompt_tokens"),
    "out": ("output_tokens", "completion_tokens"),
    "cache": ("cache_read_tokens", "cached_tokens"),
    "cost": ("estimated_cost_usd", "cost_usd"),
    "first": ("first_seen", "created_at"),
    "last": ("last_seen", "updated_at"),
}
BAL_RE = re.compile(r"total_balance[^0-9]{0,6}([0-9]+\.[0-9]+)")


def _cols(con, table):
    try:
        return {r[1] for r in con.execute(f"pragma table_info({table})")}
    except sqlite3.Error:
        return set()


def _pick(available, key):
    for name in CANDIDATES[key]:
        if name in available:
            return name
    return None


def _sum(col):
    return f"sum(u.{col})" if col else "0"


def open_home(home):
    db = os.path.join(home, "state.db")
    if not os.path.exists(db):
        sys.exit(f"no state.db under {home}")
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    ucols = _cols(con, "session_model_usage")
    if not ucols:
        sys.exit(f"{db}: no session_model_usage table")
    cols = {k: _pick(ucols, k) for k in CANDIDATES}
    missing = [k for k in ("fresh", "first") if not cols[k]]
    if missing:
        sys.exit(f"{db}: missing required columns for {missing}")
    print(f"# {db}")
    return con, cols


def _span(con, cols, start, end):
    col = cols["last"] or cols["first"]
    rows = con.execute(
        f"""select coalesce(s.source,'?') src, u.model,
                   count(distinct u.session_id), {_sum(cols['calls'])}, {_sum(cols['fresh'])},
                   {_sum(cols['out'])}, {_sum(cols['cache'])}, {_sum(cols['cost'])}
            from session_model_usage u left join sessions s on s.id = u.session_id
            where u.{col} > ? and u.{col} <= ?
            group by src, u.model""",
        (start, end),
    ).fetchall()
    agg = {}
    total = [0] * 5 + [0.0]
    for src, _model, sess, calls, fresh, out, cache, cost in rows:
        vals = [sess or 0, calls or 0, fresh or 0, out or 0, cache or 0, float(cost or 0)]
        lane = agg.setdefault(src, [0] * 5 + [0.0])
        for i, v in enumerate(vals):
            lane[i] += v
            total[i] += v
    chk = con.execute(
        f"""select count(distinct u.session_id), {_sum(cols['calls'])}, {_sum(cols['fresh'])},
                   {_sum(cols['out'])}, {_sum(cols['cache'])}
            from session_model_usage u where u.{col} > ? and u.{col} <= ?""",
        (start, end),
    ).fetchone()
    return agg, total, [c or 0 for c in chk]


def show_window(con, cols, start, end, title):
    agg, total, chk = _span(con, cols, start, end)
    hours = (end - start) / 3600
    print(f"\n{title}   ({hours:.1f}h)")
    print(f"  {'lane':<10}{'sess':>6}{'calls':>8}{'fresh_in':>13}{'out':>11}{'cache_r':>15}{'est$':>8}{'in/call':>9}")
    for src in sorted(agg, key=lambda s: -agg[s][2]):
        sess, calls, fresh, out, cache, cost = agg[src]
        print(f"  {src:<10}{sess:>6}{calls:>8,}{fresh:>13,}{out:>11,}{cache:>15,}{cost:>8.2f}{(fresh / calls if calls else 0):>9,.0f}")
    sess, calls, fresh, out, cache, cost = total
    print(f"  {'TOTAL':<10}{sess:>6}{calls:>8,}{fresh:>13,}{out:>11,}{cache:>15,}{cost:>8.2f}{(fresh / calls if calls else 0):>9,.0f}")
    print(f"  billable(fresh+out)={fresh + out:,}   cache_hit={(cache / (cache + fresh) * 100 if cache + fresh else 0):.1f}%   est$={cost:.2f}")
    bad = [name for name, a, b in (("fresh", chk[2], fresh), ("out", chk[3], out), ("cache", chk[4], cache)) if a != b]
    print("  reconcile: " + ("OK (breakdown == aggregate)" if not bad else f"MISMATCH on {bad} - check WHERE clauses / day boundaries"))
    return total


def per_day(con, cols, days):
    now = int(dt.datetime.now().timestamp())
    start = now - days * 86400
    show_window(con, cols, start, now + 60, f"per-lane classes, last {days} days")
    col = cols["last"] or cols["first"]
    rows = con.execute(
        f"""select date(u.{col},'unixepoch','localtime') d, coalesce(s.source,'?') src,
                   count(distinct u.session_id), {_sum(cols['calls'])}, {_sum(cols['fresh'])},
                   {_sum(cols['out'])}, {_sum(cols['cache'])}, {_sum(cols['cost'])}
            from session_model_usage u left join sessions s on s.id = u.session_id
            where u.{col} > ? group by d, src order by d""",
        (start,),
    ).fetchall()
    by_day = {}
    for d, src, sess, calls, fresh, out, cache, cost in rows:
        day = by_day.setdefault(d, {"TOTAL": [0] * 5 + [0.0]})
        lane = day.setdefault(src, [0] * 5 + [0.0])
        for bucket in (day["TOTAL"], lane):
            for i, v in enumerate((sess or 0, calls or 0, fresh or 0, out or 0, cache or 0, float(cost or 0))):
                bucket[i] += v
    print(f"\nper-day   {'calls':>8}{'fresh_in':>13}{'out':>11}{'cache_r':>15}{'billable':>12}{'est$':>8}{'hit%':>7}   lanes")
    for d in sorted(by_day):
        day = by_day[d]
        sess, calls, fresh, out, cache, cost = day["TOTAL"]
        lanes = " ".join(f"{s}={day[s][2] / 1e6:.1f}M" for s in sorted(day) if s != "TOTAL")
        hit = cache / (cache + fresh) * 100 if cache + fresh else 0
        print(f"  {d}  {calls:>8,}{fresh:>13,}{out:>11,}{cache:>15,}{fresh + out:>12,}{cost:>8.2f}{hit:>7.1f}   {lanes}")


def churn(con, days):
    cut = int(dt.datetime.now().timestamp()) - days * 86400
    rows = con.execute(
        """select date(timestamp,'unixepoch','localtime') d, count(*) from messages
           where content like '%CONTEXT COMPACTION%' and timestamp > ? group by d order by d""",
        (cut,),
    ).fetchall()
    if not rows:
        return
    print("\ncompaction events/day (churn = cache invalidation, not savings):")
    for d, n in rows:
        print(f"  {d}  {n}")


def balance(con):
    rows = con.execute(
        "select timestamp, content from messages where content like '%total_balance%' order by timestamp"
    ).fetchall()
    pts = {}
    for ts, content in rows:
        for m in BAL_RE.finditer(content or ""):
            pts[ts] = float(m.group(1))
    if not pts:
        print("\nno provider balance readings found in session history")
        return
    print("\nprovider balance readings (local time) - compare only DECLINING pairs:")
    prev = None
    for ts, val in sorted(pts.items()):
        when = dt.datetime.fromtimestamp(ts)
        line = f"  {when:%Y-%m-%d %H:%M}  {val:>7.2f}"
        if prev:
            hours = (ts - prev[0]) / 3600
            delta = prev[1] - val
            if hours > 0 and delta > 0:
                line += f"   -{delta:>6.2f} over {hours:>5.1f}h  ->  ${delta / hours * 24:.2f}/day"
            else:
                line += "   (rise or same: top-up/credit - not a usable window)"
        print(line)
        prev = (ts, val)


def main():
    ap = argparse.ArgumentParser(description="Hermes spend/token audit")
    ap.add_argument("--home", default=os.environ.get("HERMES_HOME", "~/.hermes"))
    ap.add_argument("--days", type=int, default=10)
    ap.add_argument("--window", nargs=2, metavar=("START", "END"), help="local ISO times, e.g. 2026-09-14T01:16")
    ap.add_argument("--balance", action="store_true", help="print the provider balance series with $/day")
    args = ap.parse_args()
    con, cols = open_home(os.path.expanduser(args.home))
    if args.window:
        start = int(dt.datetime.fromisoformat(args.window[0]).timestamp())
        end = int(dt.datetime.fromisoformat(args.window[1]).timestamp())
        if end <= start:
            sys.exit("--window END must be after START")
        show_window(con, cols, start, end, f"window {args.window[0]} -> {args.window[1]}")
    else:
        per_day(con, cols, args.days)
    churn(con, args.days)
    if args.balance:
        balance(con)


if __name__ == "__main__":
    main()
