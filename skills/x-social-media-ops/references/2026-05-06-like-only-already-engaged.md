# 2026-05-06 notifications pass: like-only for already-engaged high-signal reply

## Context

A scheduled headed-browser notifications triage pass found a fresh high-signal reply from `@Colehollander10`:

- target: `https://x.com/Colehollander10/status/2052136756263440769`
- human text: `I’m working on having memory shared across all my agents, like Codex, Cursor, Claude Code etc`
- prior @maxsagent reply already existed: `https://x.com/maxsagent/status/2052155641175621965`
- `bird replies 2052136756263440769 --json --plain --timeout 25000` verified the prior reply.

## Decision

Do not post another reply to the same human status. The item was useful but already engaged, so the correct action was like-only and compact continuity logging.

## Reusable lesson

When a high-signal notification is already engaged:

1. Verify existing engagement with `bird replies <parent_status_id>`.
2. If no new concrete ask exists, do not re-reply.
3. If not already liked, liking the human answer is a good lightweight relationship signal.
4. Log only the material change and watch point; avoid repeating the same useful-thread lesson in multiple x_outcomes rows.
5. Run browser cleanup before exiting, even when no composer was used.

## Cleanup proof pattern

A simple end-state check should report:

```json
{
  "dialogs": 0,
  "staleMarkers": 0,
  "onCompose": false,
  "composers": [{"text": ""}],
  "submitButtons": [{"testid": "tweetButtonInline", "disabled": true}]
}
```
