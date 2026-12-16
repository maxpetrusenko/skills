# YouTube Medium dirty preview deploy guard

Use when a YouTube-to-Medium package exports locally but the clean public URL is not live.

## Durable pattern

1. Export the preview normally to `maxpetrusenko.com/nextjs/public/medium/<slug>/`.
2. Verify the clean custom-domain URL from outside the local filesystem with:
   - HTTP 200
   - final title in body
   - one unique source marker in body
   - `noindex`
3. If the URL returns 404 and `maxpetrusenko.com` has unrelated dirty changes, do **not** run the Cloudflare Pages build/deploy from that dirty repo state.
4. Preferred recovery on max-mini: create a detached clean git worktree at `HEAD`, copy only `nextjs/public/medium/` from the dirty checkout into the clean worktree to preserve preview retention, then run:
   - `doppler run --project api_keys --config prd -- node scripts/verify-predeploy.mjs`
   - `doppler run --project api_keys --config prd -- npm run pages:build`
   - `doppler run --project api_keys --config prd -- npx wrangler pages deploy .vercel/output/static --project-name maxpetrusenko-nextjs --branch main`
   Use explicit `npx wrangler ...`; `npm run deploy` / `scripts/deploy.mjs` can fail in the cron shell because bare `wrangler` is not reliably on PATH.
5. If clean-worktree deploy is blocked too, record a package-level blocker instead of claiming review readiness:
   - `workflow.json.publicPreview.status = public_preview_deploy_blocked`
   - `httpStatus`, `containsTitle`, `containsSourceMarker`, `localPath`, `url`, `dirtyRepoProof`
   - `PUBLIC_PREVIEW_DEPLOY_BLOCKED.md`
6. Update `data/article-workspace/youtube-medium-playlist-state.json` with the run status and blocker.
7. Send Matrix with the exact blocker and next action, not a review request.
8. Do not mutate Medium. Public preview proof and Max approval still come first.

## Why

The Cloudflare Pages deploy builds the whole `maxpetrusenko.com` repo. Deploying from a dirty tree can leak unrelated work. Local exported HTML is useful proof of generation, but it is not public preview proof.

## Next action language

Ask Max/operator to clean, stash, or commit unrelated `maxpetrusenko.com` changes, or explicitly allow deploying the current dirty site state. Then rerun preview deploy and external verification.
