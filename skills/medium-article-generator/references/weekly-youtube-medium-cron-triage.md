# Weekly YouTube → Medium cron triage

Use this when the scheduled Hermes job processes the `Create Article` YouTube playlist for Medium drafts.

## Durable workflow pattern

1. Read `docs/hermes/weekly-youtube-medium-article.md` before touching package state or Medium.
2. Read the visible Medium UI mutation gates before any Medium draft/title/subtitle/preview/schedule mutation:
   - `/Users/maxsmacmini/.hermes/memories/codex-memory-mirror/current/skills/medium-visible-ui-mutation/SKILL.md`
   - `/Users/maxsmacmini/.hermes/memories/codex-memory-mirror/current/skills/medium-proof-reviewer/SKILL.md`
3. Enumerate the monitored playlist first with `yt-dlp --flat-playlist --dump-single-json 'https://www.youtube.com/playlist?list=PLOgmJw9hZGS8'`.
4. Duplicate guard is per YouTube ID across `data/article-workspace/articles/**`, not per slug guess. Search `workflow.json`, `version.json`, and `sources/youtube/*.json` for the YouTube ID before creating a package.
5. If every playlist item is already packaged, do not create a duplicate package. Advance or report the earliest blocked phase instead:
   - public preview export/deploy verification,
   - Matrix review notification,
   - approved Medium draft reconciliation,
   - visible Medium schedule proof.
6. Public preview readiness requires the clean public URL to return HTTP 200 and contain the final title plus a unique source/research marker. Local HTML alone is not review-ready.
7. The deploy guard is real: if `maxpetrusenko.com` has unrelated dirty changes, do not deploy the preview. Record `public_preview_deploy_blocked` in the package workflow and report the exact dirty-state blocker.
8. Medium scheduling after approval must use the visible UI gate. In unattended cron, if no permitted visible browser control path is available, record `medium_visible_ui_control_missing` and do not use hidden fallback unless Max approved it in the same turn.
9. Only use `[SILENT]` when there is genuinely no new state and no useful blocker/status to deliver. If the run discovers a new package, changed blocker, failed public verification, or scheduling/auth blocker, report it.

## Reporting shape

Use `DONE_WITH_CONCERNS` or `BLOCKED`, not a quiet success, when the cron made progress but cannot prove the next external surface.

Include:
- playlist IDs checked,
- package slug/status selected,
- public preview URL and verification result,
- Matrix notification status,
- Medium visible UI proof status,
- exact next action for Max.
