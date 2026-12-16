# Weekly YouTube → Medium cron proof notes

Use for Hermes-owned YouTube-to-Medium review package runs in Social Poster.

## Preview export and verification

- Export review previews with `scripts/export-medium-public-preview.mjs --package <pkg> --article <article-vN.md> --site-root <maxpetrusenko.com/nextjs>`.
- The verifier does **not** accept `--url` or `--title`. Use:
  ```bash
  npm run articles:verify-public-preview -- --package data/article-workspace/articles/<slug> --marker '<unique source marker>'
  ```
- External proof is the public custom domain returning HTTP 200 and containing the final article title plus a unique source/research marker. Local export or workflow metadata alone is not enough.
- GStack/browser proof is useful after external verification: `goto` the public preview, read `text`, check `console --errors`, and capture a viewport screenshot. If page text exposes repetition/slop missed in local Markdown review, create the next `article-vN.md`, re-export, redeploy, and re-verify.

## Matrix notification target fallback

- Try `hermes send --to matrix:hermes` first when the workflow asks for Matrix notification.
- If the alias cannot be resolved, run `hermes send --list matrix --json`, choose an exact `hermes / topic ...` target id, and call `hermes send` through Python/Node argv rather than a shell-interpolated string so literal `$THREAD_ID` is preserved.
- Record the exact Matrix target id and sent status in `workflow.json`.

## Medium mutation boundary

- Creating a review-ready public preview is not Medium mutation.
- After Max approval, draft/update/schedule still requires the visible Medium UI gate and `medium-proof-reviewer` proof. If cron has no permitted visible click/type/paste channel, record a blocker rather than using hidden browser/API/DOM/cookie fallback.
