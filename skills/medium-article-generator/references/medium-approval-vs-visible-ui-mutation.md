# Medium approval vs visible UI mutation

Use this when Max replies `Approve` to a Matrix review for a Medium article package.

## Durable lesson

`Approve` authorizes the next phase for the reviewed article package. It does **not** automatically authorize forbidden Medium mutation paths.

For Max's YouTube/Medium workflow, approval and Medium mutation are separate proof gates:

1. Record the approval in the package metadata:
   - `workflow.json`: `approval.status = manually_approved_by_max_in_matrix_thread`
   - `version.json`: `approvalStatus = manually_approved_by_max_in_matrix_thread`
   - optional audit packet: `approval-and-medium-blocker.json`
2. Preserve the scope of approval:
   - article slug
   - article file/version
   - public preview URL
   - title/subtitle
   - Matrix room/thread/message context when available
   - statement that approval is for downstream Medium draft/update/schedule, not a general fallback authorization
3. Before Medium draft/update/schedule, run the visible UI gate:
   - visible GStack/Chrome-for-Testing window only
   - no CLI/CDP/API/DOM/cookie/browser-profile fallback unless Max explicitly approves fallback in the same turn
   - verify visible Medium editor/auth state before mutation
4. If visible editor proof is unavailable, stop before mutation and record a blocker. Do not silently use hidden browser automation.

## Blocker shape

```json
{
  "status": "blocked_visible_ui_preflight_not_available_in_current_hermes_session",
  "surface": "visible GStack Medium",
  "visibleState": "not verified; current session has no allowed visible Medium UI control/proof surface while hidden fallback is forbidden without same-turn explicit approval",
  "blockedBeforeMutation": true,
  "neededFromMax": "Open/focus the already-open visible Medium editor, or explicitly approve fallback automation for Medium draft/schedule in this same thread.",
  "forbiddenPathsNotUsed": true
}
```

## Why this matters

A prior run had a valid reviewed public preview and Max replied `Approve`, but the current Hermes session could not verify/control the allowed visible Medium editor surface. The correct action was to record approval and block before Medium mutation, not to treat approval as permission to use hidden browser/API/cookie paths.
