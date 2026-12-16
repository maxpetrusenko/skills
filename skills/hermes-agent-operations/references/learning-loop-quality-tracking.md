# Learning Loop Quality Tracking

**Date:** 2026-06-08

## Problem

Automated learning/scan cron jobs (bookmark learning, dream mode, SEO scans) consume tokens but produce no measurable output. Without instrumentation, there's no way to distinguish "this job is learning useful things" from "this job is just burning tokens re-reading the same context."

## Solution

Two scripts that form a lightweight quality loop:

### 1. `learned_writer.py` — per-run instrumentation

Zero-overhead: called at the end of each learning cron run. Writes one JSON line.

```
python3 ~/.hermes/scripts/learned_writer.py \
  --job-id x-bookmark-learning-scan-local \
  --run-id "$(date +%Y%m%d_%H%M%S)" \
  --facts 3 \
  --skills-updated "x-social-workflows" \
  --brain-pages "brain/shared/research/x-bookmarks-2026-06.md" \
  --useless-scans 12 \
  --input-tokens 137000 \
  --output-tokens 150
```

Output: `~/.hermes/state/learned/<job_id>/<date>_<run>.json` + `history.jsonl`

### 2. `learning_quality_gate.py` — weekly quality scan

```
python3 ~/.hermes/scripts/learning_quality_gate.py --days 7
```

Scans all learned output, computes signal ratios, and flags:
- **LOW_SIGNAL:** 3+ consecutive runs below 5% signal ratio
- **STALE:** No learned output in 14+ days
- **TOKEN_SINK:** >1M tokens consumed at <2% signal

Runs weekly (Monday 10am) via cron `weekly-learning-quality-gate` → Telegram.

### Wiring a cron job

Add this to the END of the cron job's prompt:

```
**IMPORTANT:** At the end of your run, call the learned-output tracker:
python3 ~/.hermes/scripts/learned_writer.py \
  --job-id <cron-job-name> \
  --run-id "$(date +%Y%m%d_%H%M%S)" \
  --facts N \
  --skills-updated "skill1,skill2" \
  --brain-pages "brain/path/page.md" \
  --useless-scans N \
  --input-tokens $APPROX_TOKENS_IN \
  --output-tokens $APPROX_TOKENS_OUT
Replace N values with actual counts from this run.
```

### Signal ratio formula

```
signal = useful_items / (useful_items + useless_scans)
```

Where useful_items = new_facts + skills_updated + brain_pages_written.

A job that scanned 15 bookmarks and found 3 useful patterns has signal = 3/15 = 0.20 (good).
A job that scanned 50 pages and produced nothing has signal = 0/50 = 0.00 (waste).

### Existing wired jobs

- `x-bookmark-learning-scan-local` (`32c17e71047e`)
- `hermes-dream-multiplicity-night` (`29f3c54f4b52`)
- `weekly-learning-quality-gate` (`acc6df8f16af`) — the meta-gate itself

### Cron prompt update template

When updating a learning cron to add instrumentation, use `cronjob(action='update', job_id='...', prompt='...')`. Keep the existing prompt structure and append the learned_writer section at the end. Do not change the schedule, delivery target, or skills.
