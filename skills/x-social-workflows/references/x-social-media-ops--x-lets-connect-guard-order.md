# X lets-connect guard-order incident — 2026-05-02

## Symptom

The `x-lets-connect-browser-hourly-work-hours` lane appeared flaky: it was scheduled and had produced browser replies, but candidates could be rejected before posting with `near_duplicate_of_recent_reply`. Cron also sometimes recorded successful public side effects as `last_status: error` when the final response surfaced as a runtime error despite no downstream action failure.

## Root cause

The cron prompt ran `x_post_guard.py attempt` before `x_reply_decision_boundary.py`. The decision-boundary script read `x_post_guard.json` as recent reply history, so the candidate's own pre-submit `attempted` row could poison novelty and reject itself. The copy policy also treated `let's connect` phrasing as generic networking spam even inside the explicit `lets-connect` lane.

## Repair pattern

1. Back up scripts and cron config before editing.
2. In `x_reply_preflight.py`, allow light explicit networking copy only for `--lane lets-connect` and only when the parent is networking-oriented.
3. In `x_reply_decision_boundary.py`, allow the same lane-specific copy exception.
4. Exclude pre-submit `attempted` rows from novelty history. Use `sent`/submitted/verified rows for novelty constraints.
5. Reorder the cron/browser prompt:
   - preflight
   - decision boundary with `--dry-run`
   - `x_post_guard.py attempt` immediately before browser submit
   - browser submit
   - readback verification
6. Smoke-test with a fresh synthetic snowflake status URL before touching a real target.

## Verification commands

```bash
python3 -m py_compile ~/.hermes/scripts/x_reply_decision_boundary.py ~/.hermes/scripts/x_reply_preflight.py
fresh=$(python3 - <<'PY'
from datetime import datetime, timezone
TW=1288834974657
ms=int(datetime.now(timezone.utc).timestamp()*1000)
print((ms-TW)<<22)
PY
)
python3 ~/.hermes/scripts/x_reply_preflight.py \
  --target-url "https://x.com/test/status/$fresh" \
  --reply-text "Let's connect. Always down to meet fellow builders." \
  --lane lets-connect --max-age-hours 2
python3 ~/.hermes/scripts/x_reply_decision_boundary.py \
  --target-url "https://x.com/test/status/$fresh" \
  --post-text "Building in public? let's connect" \
  --reply-text "Let's connect. Always down to meet fellow builders." \
  --lane lets-connect --max-age-hours 2 --dry-run
```

Expected: both return `allowed: true` for a fresh, lane-appropriate synthetic candidate. Non-lets-connect lanes should still keep stricter technical/non-networking behavior.

## Caveat

Cron `last_status` may still be misleading if final summarization fails after the browser action succeeded. Treat action proof, verification proof, and final-report status as separate layers.
