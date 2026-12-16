# 2026-04-29 repeat duplicate-aware no-action pass

A scheduled notifications triage run at ~23:17 UTC produced no reply and no like, but still had a useful operational lesson: repeated notification passes can keep surfacing the same high-signal technical replies after they have already been liked/logged/engaged.

## What happened

- Bird auth was healthy (`bird check`, `bird whoami`).
- Headed gstack browser was healthy (`Mode: headed`).
- `https://x.com/notifications` hydrated to 9 cells; `https://x.com/notifications/mentions` hydrated to 7 cells.
- Newest bounded candidate set:
  - `2049585375757349375` Zach: short acknowledgement, already liked/logged.
  - `2049581683335364942` Kevin Lu: high-signal capability-drift answer, already engaged/logged/liked; a prior thin reply had also been deleted/logged, so do not stack.
  - `2049579629053427990` Alexander Yue: terse `Payment`, low signal.
  - `2049578505067782581` jeffstark_: generic connect/build-together bait, low signal.
  - `2049573851831673082` Inner_Axiom: useful guardrails answer, already logged/liked.
- `2049571160073859415` luckyPipewrench was also present as a prior useful policy-surface lesson, already liked/logged.
- Cleanup check showed natural state: `dialogs: 0`, no compose route, no non-empty composers, no stale markers.
- Wrote one compact pass-summary `x_continuity.py outcome` instead of duplicating per-status rows.

## Reusable lesson

For repeat notifications cron passes, if every high-signal candidate is already logged/liked/engaged and the only new items are low-signal, write one compact pass-summary row and stop. Do **not** create fresh per-status outcomes for unchanged duplicates, do **not** re-like already-liked items, and do **not** stack replies just because the same good technical answer remains near the top.

## Recommended metadata shape

Include:

```json
{
  "processed_candidate_status_ids": ["..."],
  "duplicate_or_already_logged_status_ids": ["..."],
  "low_signal_status_ids": ["..."],
  "posted_reply": false,
  "liked_new": false,
  "cleanup": {
    "dialogs": 0,
    "non_empty_trimmed_composers": 0,
    "markers": 0
  }
}
```

This keeps weekly review clean: it can see that the lane was healthy and intentionally quiet, without inferring a new engagement opportunity.