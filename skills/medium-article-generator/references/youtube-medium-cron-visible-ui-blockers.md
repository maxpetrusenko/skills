# YouTube → Medium cron visible-UI blockers

Use this when the weekly YouTube→Medium cron reaches the post-approval Medium draft/update/schedule phase.

## Core rule

The visible Medium UI gates still apply inside cron. A scheduled Hermes run does **not** imply permission to mutate Medium through hidden automation.

Before any Medium draft, title/subtitle, story preview, topic, publish, or schedule mutation:

1. Read the current runbook, usually `docs/hermes/weekly-youtube-medium-article.md`.
2. Read `medium-visible-ui-mutation/SKILL.md`.
3. Read `medium-proof-reviewer/SKILL.md`.
4. Verify a permitted visible control path exists for the already-open GStack / Chrome-for-Testing Medium window.
5. If no permitted visible click/type/paste channel exists, stop before mutation.

Forbidden without same-turn Max approval:

- `gstack browse` mutation
- CDP / DevTools / DOM JavaScript mutation
- Medium private API or delta endpoints
- cookie inspection/import as a workaround
- AppleScript/System Events/accessibility-tree dumps
- Playwright/Puppeteer scripts
- direct HTTP mutation
- opening extra Medium windows/tabs

## What to record when blocked

Write the blocker into the article package, not only the final message. Include:

```json
{
  "mediumSchedule": {
    "status": "blocked_visible_ui_control_missing",
    "blockedBeforeMutation": true,
    "blockedReason": "No permitted visible click/type/paste control channel for the already-open Medium tab.",
    "neededFromMax": "Open/log into Medium in visible GStack/Chrome-for-Testing and provide a permitted visible-browser control path, or explicitly approve fallback automation.",
    "forbiddenPathsNotUsed": true,
    "proofReviewer": "BLOCKED: Missing visible scheduling proof and Medium Stories row proof. Forbidden path used: no."
  }
}
```

If public preview is part of the same run, independently verify the clean URL from outside local disk and record the exact HTTP status plus two content markers: the approved title and one unique source/research marker.

## Matrix delivery pattern

If `matrix:hermes` fails to resolve, run `hermes send --list matrix --json` and send to the exact Matrix target id. Preserve literal `$THREAD_ID`; use Python/Node argv rather than shell interpolation when needed.

Record the Matrix `message_id` in `workflow.json` so final delivery and package state agree.
