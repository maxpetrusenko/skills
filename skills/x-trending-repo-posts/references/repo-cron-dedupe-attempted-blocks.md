# Repo cron dedupe: attempted entries block later runs

Observed during the 2026-04-30 agent-tooling repo cron run.

## What happened

- Pre-run output listed `obra/superpowers` as a fresh candidate.
- Local ledger already had `agenttool:obra/superpowers` entries from an earlier run with `status=attempted` and `status=failed`.
- `~/.hermes/scripts/x_post_dedupe.py check` treats `posted`, `attempted`, and `duplicate_blocked` as blocking statuses for the dedupe window, but not `failed`.
- Because the previous run records `attempted` before calling `bird`, a bird failure can still leave a blocking attempted row for 168 hours.

Relevant script behavior:

```python
r.get("status") in {"posted", "attempted", "duplicate_blocked"}
```

## Operational lesson

Do not trust the pre-run candidate list as final dedupe truth. Before spending time on hands-on evaluation or drafting, run the formal dedupe check (or at least inspect `~/.hermes/state/continuity/x_post_dedupe.jsonl`) for the top candidate.

If the top candidate is blocked only because of a prior `attempted` row:

- If the prompt says to post exactly one fresh item from multiple candidates, choose the next strongest on-lane candidate and run the same verification/dedupe path.
- If the prompt does not explicitly/impliedly require fallback, skip rather than posting a weaker/off-lane item.
- Do not delete or rewrite the ledger to force a retry unless Max explicitly asks.

## Why it matters

This avoids wasting bounded hands-on time on a candidate that cannot be posted, and prevents accidental repeat posting after X/bird failures such as automation challenge `226` plus HTTP `503` fallback.