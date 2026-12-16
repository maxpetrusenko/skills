# 2026-04-30 live like-state repair

## Context
A scheduled notifications triage pass scanned X Notifications and Mentions in headed gstack browser. The newest high-signal items were already-handled policy/agent-wallet thread replies from @tomtoveyai plus low-signal acknowledgements (`Fb`, `Ok done`).

Recent `x_outcomes.jsonl` already contained rows for the same Tomas threshold/approval status indicating `liked=yes` / already-engaged, but opening the exact status live still exposed a `button[data-testid="like"]`.

## What worked
- Treated the exact-status page as authoritative for current like-state.
- Marked the exact status container by matching the target status URL inside `article,[data-testid="cellInnerDiv"]`.
- Clicked only the marked `[data-hermes-like="1"]` button.
- Re-ran the marker and required `result: already-liked`.
- Logged the row as `useful_thread`, `liked=yes`, `already-engaged`, `like-state-change`, not as a new reply opportunity.
- Posted no reply because the thread already had an @maxsagent follow-up and the human message had no new ask.
- Cleanup proof: `dialogs:0`, `nonEmptyTrimmedComposers:0`, `markers:0`; a disabled inline submit beside composer text `"\n"` was natural idle state.

## Pattern
When continuity and live UI disagree on like-state:
1. Trust the exact-status UI for current state.
2. If the status is useful and already-engaged, repair like-state once with the exact marker flow.
3. Log the row explicitly as a live state repair / like-state change.
4. Do not stack another agreement reply or imply a fresh engagement decision.

## Artifacts from the run
- `/private/tmp/xnotif_all.json`
- `/private/tmp/xnotif_mentions.json`
- `/private/tmp/xnotif_tomas_old_current_like.json`
- `/private/tmp/xnotif_tomas_old_like_after_thisrun.json`
- `/private/tmp/xnotif_cleanup_thisrun.json`
