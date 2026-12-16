#!/usr/bin/env python3
"""Self-heal sweep: summarize ~/.hermes/cron/jobs.json robustly (schema drift tolerant).

Prints: recent runs (last 2 days), error/failure markers, delivery issues,
possible accidental pauses, and a compact all-jobs list. Run early in a
self-heal sweep so local evidence leads and session_search stays optional.
"""
import json, re
from datetime import datetime, timedelta

PATH = '/Users/maxsmacmini/.hermes/cron/jobs.json'
SKIP_KEYS = {'prompt', 'prefill', 'body'}  # never print large text fields
now = datetime.now()
cutoff = now - timedelta(days=2)


def parse_ts(v):
    if not v:
        return None
    if isinstance(v, (int, float)):
        try:
            x = float(v)
            if x > 1e11:  # ms epoch
                x /= 1000.0
            return datetime.fromtimestamp(x)
        except Exception:
            return None
    if isinstance(v, str):
        s = v.strip().replace('Z', '+00:00')
        try:
            dt = datetime.fromisoformat(s)
            if dt.tzinfo:
                dt = dt.astimezone().replace(tzinfo=None)
            return dt
        except Exception:
            return None
    return None


d = json.load(open(PATH))
jobs = []
if isinstance(d, list):
    jobs = d
elif isinstance(d, dict):
    for k, v in d.items():
        if isinstance(v, list) and v and isinstance(v[0], dict):
            jobs = v
            break
    if not jobs:
        vals = [v for v in d.values() if isinstance(v, dict)]
        if vals and any(('schedule' in v or 'prompt' in v or 'next_run' in v or 'last_run' in v) for v in vals):
            jobs = vals

print(f'total jobs: {len(jobs)}')
if jobs:
    print('sample keys:', sorted(jobs[0].keys()))
print()


def last_ts(j):
    for k in ('last_run', 'last_run_at', 'last_fired', 'last_executed', 'last_started'):
        if k in j and j[k]:
            return parse_ts(j[k])
    return None


def first_of(j, keys):
    for k in keys:
        if k in j and j[k] not in (None, ''):
            return k, j[k]
    return None, None


recent, errors, delivery, paused_recent, allrows = [], [], [], [], []

for j in jobs:
    jid = str(j.get('id') or j.get('job_id') or '?')
    name = str(j.get('name') or j.get('title') or '?')
    paused = j.get('paused')
    if paused is None and 'enabled' in j:
        paused = (not j['enabled'])
    if paused is None:
        st = j.get('status') or j.get('state')
        paused = str(st).lower().startswith('paus') if st else '?'
    sched = j.get('schedule') or j.get('cron_expr') or j.get('cron') or ''
    lr = last_ts(j)
    _, lstat = first_of(j, ('last_status', 'last_result', 'last_outcome', 'last_state'))
    _, lerr = first_of(j, ('last_error', 'last_failure', 'last_failure_error', 'error'))
    _, nxt = first_of(j, ('next_run', 'next_run_at', 'next_run_time'))
    _, derr = first_of(j, ('last_delivery_error', 'delivery_error', 'last_delivery_status'))
    fails = j.get('consecutive_failures') or j.get('failure_count') or j.get('failures') or ''
    deliver = j.get('deliver') or j.get('delivery') or ''
    rows = [f"id={jid}", f"name={name[:48]}", f"paused={paused}"]
    if sched:
        rows.append(f"sched={sched}")
    if lr:
        rows.append(f"last={lr}")
    if lstat is not None:
        rows.append(f"status={str(lstat)[:100]}")
    if nxt:
        rows.append(f"next={str(nxt)[:40]}")
    if deliver:
        rows.append(f"deliver={deliver}")
    if fails:
        rows.append(f"fails={fails}")
    if derr:
        rows.append(f"DELIVERY={str(derr)[:160]}")
    if lerr:
        rows.append(f"ERR={str(lerr)[:240]}")
    line = ' | '.join(rows)
    allrows.append(line)
    if lerr or (lstat is not None and re.search(r'fail|error|timeout', str(lstat), re.I)):
        errors.append(line)
    if lr and lr >= cutoff:
        recent.append(line)
    if derr:
        delivery.append(line)
    if paused is True and lr and lr >= now - timedelta(days=10):
        paused_recent.append(line)

for title, group in (
    ('RECENT (last 2 days, any status)', recent),
    ('ERROR/FAILURE MARKERS (any age)', errors),
    ('DELIVERY ISSUES', delivery),
    ('PAUSED BUT RECENTLY RAN (possible accidental pause)', paused_recent),
    ('ALL JOBS (compact)', allrows),
):
    print(f'=== {title} ===')
    for line in sorted(set(group)):
        print(line)
    print()
