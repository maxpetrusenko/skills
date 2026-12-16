# Weekly YouTube cron proof + Matrix quirks

Use for the Hermes-owned weekly YouTube-to-Medium factory when creating a review-ready public preview and notifying Max.

## Preview export gate metadata

`scripts/export-medium-public-preview.mjs` requires more than numeric ratings. Before export, make sure metadata includes all of these for the exact `article-vN.md` being exported:

- `version.json.articleFile` matches the article file.
- `version.json.consensusRating` and `version.json.rating` are at or above target.
- `version.json.consensusStatus = "passed_adversarial_gate"`.
- `workflow.json.status = "passed_adversarial_gate"` or `workflow.ratings.adversarialGate = "passed"`.
- `evals/title-vN.json` has at least 10 candidates and chosen title/subtitle scores >= 9.2.
- `evals/prepublish-vN.json` points at the same article file, clears veto, and every critical dimension except `seo` and `aeoGeo` meets the required target.

If export says “current minimum score 9.5+” but still refuses, the missing piece is usually the passed adversarial status flag, not the score.

## Clean-worktree public preview deploy

When the maxpetrusenko.com checkout is dirty, do not deploy from it or claim local export as public proof. Use a detached clean worktree, copy only `nextjs/public/medium/`, run the predeploy/build under Doppler prod, deploy with Wrangler, then remove the worktree with `--force` if build artifacts remain.

Verification must include the exact clean URL, not only the Pages preview URL:

- `npm run articles:verify-public-preview -- --package <pkg> --marker <unique source marker>`
- `curl -L` proof for HTTP 200, final title, `noindex`, and marker.
- GStack/browser proof when available: page loads, no console errors, title/marker/noindex JS assertion true, selected image assets 200.

Scraping tools may canonicalize `/medium/<slug>/` to `/medium/<slug>/index.html` or report stale 404s during deployment propagation. Treat `curl -L` and the project verifier as the authoritative external proof after deploy, then optionally corroborate with GStack.

## Matrix review notification

`hermes send --to matrix:hermes` can fail even when Matrix targets exist. Run `hermes send --list matrix --json`, choose an available target, and preserve literal `$THREAD_ID`.

Pitfall: putting a Matrix target containing `$...` inside an unquoted shell command, even if produced by `json.dumps`, lets the shell expand the thread id and causes bogus `M_FORBIDDEN` room errors. Use one of:

```python
from hermes_tools import shell_quote, terminal
cmd = f"python3 send_matrix_file.py {shell_quote(target)} {shell_quote(message_file)}"
terminal(cmd)
```

or call `subprocess.run(['hermes','send','--to', target, '--file', message_file])` from Python with `target` passed as an argv element, not interpolated into shell text.

Record the successful `message_id`, target, and any alias failure in `workflow.json.matrixNotification`.

## Approval and Medium mutation boundary

For a newly created preview, stop at `needs_review_notified` unless an actual Max approval is already present. Scanning local workflow metadata for approval is fine, but do not create/update/schedule Medium drafts without approval and visible Medium UI proof.

If no approval exists, record `approvedDraftScheduling.status = "not_attempted_waiting_for_max_review_approval"`. Do not mark visible UI missing as a blocker for the new article, because scheduling is not due yet.