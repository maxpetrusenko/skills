# 2026-04-30 — Sequencer repeat notification like-state-only pass

## Context
A scheduled notifications-learning pass ran after the AI-agent browser reply lane. The top technical notification was @micdoty’s follow-up on Sequencer:

> Future iterations would allow for multiple instances running on different ports.

A previous notifications-learning pass had already replied to this exact status with:

> yep. per-endpoint health checks become the routing layer.

So the thread was already engaged, but the target human status was still unliked.

## What worked
- Ran from `/Users/maxsmacmini/Desktop/Projects` so browse used the authenticated headed gstack state.
- Verified `bird check`, `bird whoami`, and `browse status` first.
- Scanned both `https://x.com/notifications` and `/notifications/mentions` with DOM extraction, not `browse text`.
- Checked recent `x_outcomes.jsonl` / `x_interactions.jsonl` and found the prior @micdoty reply row.
- Opened exact status URL `https://x.com/micdoty/status/2049936357418791388` and waited for `article` hydration.
- Used exact article/container like marker, not a broad `button[data-testid="like"]`, because the conversation page had multiple like buttons.
- Verified marker changed from `marked` to `already-liked`.
- Logged one `useful_thread` outcome with `liked=yes`, explicitly framed as a like-state change on an already-engaged technical status.
- Browser cleanup ended natural: `dialogs:0`, composer trimmed empty, markers `0`; disabled inline submit beside empty composer was not suspicious.

## Decision rule reinforced
If a high-signal technical follow-up is already replied to but not yet liked, do **not** post another reply just to make the pass feel active. Exact-like it once, log the useful lesson / transferable pattern, and make the row explicit about `already-engaged` + `like-state-change` so weekly review does not infer a second reply opportunity.

## Transferable lesson
For local multi-endpoint agent runners, treat per-endpoint health as the routing boundary: ready/unready/failed states should decide where jobs go instead of assuming every model port is equally usable.

## Commands/artifacts from the pass
- Extracted All/Mentions to:
  - `/private/tmp/xnotif_all.json`
  - `/private/tmp/xnotif_mentions.json`
- Extracted exact status to:
  - `/private/tmp/xnotif_target_micdoty_status.json`
- Cleanup proof:
  - `/private/tmp/xnotif_cleanup_final.json`

## Pitfall avoided
A repeat notification that is already engaged can still be worth a like-state update. The key is to log it as a state change, not as a fresh reply decision, and to avoid thin restatements such as repeating the endpoint-health idea.