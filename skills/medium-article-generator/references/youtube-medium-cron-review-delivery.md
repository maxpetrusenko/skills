# YouTube → Medium cron review delivery and deploy guard

Use this when the scheduled YouTube-to-Medium job creates a review package and must notify Max while stopping before Medium draft creation.

## Durable lessons from the 2026-06-12 cron run

- If `hermes send --to matrix:hermes` fails with `Could not resolve`, do not stop at notification failure.
  1. Run `hermes send --list matrix --json`.
  2. Pick the exact current `hermes` Matrix topic id.
  3. Send with the full target form: `matrix:!ROOM:matrix.maxpetrusenko.com:$THREAD_ID`.
  4. Record both the alias failure and successful exact-target message id in `workflow.json`.
- Public preview export is not the same as deployment.
  - Verify the local exported HTML contains the final title, `noindex,nofollow`, and a unique source marker.
  - Fetch the intended custom-domain URL and record the HTTP status.
  - If the custom domain returns 404 and the `maxpetrusenko.com` worktree has unrelated dirty changes, do not deploy. Write `PUBLIC_PREVIEW_DEPLOY_BLOCKED.md` and set `workflow.json.publicPreview.status = "deploy_blocked"`.
- For long-form interview/podcast sources with no charts, infographics, or visual sequences, a single contextually important 1280x720 source frame can pass visual review if `frames.md` explicitly records why better source-frame evidence was unavailable. Do not pretend it is claim evidence.
- Keep temporary downloaded video clips out of the package. Preserve selected frames and source logs only.

## Metadata to persist

In `workflow.json`, include:

```json
{
  "publicPreview": {
    "status": "deploy_blocked",
    "url": "https://www.maxpetrusenko.com/medium/<slug>/",
    "localPath": "/Users/maxsmacmini/Desktop/Projects/maxpetrusenko.com/nextjs/public/medium/<slug>/index.html",
    "remoteStatus": 404,
    "blockedReason": "maxpetrusenko.com worktree has unrelated dirty changes; deploy guard blocked deployment"
  },
  "notifications": [
    {
      "platform": "matrix",
      "status": "sent",
      "target": "matrix:!ROOM:matrix.maxpetrusenko.com:$THREAD_ID",
      "messageId": "$...",
      "note": "Initial alias matrix:hermes failed to resolve; sent to listed hermes Matrix topic id."
    }
  ]
}
```
