# Public preview disk cleanup + clean worktree deploy

Use when a Medium/Social Poster article package is locally exported but Max says the public preview is not viewable, or the previous run reported `public_preview_deploy_blocked` because disk was full or the `maxpetrusenko.com` checkout was dirty.

## Rule

Do not call the article complete until the clean custom-domain URL is externally viewable. Local HTML, exported files, or a stale public URL are not enough.

Required public proof:

- HTTP 200 from `https://www.maxpetrusenko.com/medium/<slug>/`
- final title present
- unique article marker present
- `noindex` present
- prior/stale title absent when replacing an older preview
- browser page title matches and console has no JS errors when browser tools are available
- `npm run articles:verify-public-preview -- --package data/article-workspace/articles/<slug> --marker '<marker>'` exits 0

## Disk recovery pattern

When root has only a few hundred MiB free, recover safe transient space before retrying deploy. Good candidates observed in this workflow:

- `~/.hermes/state-snapshots/<timestamp>-pre-update` when it is clearly a rollback snapshot and current DBs remain intact
- `~/Library/Caches/ms-playwright`
- `~/Library/Caches/pip`, `~/Library/Caches/Homebrew`
- `~/.cache/uv`, `~/.cache/whisper-cpp`
- old `.gstack/chromium-profile.bak` and dated `.gstack/chromium-profile.before-*` backups, not active auth profiles
- `~/.hermes/skills/.curator_backups` when it has grown into multi-GB rollback cache; recreate the empty directory afterward if removed
- downloaded installer DMGs in `~/Downloads`

Write a small cleanup manifest under `~/.hermes/state/cleanup-manifests/` with targets and byte counts. Do **not** delete git worktrees, `~/.hermes/state.db`, `~/.hermes/lcm.db`, user docs, active browser auth profiles, Ollama/model stores, or project source directories as size-only cleanup.

## Clean worktree deploy pattern

When `maxpetrusenko.com` is dirty with unrelated work, avoid committing or deploying directly from that checkout.

```bash
cd /Users/maxsmacmini/Desktop/Projects/maxpetrusenko.com
TMP=/tmp/maxpetrusenko-preview-deploy-$(date +%s)
git worktree add --detach "$TMP" HEAD
rsync -a --delete nextjs/public/medium/ "$TMP/nextjs/public/medium/"
cd "$TMP/nextjs"
doppler run --project api_keys --config prd -- node scripts/verify-predeploy.mjs
doppler run --project api_keys --config prd -- npm run pages:build
doppler run --project api_keys --config prd -- \
  npx wrangler pages deploy .vercel/output/static \
    --project-name maxpetrusenko-nextjs --branch main
cd /Users/maxsmacmini/Desktop/Projects/maxpetrusenko.com
git worktree remove --force "$TMP"
git worktree prune
```

Then verify from `social-poster` and by direct fetch/browser. Update `hosted-preview-manifest.json` and `workflow.json` from blocked/stale to `verified_external_public_preview` only after external proof passes.

## Pitfalls

- If a previous message says “ready” but the user cannot view the URL, treat that as a failed completion gate, not as a communication issue.
- A Cloudflare Pages deploy may succeed with a preview deployment URL while the custom domain needs a fresh external check; always verify the clean `www.maxpetrusenko.com` URL.
- A marker that is too specific may not appear in HTML if typography/copy changed. Prefer a stable phrase from the final article, e.g. the title or central thesis phrase, and still verify the full title separately.
- Avoid symlinking `node_modules` into the detached worktree as a shortcut; Vercel/npm may remove a non-directory symlink and reinstall anyway. Budget disk/time for a normal install/build or clean it afterward.
