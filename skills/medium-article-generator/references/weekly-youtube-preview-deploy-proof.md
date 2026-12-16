# Weekly YouTube Medium preview deploy proof

Use this reference when a YouTube-derived Medium article package has passed local story/rating gates and needs the noindex phone preview.

## Proof chain

1. Export the preview with `scripts/export-medium-public-preview.mjs` from Social Poster.
2. Verify the local output path exists under the maxpetrusenko.com repo:
   - `/Users/maxsmacmini/Desktop/Projects/maxpetrusenko.com/nextjs/public/medium/<slug>/index.html`
   - referenced images copied under the same preview directory
3. Commit and push the preview files in the maxpetrusenko.com repo.
4. If `scripts/verify-medium-public-preview.mjs` returns HTTP 404 after push, trigger and monitor the GitHub workflow `Cloudflare Pages Fallback Deploy` for `appDevelopment-tech/maxpetrusenko.com` on `main`.
5. Rerun the external verifier. The gate is complete only when the public URL returns HTTP 200 and contains:
   - final article title
   - `noindex`
   - one unique source/research marker, e.g. `Charlie Munger`
6. Only after that, send Matrix review notification. If verification is still blocked, record `public_preview_blocked` or `matrix_notification_blocked` in `workflow.json` with exact evidence.

## Export metadata gotchas

The exporter enforces metadata shape, not just prose quality.

- `evals/title-vN.json` needs at least 10 candidates and chosen title/subtitle scores. Include fields like `candidateCount`, `chosenTitleScore`, and `chosenSubtitleScore` even if the richer candidate list exists.
- `evals/prepublish-vN.json` must clear the reliability veto or explicitly mark a reviewable blocker.
- `version.json` and `workflow.json` must point to the same final article file and only mark `passed_adversarial_gate` after that exact file passed.
- If the final body is edited after rating/export, rerun anti-slop scans and export again.

## Anti-slop quick scan from the session

For a 2,000 to 3,500 word article, scan for:

- timestamp links or `[09:55]`-style markers
- source recap scaffolding: `in this video`, `the episode shows`, `the viewer learns`, `Mic says`, `Greg says`
- forbidden disclaimer-block headers: `Reality contact`, `Reality check`, `Limitations`, `Practical takeaways`
- visible image alt/caption phrases like `source frame` or `timestamp`
- excessive negation/scaffolding cadence

Rewrite before export, not after Matrix notification.
