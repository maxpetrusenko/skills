# Proposals for Max (2026-11-22 learning loop). Nothing here is applied.

Each one touches uniclaw tools, an approval gate, or always-on rules, so it waits for your yes. The tested logic for P1 already exists in `~/.claude/hooks/johto_liveness.py` (tests in `hooks/tests/test_johto_learning_20261122.py`).

## P1. Deploy the liveness fixes to the uniclaw research tools (incidents 1, 2, 3, 4)
Copy `johto_liveness.py` to `/Users/user/.agent-fleet/bin/` and wire it in. Each step needs a backup `.bak-<date>` and a re-run of the tests there.
- `johto-research-checkin`: replace `current_task()` (one container from the queue log) with `research_targets(docker ps names, windows)` and check in to every running research window, each with its own `SENT` timer. Replace the lock-status compare with `lock_state()`. Add a `FailureTracker(limit=3)`; its alert goes to the log and one Telegram milestone message (rc=1 ran 30 times with no alert on 11-22). Count a check-in as sent only when `landed(rc, front_ok, readback_ok)`; log `SENT` only then.
- `johto-research-paste` / `johto-research-start`: `johto_frontguard.ensure_frontmost` already raises; add `front_verdict()` text so a blocking Orca window is named in the error, and stop (never paste) when it blocks. Open item: Orca should not be frontmost over a research window; needs a decision on minimizing or hiding Orca during pastes.
- Handoffs and status replies: `progress_state()` is the only source for "running". tmux session or Terminal window existence is not progress.
Risk: edits live uniclaw scripts that P0 may be using; do it between lane runs.

## P2. Always-on rules in `johto_rules_inject.py` (incidents 1, 4, 5, 8, 9)
Proposed one-liners (add to the rule list; each also lives in a skill file):
- A paste, Return or check-in is "sent" only after a readback in the target window; a clean exit code is not proof.
- Never report research or a lane as running from tmux or window existence; say the last log activity time.
- Studio and Notion task ids have no leading t (research folder `t5yy98c8b` is Studio `5yy98c8b`).
- Before a repo enters research: `johto_check.py policy <owner/repo>`; an AI-contribution ban drops the repo.
- A parked lane or container is not restarted without Max's explicit word.

## P3. Parked-lane guard and restart audit (incident 5)
The fmz lane restarted at 12:27 with no known cause. Proposal: (a) `parked` marker `~/.agent-fleet/state/johto-checks/<task>.parked`; `johto-lane-open` and `johto-lane-bringup` refuse a parked task unless `<task>.restart.max-approved` exists. (b) A maxiclaw-side or uniclaw cron that compares `docker inspect -f '{{.State.StartedAt}}'` per lane with the last value and calls `restart_alert()`; log plus one Telegram alert. Changes an approval gate, so not applied. Cause of the 12:27 start remains unknown (no audit existed).

## P4. Task id check in the Notion writer (incident 8)
`johto_check.py` now rejects a t-prefixed id. The same 9-character check in `~/.local/bin/johto-notion-value` would cover the writer; held back because it is the only Steps Value writer and runs in the draft flow.

## P5. Typing-lock guard false positive (found during this loop)
`johto_typing_lock_guard.real_typing()` treats a read command as non-typing only when the reader is the first word of the text right before the match. A `grep ... "<pattern>" /path/johto-lane-type` over ssh blocks. Fix is to use `exec_text()` plus the read-head check on the segment. It guards the one-typist rule, so a Max decision.
