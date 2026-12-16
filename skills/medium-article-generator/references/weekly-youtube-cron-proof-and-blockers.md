# Weekly YouTube-to-Medium cron proof and blocker patterns

Use this reference when the scheduled Hermes article factory runs against the monitored YouTube playlist.

## Duplicate queue outcome

If every monitored playlist item already has a package under `data/article-workspace/articles/`, do not create a filler article and do not mutate Medium. Record a run-level workflow package such as `_blocked-weekly-youtube-medium-<date>/workflow.json` with:

- playlist URL and item list
- each YouTube ID and matching package slug
- liked-video fallback status, if attempted
- `articleGeneration.created = false`
- exact reason no new source was selected

Only send Matrix if a new article becomes review-ready or a blocker needs Max action. Cron final delivery can carry the report otherwise.

## Public preview proof can go stale

Historical `workflow.json` proof is not enough. Before claiming a public preview is ready, re-fetch the exact clean public URL from outside the local filesystem and require:

- HTTP 200
- final title in body
- one source/research marker in body

If the URL now returns 404 while local files exist, write a `latestExternalVerification` block into the package workflow:

```json
{
  "status": "http_404_not_live_on_custom_domain",
  "url": "https://www.maxpetrusenko.com/medium/<slug>/",
  "httpStatus": 404,
  "containsTitle": false,
  "verifiedAt": "<iso>",
  "method": "public custom domain fetch, not local filesystem",
  "blockedReason": "Preview files exist locally but are not deployed."
}
```

## Deploy guard for previews

When exporting preview files into `maxpetrusenko.com`, check that repo separately before deploy or push. If unrelated dirty changes exist, skip deploy and record `public_preview_deploy_blocked`. Do not hide this behind old successful proof.

## Medium visible UI gate in cron

For Medium scheduling/update work, read the visible UI mutation and proof reviewer skills first. If the cron context has no permitted visible click/type/paste channel for the already-open Medium editor/submission UI, stop before mutation and record `medium_visible_ui_control_missing`. Do not use browse CLI/CDP/DOM/API/cookie/AppleScript/accessibility/Playwright/direct HTTP fallback unless Max explicitly approved fallback in that same run.
